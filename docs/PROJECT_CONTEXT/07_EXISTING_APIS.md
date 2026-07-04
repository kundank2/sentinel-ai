# Sentinel AI: API Registry

**This document is the single source of truth for all available public APIs.** The Builder Agent **MUST** consult this file before generating any code that interacts with other components. Do not invent or assume methods, constructors, or return types.

**Status:** Foundational components are not yet implemented. This document is a placeholder and will be updated automatically by the Documentation Agent in the future.

---

## 1. Kernel APIs (`src/sentinel/models/`)

-   **Description:** These are Pydantic V2 data models and are not executable. They are used for data transfer between agents.
-   **Usage:** Instantiate via standard Pydantic constructors, e.g., `Plan(...)`.

| Class                 | Key Fields                                                              | Notes                               |
| --------------------- | ----------------------------------------------------------------------- | ----------------------------------- |
| `Blob`                | `blob_id: str`, `content: bytes`                                        | Immutable, content-addressable.     |
| `Artifact`            | `artifact_id: str`, `operation: Enum`, `path: Path`, `blob_id_after: str` | A declarative proposal for a change.|
| `ExecutionContext`    | `context_id: str`, `working_directory: str`, `python_version: str`      | An immutable snapshot of the env.   |
| `ExecutionResult`     | `result_id: str`, `exit_code: int`, `stdout_blob_id: str`                | Raw, factual outcome of an action.  |
| `TaskExecution`       | `execution_id: str`, `task_id: str`, `status: Enum`                     | The central journal for a task.     |

---

## 2. Runtime APIs (`src/sentinel/tools/`)

### `Executor`
-   **Description:** The only class authorized to interact with the OS. All methods return an `ExecutionResult` object.
-   **Constructor:** `Executor()`
-   **Public Methods:**
    -   `execute_command(command_args: List[str], cwd: Path) -> ExecutionResult`
    -   `create_file(path: Path) -> ExecutionResult`
    -   `overwrite_file(path: Path, content_blob_id: str) -> ExecutionResult`
    -   `read_file(path: Path) -> ExecutionResult`
    -   `delete_file(path: Path) -> ExecutionResult`
    -   `file_exists(path: Path) -> ExecutionResult`
    -   `directory_exists(path: Path) -> ExecutionResult`
    -   `run_python(args: List[str], cwd: Path) -> ExecutionResult`
    -   `run_shell(command: str, cwd: Path) -> ExecutionResult`

---

## 3. LLM APIs (`src/sentinel/llm/`)

### `LLMProviderFactory`
-   **Description:** Creates instances of LLM providers.
-   **Constructor:** `LLMProviderFactory()`
-   **Public Methods:**
    -   `create_provider(config: LLMConfig) -> LLMProvider`

### `OllamaProvider` (Example Implementation)
-   **Description:** Interface to a local Ollama server.
-   **Constructor:** `OllamaProvider(config: LLMConfig)`
-   **Public Methods (Async):**
    -   `async generate(prompt: str) -> str`
    -   `async health_check() -> None`
-   **Exceptions:** `LLMConnectionError`

---

## 4. Configuration Classes

### `LLMConfig`
-   **Description:** Pydantic model for configuring an LLM provider.
-   **Constructor:** `LLMConfig(provider: str, model: str, host: str, ...)`
