# Sentinel AI: The Verifier Agent

## 1. Purpose

The `VerifierAgent` is the sole source of **judgment** in the Sentinel platform. Its primary responsibility is to take an `ArtifactBundle` proposed by the `BuilderAgent` and determine if it is correct, safe, and architecturally compliant **before** any attempt is made to execute it or apply it to the filesystem.

It acts as a critical quality gate, preventing flawed or malicious code from entering the execution phase.

## 2. Architecture

The Verifier is a stateless agent that operates entirely in-memory. It does not modify the filesystem or execute external commands directly.

-   **Inputs:**
    -   An `ArtifactBundle` object.
    -   Access to `RepositoryService` to query the current state of the codebase.
    -   Access to `ArchitectureService` to validate against architectural rules.
-   **Output:** A `VerificationResult` object containing a `PASS` or `FAIL` status and a list of any issues found.

## 3. Pre-Execution Verification Workflow

The Verifier performs a series of "pre-flight" checks on the raw content of the artifacts:

1.  **Bundle Integrity:** It first checks the bundle itself for structural issues, such as duplicate file paths.
2.  **Schema Validation:** It validates that each `Artifact` in the bundle conforms to the Pydantic model (e.g., required fields like `action` and `path` are present).
3.  **Syntactic Validation:** For artifacts where `language` is `python`, it uses Python's built-in `ast.parse()` to check for syntax errors. This is a fast, safe, in-memory check.
4.  **Compilation Check:** It then uses Python's built-in `compile()` function to ensure the code is compilable into bytecode. This catches a deeper level of errors than `ast.parse()` alone.
5.  **Architectural Validation (Future):** It will call `ArchitectureService.validate_change(artifacts)` to check for layer violations, forbidden dependencies, and other architectural rule breaks.
6.  **Semantic Validation (Future):** It will use `RepositoryService` to check if the generated code is attempting to use non-existent classes or methods.

## 4. Key Constraints (Enforced by the Constitution)

-   **No Filesystem Access:** The Verifier **never** reads from or writes to the disk directly. All knowledge of the repository comes from the `RepositoryService`.
-   **No Direct Execution:** The Verifier **never** runs external commands. In later sprints, when runtime verification is needed (e.g., running `pytest`), it will instruct the `Executor` to do so and will analyze the resulting `ExecutionResult`.
-   **Sole Source of Judgment:** The Verifier is the only component, apart from the `Reviewer`, that is allowed to produce a `PASS` or `FAIL` judgment.
