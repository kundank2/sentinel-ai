"""
Unit tests for the BuilderAgent.
"""
import pytest
import json
from unittest.mock import MagicMock, AsyncMock

from sentinel.llm.provider import LLMProvider, ChatResponse, ChatMessage
from sentinel.repository import RepositoryService
from sentinel.architecture import ArchitectureService
from sentinel.agents.builder import BuilderAgent
from sentinel.agents.planner import Plan, Task
from sentinel.artifacts import ArtifactBundle, ArtifactAction
from sentinel.exceptions import LLMResponseError

@pytest.fixture
def mock_llm_provider():
    return MagicMock(spec=LLMProvider)

@pytest.fixture
def mock_repo_service():
    return MagicMock(spec=RepositoryService)

@pytest.fixture
def mock_arch_service():
    return MagicMock(spec=ArchitectureService)

@pytest.fixture
def builder_agent(mock_llm_provider, mock_repo_service, mock_arch_service):
    return BuilderAgent(mock_llm_provider, mock_repo_service, mock_arch_service)

@pytest.fixture
def sample_plan():
    return Plan(
        objective="Test objective",
        tasks=[Task(task_id="task_1", description="Do something", capability="BUILD", success_criteria="It works")]
    )

@pytest.mark.asyncio
async def test_build_returns_artifact_bundle(builder_agent, mock_llm_provider, sample_plan):
    # Arrange
    mock_response_content = {
        "artifacts": [{
            "path": "test.py", "action": "CREATE", "content": "pass",
            "summary": "Test", "reasoning": "Because."
        }]
    }
    mock_llm_provider.chat = AsyncMock(return_value=ChatResponse(
        model="test-model",
        message=ChatMessage(role="assistant", content=json.dumps(mock_response_content)),
        done=True,
        total_duration=100
    ))

    # Act
    result = await builder_agent.build(sample_plan)

    # Assert
    assert isinstance(result, ArtifactBundle)
    assert result.objective == sample_plan.objective
    assert len(result.artifacts) == 1
    assert result.artifacts[0].action == ArtifactAction.CREATE

@pytest.mark.asyncio
async def test_build_handles_json_in_markdown_fence(builder_agent, mock_llm_provider, sample_plan):
    # Arrange
    raw_content = """
```json
{
  "artifacts": [{
    "path": "test.py", "action": "UPDATE", "content": "pass",
    "summary": "Test", "reasoning": "Because."
  }]
}
```
"""
    mock_llm_provider.chat = AsyncMock(return_value=ChatResponse(
        model="test-model",
        message=ChatMessage(role="assistant", content=raw_content),
        done=True,
        total_duration=100
    ))

    # Act
    result = await builder_agent.build(sample_plan)

    # Assert
    assert len(result.artifacts) == 1
    assert result.artifacts[0].action == ArtifactAction.UPDATE

@pytest.mark.asyncio
async def test_build_raises_error_on_malformed_json(builder_agent, mock_llm_provider, sample_plan):
    # Arrange
    malformed_content = '{"artifacts": [}'
    mock_llm_provider.chat = AsyncMock(return_value=ChatResponse(
        model="test-model",
        message=ChatMessage(role="assistant", content=malformed_content),
        done=True,
        total_duration=100
    ))

    # Act & Assert
    with pytest.raises(LLMResponseError, match="Failed to generate a valid ArtifactBundle"):
        await builder_agent.build(sample_plan)
