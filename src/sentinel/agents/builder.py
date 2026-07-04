"""
Builder Agent for the Sentinel Platform.
"""
import json
import logging
from typing import List

from sentinel.llm.provider import LLMProvider, ChatMessage
from sentinel.repository import RepositoryService
from sentinel.architecture import ArchitectureService
from sentinel.agents.planner import Plan
from sentinel.artifacts import ArtifactBundle, Artifact
from sentinel.exceptions import LLMResponseError

logger = logging.getLogger(__name__)

class BuilderAgent:
    """
    The Builder Agent consumes a validated Plan and produces software artifacts.
    It does not modify the filesystem; it only generates Artifact objects.
    """

    def __init__(
        self,
        llm_provider: LLMProvider,
        repository_service: RepositoryService,
        architecture_service: ArchitectureService,
    ):
        self.llm_provider = llm_provider
        self.repo_service = repository_service
        self.arch_service = architecture_service

    async def build(self, plan: Plan) -> ArtifactBundle:
        """
        Takes a Plan and generates an ArtifactBundle containing the proposed
        code changes to implement that plan.
        """
        logger.info(f"Builder Agent starting build for objective: {plan.objective}")
        system_prompt = self._build_system_prompt()
        user_prompt = self._build_user_prompt(plan)

        messages = [
            ChatMessage(role="system", content=system_prompt),
            ChatMessage(role="user", content=user_prompt),
        ]

        response = await self.llm_provider.chat(messages)
        if not response.message.content:
            raise LLMResponseError("Builder LLM returned an empty response.")

        bundle = self._parse_response(response.message.content, plan)
        return bundle

    def _build_system_prompt(self) -> str:
        """Constructs the system prompt with rules and output format."""
        return """You are Sentinel Builder, an expert software engineer.
Your task is to generate the code to implement a given plan.

**CRITICAL: You MUST respond with ONLY a valid JSON object and NOTHING ELSE.**
- Your entire response must be the raw JSON text.
- Do NOT use markdown fences.
- Do NOT include any explanations or conversational text.

The JSON object must be a dictionary with a single key "artifacts", which is a list of artifact objects.
Example:
{
  "artifacts": [
    {
      "artifact_type": "FILE",
      "path": "src/sentinel/new_module.py",
      "action": "CREATE",
      "language": "python",
      "content": "...",
      "summary": "Create a new Python module for X.",
      "reasoning": "This file is required by the plan to house the new functionality.",
      "confidence": 0.95,
      "dependencies": []
    }
  ]
}
"""

    def _build_user_prompt(self, plan: Plan) -> str:
        """Constructs the user prompt with the plan and context."""
        repo_summary = "Repository contains modules: sentinel.core, sentinel.agents, ..."
        arch_summary = "Architecture: Layered. Agents depend on Kernel."
        
        return f"""
Objective: {plan.objective}

Plan:
{plan.model_dump_json(indent=2)}

Repository Summary:
{repo_summary}

Architecture Summary:
{arch_summary}

Generate the artifacts to implement this plan.
"""

    def _parse_response(self, raw_content: str, plan: Plan) -> ArtifactBundle:
        """Parses the LLM's JSON response into an ArtifactBundle."""
        logger.debug(f"Raw LLM response for build:\n{raw_content}")
        content = raw_content.strip()
        try:
            if content.startswith("```json"):
                content = content[7:-3].strip()
            elif content.startswith("```"):
                content = content[3:-3].strip()
                
            data = json.loads(content)
            artifacts_data = data.get("artifacts", [])
            
            artifacts = [Artifact(**art_data) for art_data in artifacts_data]
            
            return ArtifactBundle(
                objective=plan.objective,
                plan=plan,
                artifacts=artifacts
            )
        except (json.JSONDecodeError, TypeError, ValueError) as e:
            logger.error(f"Failed to parse or validate builder response: {e}\nContent: {content}")
            raise LLMResponseError("Failed to generate a valid ArtifactBundle from the LLM response.")
