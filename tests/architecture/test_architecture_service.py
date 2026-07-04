"""
Unit tests for the ArchitectureService.
"""
import pytest
from unittest.mock import MagicMock
from sentinel.repository.repository_service import RepositoryService
from sentinel.architecture.architecture_service import ArchitectureService
from sentinel.architecture.models import ArchitectureReport

@pytest.fixture
def mock_repo_service():
    return MagicMock(spec=RepositoryService)

@pytest.fixture
def architecture_service(mock_repo_service):
    return ArchitectureService(mock_repo_service)

def test_architecture_service_validate_repository_calls_validator(architecture_service, mock_repo_service):
    # Mock the validator's validate method to control the test
    mock_report = ArchitectureReport(status="PASS")
    architecture_service.validator.validate = MagicMock(return_value=mock_report)
    
    report = architecture_service.validate_repository()
    
    architecture_service.validator.validate.assert_called_once()
    assert report.status == "PASS"

def test_architecture_service_impact_analysis_calls_repo_service(architecture_service, mock_repo_service):
    mock_artifacts = [MagicMock()]
    mock_repo_service.impact_analysis.return_value = {"some": "impact"}
    
    result = architecture_service.impact_analysis(mock_artifacts)
    
    mock_repo_service.impact_analysis.assert_called_once()
    assert result == {"some": "impact"}
