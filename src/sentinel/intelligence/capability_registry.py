"""
Capability Registry for the Sentinel Platform.
"""
from typing import Dict, Optional, List
from .models import Capability, CapabilityDetails

class CapabilityRegistry:
    """
    A central registry that provides information about all capabilities
    available in the Sentinel platform.
    """

    def __init__(self):
        self._capabilities: Dict[Capability, CapabilityDetails] = {}
        self._initialize_registry()

    def _initialize_registry(self):
        """Initializes the registry with all known system capabilities."""
        self.register_capability(CapabilityDetails(
            name=Capability.PLAN,
            description="Decompose a high-level engineering objective into a structured, verifiable plan.",
            required_agent="PlannerAgent",
            is_available=True,
            status="VERIFIED"
        ))
        self.register_capability(CapabilityDetails(
            name=Capability.REPOSITORY_SEARCH,
            description="Query the codebase for information about classes, functions, and modules.",
            required_agent="RepositoryService",
            is_available=True,
            status="VERIFIED"
        ))
        self.register_capability(CapabilityDetails(
            name=Capability.ARCHITECTURE_VALIDATE,
            description="Validate the codebase against architectural rules.",
            required_agent="ArchitectureService",
            is_available=True,
            status="VERIFIED"
        ))
        self.register_capability(CapabilityDetails(
            name=Capability.KNOWLEDGE_QUERY,
            description="Answer general knowledge questions or questions about the Sentinel project itself.",
            required_agent="KnowledgeAgent",
            is_available=False,
            status="PLANNED"
        ))
        # Add other capabilities as they are defined
        for cap in [Capability.BUILD, Capability.EXECUTE, Capability.VERIFY, Capability.REPORT, Capability.WEB_SEARCH]:
             self.register_capability(CapabilityDetails(name=cap, description=f"{cap.value} capability.", is_available=False))


    def register_capability(self, capability_details: CapabilityDetails):
        """Adds or updates a capability in the registry."""
        self._capabilities[capability_details.name] = capability_details

    def get_capability(self, name: Capability) -> Optional[CapabilityDetails]:
        """Retrieves the details of a specific capability."""
        return self._capabilities.get(name)

    def is_available(self, name: Capability) -> bool:
        """Checks if a capability is currently implemented and available."""
        capability = self.get_capability(name)
        return capability.is_available if capability else False

    def list_available_capabilities(self) -> List[CapabilityDetails]:
        """Returns a list of all currently available capabilities."""
        return [cap for cap in self._capabilities.values() if cap.is_available]
