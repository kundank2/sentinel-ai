"""
The Orchestrator: The central workflow engine for the Sentinel platform.
"""
from typing import Any
import logging

from sentinel.llm.provider import LLMProvider
from sentinel.agents.planner import PlannerAgent
from sentinel.repository import RepositoryService
from sentinel.architecture import ArchitectureService
from sentinel.intelligence import IntentRouter
from sentinel.intelligence.capability_registry import CapabilityRegistry

logger = logging.getLogger(__name__)

class Orchestrator:
    """
    Manages the end-to-end execution of a high-level objective by first
    routing the intent and then coordinating the required agents.
    """

    def __init__(
        self,
        llm_provider: LLMProvider,
        repo_service: RepositoryService,
        arch_service: ArchitectureService,
    ):
        """
        Initializes the Orchestrator with all necessary services and agents.
        """
        self.llm_provider = llm_provider
        self.repo_service = repo_service
        self.arch_service = arch_service
        
        self.capability_registry = CapabilityRegistry()
        self.planner = PlannerAgent(llm_provider=self.llm_provider, capability_registry=self.capability_registry)
        
        self.router = IntentRouter(
            capability_registry=self.capability_registry,
            planner=self.planner,
            repo_service=self.repo_service,
            arch_service=self.arch_service,
        )

    async def handle_objective(self, objective: str) -> Any:
        """
        Takes a high-level objective, routes it based on intent, and executes
        the appropriate workflow.
        """
        logger.info(f"Orchestrator handling objective: '{objective}'")
        
        try:
            result = await self.router.route(objective)
            return result
        finally:
            # Ensure the LLM provider session is always closed after a top-level operation.
            await self.llm_provider.close()
