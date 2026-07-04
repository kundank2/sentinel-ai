"""
Defines the specific architectural dependency rules for the Sentinel platform.
"""
from typing import List
from .rules import DependencyRule, ImportRule, RuleSeverity

RULES: List[DependencyRule | ImportRule] = [
    # ===== High-Level Layer Rules (as Forbidden Dependencies) =====
    DependencyRule(
        name="AgentsCannotImportRuntime",
        description="Agents must not directly interact with the OS; they must use the Orchestrator or have tools injected.",
        source_pattern="sentinel.agents.*",
        target_pattern="sentinel.tools.*",
        is_allowed=False,
        severity=RuleSeverity.ERROR,
    ),
    DependencyRule(
        name="ModelsCannotImportAgents",
        description="Kernel contracts (models) must not have any knowledge of higher-level agent logic.",
        source_pattern="sentinel.models.*",
        target_pattern="sentinel.agents.*",
        is_allowed=False,
        severity=RuleSeverity.ERROR,
    ),
    DependencyRule(
        name="KernelCannotImportReporting",
        description="The core kernel must not depend on the reporting subsystem.",
        source_pattern="sentinel.models.*",
        target_pattern="sentinel.reporting.*",
        is_allowed=False,
        severity=RuleSeverity.ERROR,
    ),
    DependencyRule(
        name="RuntimeCannotImportPlanner",
        description="The low-level Executor (Runtime) must not have any knowledge of the high-level Planner.",
        source_pattern="sentinel.tools.*",
        target_pattern="sentinel.agents.planner",
        is_allowed=False,
        severity=RuleSeverity.ERROR,
    ),

    # ===== Specific Import Rules =====
    ImportRule(
        name="ForbidSubprocessImportOutsideExecutor",
        description="The 'subprocess' module should only be used within the Executor.",
        module_pattern="sentinel.*",
        forbidden_import="subprocess",
        severity=RuleSeverity.ERROR,
        exclude_patterns=["sentinel.tools.executor"],
    ),
]
