"""
Main Architecture Validator.
"""
import logging
from typing import List
from fnmatch import fnmatch

from sentinel.repository.repository_service import RepositoryService
from .models import ArchitectureReport, ArchitectureViolation, ViolationType, ViolationSeverity
from .layer_graph import LayerGraph
from .dependency_rules import RULES
from .circular_detector import CircularDetector
from .rules import DependencyRule, ImportRule

logger = logging.getLogger(__name__)

class ArchitectureValidator:
    """
    Validates the repository's architecture against a set of defined rules.
    """

    def __init__(self, repo_service: RepositoryService):
        self.repo_service = repo_service
        self.layer_graph = LayerGraph()

    def validate(self) -> ArchitectureReport:
        """
        Performs a full validation of the repository architecture.
        """
        report = ArchitectureReport()
        self.repo_service.load()

        self._check_layer_violations(report)
        self._check_dependency_rules(report)
        self._check_circular_dependencies(report)

        if report.violations or report.circular_dependencies:
            report.status = "FAIL"
        
        self._summarize_report(report)
        return report

    def _check_layer_violations(self, report: ArchitectureReport):
        """Checks for invalid dependencies between architectural layers."""
        for module_fqn, dependencies in self.repo_service.dependency_graph.graph.items():
            source_layer = self.layer_graph.get_layer_for_module(module_fqn)
            if not source_layer:
                continue

            for dep_fqn in dependencies:
                target_layer = self.layer_graph.get_layer_for_module(dep_fqn)
                if not target_layer:
                    continue

                if not self.layer_graph.is_allowed(source_layer.name, target_layer.name):
                    report.violations.append(ArchitectureViolation(
                        type=ViolationType.LAYER,
                        severity=ViolationSeverity.CRITICAL,
                        message=f"Layer violation: '{source_layer.name}' must not depend on '{target_layer.name}'.",
                        source=module_fqn,
                        target=dep_fqn,
                    ))

    def _check_dependency_rules(self, report: ArchitectureReport):
        """Checks for violations of specific dependency and import rules."""
        for rule in RULES:
            if isinstance(rule, DependencyRule):
                self._apply_dependency_rule(rule, report)
            elif isinstance(rule, ImportRule):
                self._apply_import_rule(rule, report)

    def _apply_dependency_rule(self, rule: DependencyRule, report: ArchitectureReport):
        for module_fqn, dependencies in self.repo_service.dependency_graph.graph.items():
            if fnmatch(module_fqn, rule.source_pattern):
                for dep_fqn in dependencies:
                    if fnmatch(dep_fqn, rule.target_pattern) and not rule.is_allowed:
                        report.violations.append(ArchitectureViolation(
                            type=ViolationType.DEPENDENCY,
                            severity=rule.severity,
                            message=f"Forbidden dependency: {rule.description}",
                            source=module_fqn,
                            target=dep_fqn,
                        ))

    def _apply_import_rule(self, rule: ImportRule, report: ArchitectureReport):
        for module in self.repo_service.symbol_index.get_all_symbols():
            if module.type != "MODULE":
                continue
            
            module_fqn = self.repo_service.symbol_index.get_fqn_from_symbol_id(module.symbol_id)
            if not module_fqn or not fnmatch(module_fqn, rule.module_pattern):
                continue

            # Check if this module is excluded from the rule
            if any(fnmatch(module_fqn, p) for p in rule.exclude_patterns):
                continue

            for imp in module.imports:
                if imp.module == rule.forbidden_import or imp.name == rule.forbidden_import:
                    report.violations.append(ArchitectureViolation(
                        type=ViolationType.IMPORT,
                        severity=rule.severity,
                        message=f"Forbidden import: {rule.description}",
                        source=module_fqn,
                        target=rule.forbidden_import,
                    ))

    def _check_circular_dependencies(self, report: ArchitectureReport):
        """Checks for circular dependencies."""
        detector = CircularDetector(self.repo_service.dependency_graph)
        cycles = detector.find_cycles()
        report.circular_dependencies.extend(cycles)
        if cycles:
            for cycle in cycles:
                report.violations.append(ArchitectureViolation(
                    type=ViolationType.CIRCULAR_DEPENDENCY,
                    severity=ViolationSeverity.CRITICAL,
                    message=f"Circular dependency detected: {' -> '.join(cycle.path)}",
                ))

    def _summarize_report(self, report: ArchitectureReport):
        """Creates a summary of the validation report."""
        summary = {"total_violations": len(report.violations)}
        for sev in ViolationSeverity:
            summary[sev.value.lower()] = len([v for v in report.violations if v.severity == sev])
        report.summary = summary
