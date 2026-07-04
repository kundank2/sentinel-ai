"""
Verifier Agent for the Sentinel Platform.
"""
import ast
import time
import logging
from typing import List

from sentinel.artifacts import ArtifactBundle, Artifact, ArtifactAction
from sentinel.repository import RepositoryService
from sentinel.architecture import ArchitectureService
from sentinel.models.verification import VerificationResult, VerificationIssue, VerificationStatus

logger = logging.getLogger(__name__)

class VerifierAgent:
    """
    Validates an ArtifactBundle produced by the Builder Agent before execution.
    This is a pre-flight check that operates in-memory.
    """

    def __init__(
        self,
        repository_service: RepositoryService,
        architecture_service: ArchitectureService,
    ):
        self.repo_service = repository_service
        self.arch_service = architecture_service

    async def verify(self, bundle: ArtifactBundle) -> VerificationResult:
        """
        Performs a series of in-memory checks on a bundle of artifacts.
        """
        start_time = time.perf_counter()
        issues: List[VerificationIssue] = []

        self._validate_bundle_integrity(bundle, issues)

        for artifact in bundle.artifacts:
            self._validate_artifact(artifact, issues)

        end_time = time.perf_counter()
        execution_time_ms = (end_time - start_time) * 1000
        
        status = VerificationStatus.FAIL if issues else VerificationStatus.PASS
        
        if status == VerificationStatus.PASS:
            logger.info(f"Verification PASSED for {len(bundle.artifacts)} artifacts.")
        else:
            logger.warning(f"Verification FAILED with {len(issues)} issues.")

        return VerificationResult(
            status=status,
            issues=issues,
            artifacts_checked=len(bundle.artifacts),
            execution_time_ms=execution_time_ms,
            confidence=1.0
        )

    def _validate_bundle_integrity(self, bundle: ArtifactBundle, issues: List[VerificationIssue]):
        """Checks for issues within the bundle itself, like duplicate paths."""
        if not bundle.artifacts:
            issues.append(VerificationIssue(description="Artifact bundle is empty.", severity="WARNING"))
            return

        paths = [artifact.path for artifact in bundle.artifacts]
        if len(paths) != len(set(paths)):
            issues.append(VerificationIssue(description="Duplicate file paths found in artifact bundle."))

    def _validate_artifact(self, artifact: Artifact, issues: List[VerificationIssue]):
        """Performs checks on a single artifact."""
        if artifact.action in [ArtifactAction.CREATE, ArtifactAction.UPDATE]:
            if not artifact.content:
                issues.append(VerificationIssue(
                    description=f"Artifact action is '{artifact.action.value}' but content is empty.",
                    file_path=artifact.path
                ))
                return

            if artifact.language and artifact.language.lower() == 'python':
                # Perform syntax check first. If it fails, don't bother trying to compile.
                initial_issue_count = len(issues)
                self._validate_python_syntax(artifact, issues)
                if len(issues) > initial_issue_count:
                    return # Stop validation for this artifact if syntax is invalid

                self._validate_compilation(artifact, issues)

    def _validate_python_syntax(self, artifact: Artifact, issues: List[VerificationIssue]):
        """Checks for valid Python syntax using ast.parse()."""
        try:
            ast.parse(artifact.content)
        except SyntaxError as e:
            issues.append(VerificationIssue(
                description=f"Python syntax error: {e.msg}",
                file_path=artifact.path,
                line_number=e.lineno
            ))

    def _validate_compilation(self, artifact: Artifact, issues: List[VerificationIssue]):
        """Checks if the Python code can be compiled."""
        try:
            compile(artifact.content, artifact.path, 'exec')
        except Exception as e:
            issues.append(VerificationIssue(
                description=f"Python compilation error: {e}",
                file_path=artifact.path
            ))
