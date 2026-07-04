"""
Integration tests for the full end-to-end execution pipeline.
"""
import pytest
import json
from unittest.mock import MagicMock, AsyncMock

from sentinel.core.orchestrator import Orchestrator
from sentinel.llm.provider import LLMProvider, ChatResponse, ChatMessage
from sentinel.repository import RepositoryService
from sentinel.architecture import ArchitectureService
from sentinel.models.execution_result import ExecutionStatus
from sentinel.models.verification import VerificationStatus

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
def orchestrator(mock_llm_provider, mock_repo_service, mock_arch_service):
    return Orchestrator(mock_llm_provider, mock_repo_service, mock_arch_service)

@pytest.mark.asyncio
async def test_successful_pipeline_execution(orchestrator, mock_llm_provider):
    # Arrange: Mock a successful response for both Planner and Builder
    plan_response = {"objective": "test", "tasks": [{"task_id": "t1", "description": "d", "capability": "BUILD", "success_criteria": "s"}]}
    build_response = {"artifacts": [{"path": "a.py", "action": "CREATE", "language": "python", "content": "x=1", "summary": "s", "reasoning": "r"}]}
    
    mock_llm_provider.chat.side_effect = [
        AsyncMock(return_value=ChatResponse(model="test", message=ChatMessage(role="assistant", content=json.dumps(plan_response)), done=True, total_duration=1)),
        AsyncMock(return_value=ChatResponse(model="test", message=ChatMessage(role="assistant", content=json.dumps(build_response)), done=True, total_duration=1)),
    ]

    # Act
    result = await orchestrator.handle_objective("test objective")

    # Assert
    assert result.status == ExecutionStatus.SUCCESS
    assert result.verification_result.status == VerificationStatus.PASS
    assert len(result.errors) == 0

@pytest.mark.asyncio
async def test_pipeline_handles_verifier_failure(orchestrator, mock_llm_provider):
    # Arrange: Mock a successful plan, but a build that will fail verification (syntax error)
    plan_response = {"objective": "test", "tasks": [{"task_id": "t1", "description": "d", "capability": "BUILD", "success_criteria": "s"}]}
    build_response = {"artifacts": [{"path": "a.py", "action": "CREATE", "language": "python", "content": "x = = 1", "summary": "s", "reasoning": "r"}]}
    
    mock_llm_provider.chat.side_effect = [
        AsyncMock(return_value=ChatResponse(model="test", message=ChatMessage(role="assistant", content=json.dumps(plan_response)), done=True, total_duration=1)),
        AsyncMock(return_value=ChatResponse(model="test", message=ChatMessage(role="assistant", content=json.dumps(build_response)), done=True, total_duration=1)),
    ]

    # Act
    result = await orchestrator.handle_objective("test objective")

    # Assert
    assert result.status == ExecutionStatus.FAILED
    assert result.verification_result.status == VerificationStatus.FAIL
    assert len(result.errors) > 0
    assert "verification failed" in result.errors[0]

@pytest.mark.asyncio
async def test_pipeline_handles_builder_failure(orchestrator, mock_llm_provider):
    # Arrange: Mock a successful plan, but a malformed build response
    plan_response = {"objective": "test", "tasks": [{"task_id": "t1", "description": "d", "capability": "BUILD", "success_criteria": "s"}]}
    build_response_malformed = '{"artifacts": [}' # Malformed JSON
    
    mock_llm_provider.chat.side_effect = [
        AsyncMock(return_value=ChatResponse(model="test", message=ChatMessage(role="assistant", content=json.dumps(plan_response)), done=True, total_duration=1)),
        AsyncMock(return_value=ChatResponse(model="test", message=ChatMessage(role="assistant", content=build_response_malformed), done=True, total_duration=1)),
    ]

    # Act
    result = await orchestrator.handle_objective("test objective")

    # Assert
    assert result.status == ExecutionStatus.FAILED
    assert result.verification_result is None # Verification is never reached
    assert len(result.errors) > 0
    assert "Building" in result.summary
