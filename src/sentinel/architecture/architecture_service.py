"""
Public Service for Architecture Intelligence.
"""
import logging
from pathlib import Path
from typing import List, Optional, Dict, Any

from sentinel.repository.repository_service import RepositoryService
from .models import ArchitectureReport, ArchitectureViolation, ViolationType
from .validator import ArchitectureValidator

logger = logging.getLogger(__name__)

class ArchitectureService:
    """
    The public entry point for all architecture-related queries and validations.
    """

    def __init__(self, repo_service: RepositoryService):
        """
        Initializes the ArchitectureService.

        Args:
            repo_service: An initialized RepositoryService instance.
        """
        self.repo_service = repo_service
        self.validator = ArchitectureValidator(self.repo_service)

    def validate_repository(self) -> ArchitectureReport:
        """
        Performs a full architectural validation of the entire repository.

        Returns:
            A comprehensive ArchitectureReport.
        """
        logger.info("Starting full repository architecture validation...")
        report = self.validator.validate()
        logger.info(f"Architecture validation finished with status: {report.status}")
        return report

    def validate_module(self, module_fqn: str) -> ArchitectureReport:
        """
        Validates a single module against all architectural rules.
        (Placeholder for a more focused validation)
        """
        logger.info(f"Validating architecture for module: {module_fqn}")
        full_report = self.validate_repository()
        
        module_report = ArchitectureReport()
        module_report.violations = [
            v for v in full_report.violations if v.source == module_fqn or v.target == module_fqn
        ]
        if module_report.violations:
            module_report.status = "FAIL"
            
        return module_report

    def validate_change(self, artifacts: List[Dict[str, Any]]) -> ArchitectureReport:
        """
        Validates a proposed change (a list of artifacts) against the architecture.
        (This is a placeholder for a more sophisticated implementation).
        """
        logger.info(f"Validating proposed change with {len(artifacts)} artifacts...")
        return self.validate_repository()

    def validate_dependency(self, source_module: str, target_module: str) -> Optional[ArchitectureViolation]:
        """
        Checks if a single dependency is allowed by the architecture.
        (Placeholder)
        """
        # A real implementation would check layer and dependency rules.
        # For now, this placeholder returns None, indicating no violation found.
        return None

    def validate_import(self, module_fqn: str, import_statement: str) -> Optional[ArchitectureViolation]:
        """
        Checks if a specific import statement is allowed in a given module.
        (Placeholder)
        """
        # A real implementation would check specific import rules.
        return None

    def impact_analysis(self, changes: List[Dict[str, Any]]) -> Dict:
        """
        Analyzes the potential impact of a proposed change across the repository.
        """
        logger.info(f"Performing impact analysis for {len(changes)} changes...")
        changed_files = [artifact.get("path") for artifact in changes if artifact.get("path")]
        return self.repo_service.impact_analysis(changed_files)

if __name__ == '__main__':
    # Example of how to run the service
    logging.basicConfig(level=logging.INFO)
    project_root = Path(__file__).resolve().parent.parent.parent
    repo_service = RepositoryService(project_root)
    arch_service = ArchitectureService(repo_service)
    
    report = arch_service.validate_repository()
    
    from .report_generator import ArchitectureReportGenerator
    generator = ArchitectureReportGenerator(report)
    generator.print_summary()
