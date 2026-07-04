"""
Intent Router for the Sentinel Platform.
"""
import logging
from typing import Any, Optional

from .intent import IntentClassifier
from .capability_registry import CapabilityRegistry
from .models import Intent, ClassifiedIntent
from sentinel.agents.planner import PlannerAgent
from sentinel.repository import RepositoryService
from sentinel.architecture import ArchitectureService
# from sentinel.agents.knowledge_agent import KnowledgeAgent # Placeholder

logger = logging.getLogger(__name__)

class IntentRouter:
    """
    Routes a user's objective to the appropriate agent or service based on
    the classified intent and capability availability.
    """

    def __init__(
        self,
        capability_registry: CapabilityRegistry,
        planner: PlannerAgent,
        repo_service: RepositoryService,
        arch_service: ArchitectureService,
        # knowledge_agent: KnowledgeAgent, # Future agent
    ):
        self.classifier = IntentClassifier()
        self.registry = capability_registry
        self.planner = planner
        self.repo_service = repo_service
        self.arch_service = arch_service
        # self.knowledge_agent = knowledge_agent

    async def route(self, objective: str) -> Any:
        """
        Classifies an objective and routes it to the correct handler.

        Returns:
            The result from the executed agent/service, or an error message.
        """
        classified_intent = self.classifier.classify(objective)
        logger.info(f"Classified intent as: {classified_intent.intent.value}")

        if classified_intent.intent == Intent.UNKNOWN:
            return f"Error: Could not determine the intent of the objective."

        capability_name = classified_intent.required_capability
        if not self.registry.is_available(capability_name):
            return f"Error: The required capability '{capability_name.value}' is not available."

        # Route to the appropriate handler
        if classified_intent.intent == Intent.ENGINEERING_TASK:
            return await self.planner.plan(objective)
        elif classified_intent.intent == Intent.REPOSITORY_QUERY:
            # This is a placeholder; a real implementation would parse the query
            # and call the appropriate repo_service method.
            return self.repo_service.get_public_api()
        elif classified_intent.intent == Intent.ARCHITECTURE_QUERY:
            return self.arch_service.validate_repository()
        # elif classified_intent.intent == Intent.GENERAL_KNOWLEDGE:
        #     return await self.knowledge_agent.answer(objective)
        else:
            return f"Error: No route defined for intent '{classified_intent.intent.value}'."
