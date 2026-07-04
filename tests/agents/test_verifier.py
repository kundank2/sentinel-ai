"""
Unit tests for the VerifierAgent.
"""
import pytest
from unittest.mock import MagicMock

from sentinel.repository import RepositoryService
from sentinel.architecture import ArchitectureService
from sentinel.agents.verifier import VerifierAgent
from sentinel.artifacts import ArtifactBundle, Artifact, ArtifactAction
from sentinel.agents.planner import Plan, Task
from sentinel.models.verification import VerificationStatus

@pytest.fixture
def mock_repo_service():
    return MagicMock(spec=RepositoryService)

@pytest.fixture
def mock_arch_service():
    return MagicMock(spec=ArchitectureService)

@pytest.fixture
def verifier_agent(mock_repo_service, mock_arch_service):
    return VerifierAgent(mock_repo_service, mock_arch_service)

@pytest.fixture
def sample_plan():
    return Plan(objective="Test", tasks=[Task(task_id="t1", description="d", capability="BUILD", success_criteria="s")])

@pytest.mark.asyncio
async def test_verify_valid_bundle(verifier_agent, sample_plan):
    # Arrange
    artifacts = [
        Artifact(path="a.py", action=ArtifactAction.CREATE, language="python", content="x = 1", summary="s", reasoning="r"),
        Artifact(path="b.py", action=ArtifactAction.CREATE, language="python", content="y = 2", summary="s", reasoning="r"),
    ]
    bundle = ArtifactBundle(objective="Test", plan=sample_plan, artifacts=artifacts)

    # Act
    result = await verifier_agent.verify(bundle)

    # Assert
    assert result.status == VerificationStatus.PASS
    assert len(result.issues) == 0
    assert result.artifacts_checked == 2

@pytest.mark.asyncio
async def test_verify_empty_bundle(verifier_agent, sample_plan):
    # Arrange
    bundle = ArtifactBundle(objective="Test", plan=sample_plan, artifacts=[])

    # Act
    result = await verifier_agent.verify(bundle)

    # Assert
    assert result.status == VerificationStatus.FAIL
    assert len(result.issues) == 1
    assert "bundle is empty" in result.issues[0].description

@pytest.mark.asyncio
async def test_verify_bundle_with_syntax_error(verifier_agent, sample_plan):
    # Arrange
    artifacts = [
        Artifact(path="a.py", action=ArtifactAction.CREATE, language="python", content="x = 1", summary="s", reasoning="r"),
        Artifact(path="b.py", action=ArtifactAction.CREATE, language="python", content="y = = 2", summary="s", reasoning="r"), # Syntax error
    ]
    bundle = ArtifactBundle(objective="Test", plan=sample_plan, artifacts=artifacts)

    # Act
    result = await verifier_agent.verify(bundle)

    # Assert
    assert result.status == VerificationStatus.FAIL
    assert len(result.issues) == 1
    assert "syntax error" in result.issues[0].description
    assert result.issues[0].file_path == "b.py"

@pytest.mark.asyncio
async def test_verify_bundle_with_duplicate_paths(verifier_agent, sample_plan):
    # Arrange
    artifacts = [
        Artifact(path="a.py", action=ArtifactAction.CREATE, language="python", content="x = 1", summary="s", reasoning="r"),
        Artifact(path="a.py", action=ArtifactAction.UPDATE, language="python", content="x = 2", summary="s", reasoning="r"),
    ]
    bundle = ArtifactBundle(objective="Test", plan=sample_plan, artifacts=artifacts)

    # Act
    result = await verifier_agent.verify(bundle)

    # Assert
    assert result.status == VerificationStatus.FAIL
    assert len(result.issues) == 1
    assert "Duplicate file paths" in result.issues[0].description
