# Sentinel AI: The Builder Agent

## 1. Purpose

The `BuilderAgent` is a core component of the Sentinel platform responsible for **translating a `Plan` into concrete software `Artifacts`**. It is the primary "code generator" in the system.

Its sole responsibility is to produce a set of proposed changes; it is strictly forbidden from modifying the filesystem or executing any code.

## 2. Architecture

The Builder operates as a pure, stateless function within the agent execution layer.

-   **Inputs:**
    -   A `Plan` object from the `PlannerAgent`.
    -   Context from `RepositoryService` (to understand existing code).
    -   Context from `ArchitectureService` (to understand architectural rules).
-   **Output:** An `ArtifactBundle` containing a list of `Artifact` objects.

## 3. Workflow

1.  **Receive Plan:** The `Orchestrator` provides the `Builder` with a `Plan`.
2.  **Construct Prompt:** The `Builder` constructs a detailed prompt for the LLM. This prompt includes:
    -   The objective and all tasks from the `Plan`.
    -   A summary of the existing repository structure and relevant APIs.
    -   A summary of the architectural rules.
    -   Strict instructions to output ONLY a valid JSON object matching the `ArtifactBundle` schema.
3.  **Call LLM:** The `Builder` sends the prompt to the configured `LLMProvider`.
4.  **Parse Response:** It receives the raw text response from the LLM.
5.  **Defensive Parsing:** It robustly parses the text, attempting to load it as JSON. If that fails, it attempts to strip markdown code fences and parse again. If parsing still fails, it raises an `LLMResponseError`.
6.  **Validate & Return:** The parsed JSON is validated against the `ArtifactBundle` Pydantic model. If valid, the bundle is returned to the `Orchestrator`.

## 4. Key Constraints (Enforced by the Constitution)

-   **No Filesystem Access:** The Builder **never** reads from or writes to the disk. All its knowledge of the repository comes from the `RepositoryService`. All its output is in the form of `Artifact` data models.
-   **No Execution:** The Builder **never** runs any commands, including `python`, `pytest`, or `compileall`.
-   **No Verification:** The Builder **never** verifies its own work. It has a `confidence` score in its artifacts, but it does not make a `PASS` or `FAIL` judgment. That is the sole responsibility of the `VerifierAgent`.
