"""
Defines the specific architectural dependency rules for the Sentinel platform.
"""
from typing import List
from .rules import DependencyRule, ImportRule, RuleSeverity

# This list serves as the configurable rule set for the architecture validator.
# In a future version, this could be loaded from a YAML or JSON file.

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
        name="ForbidOSImportOutsideExecutor",
        description="The 'os' module should only be used within the Executor to ensure all OS interaction is controlled.",
        module_pattern="sentinel.*",
        forbidden_import="os",
        severity=RuleSeverity.ERROR,
        # We would need a way to specify exclusions, e.g., "except sentinel.tools.executor"
        # For now, this is a simplified representation.
    ),
    ImportRule(
        name="ForbidSubprocessImportOutsideExecutor",
        description="The 'subprocess' module should only be used within the Executor.",
        module_pattern="sentinel.*",
        forbidden_import="subprocess",
        severity=RuleSeverity.ERROR,
    ),
]