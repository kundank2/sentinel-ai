# Sentinel AI: Kernel Contracts

This document specifies the immutable, versioned data structures shared across the Sentinel Operating System. These contracts are the **single source of truth** for data exchange between agents. All contracts are defined as Pydantic v2 models in `src/sentinel/models/`.

---

## 1. `Blob`

-   **Purpose:** To provide low-level, immutable, content-addressable storage for raw binary data (file content, command output).
-   **Fields:**
    -   `blob_id` (str, PK): The SHA-256 hash of the `content`.
    -   `content` (bytes): The raw data.
    -   `size_bytes` (int): The size of the content in bytes.
    -   `created_at` (datetime): UTC timestamp of creation.
-   **Relationships:** Referenced by `Artifact` and `ExecutionResult` via `blob_id`.
-   **Ownership:** The Evidence Store.
-   **Lifecycle:** A `Blob` is created once and is never modified or deleted. It is permanent and immutable.
-   **Validation:** The `blob_id` MUST be the valid SHA-256 hash of the `content`.

---

## 2. `Artifact`

-   **Purpose:** A declarative, stateless proposal for a single filesystem change, produced by the **Builder**.
-   **Fields:**
    -   `artifact_id` (str, PK): A unique identifier for the proposal.
    -   `operation` (Enum: `CREATE_FILE`, `UPDATE_FILE`, `DELETE_FILE`, `CREATE_DIRECTORY`, `DELETE_DIRECTORY`).
    -   `path` (Path): The absolute path of the file or directory to be affected.
    -   `blob_id_before` (Optional[str], FK -> `Blob`): The expected content hash *before* an `UPDATE` or `DELETE` operation.
    -   `blob_id_after` (Optional[str], FK -> `Blob`): The proposed content hash for a `CREATE` or `UPDATE` operation.
-   **Relationships:** Belongs to a `TaskExecution`. References `Blob`.
-   **Ownership:** The `TaskExecution` record.
-   **Lifecycle:** Created by the `Builder`, consumed by the `Executor`. It is immutable upon creation.

---

## 3. `ExecutionContext`

-   **Purpose:** An immutable snapshot of the environment at the moment of execution, captured by the **Executor**.
-   **Fields:**
    -   `context_id` (str, PK): A hash of the context's contents.
    -   `timestamp` (datetime): UTC timestamp of capture.
    -   `working_directory` (str): The absolute CWD.
    -   `os_type` (str): e.g., "Linux", "Darwin", "Windows".
    -   `python_version` (str).
    -   `environment_variables_hash` (str): A SHA-256 hash of sorted environment variables to provide a verifiable signature without storing sensitive data.
-   **Relationships:** Referenced by `ExecutionResult`.
-   **Ownership:** The Evidence Store.
-   **Lifecycle:** Created by the `Executor` before every operation. It is permanent and immutable.

---

## 4. `ExecutionResult`

-   **Purpose:** A raw, factual, and uninterpreted record of an operation's outcome, produced by the **Executor**. It contains **no judgment**.
-   **Fields:**
    -   `result_id` (str, PK): A unique identifier for this result.
    -   `context_id` (str, FK -> `ExecutionContext`): A reference to the execution environment.
    -   `command_description` (str): A description of the operation attempted.
    -   `start_time` (datetime), `end_time` (datetime), `duration_ms` (float).
    -   `exit_code` (Optional[int]): The integer exit code from a subprocess. `0` indicates the process terminated without error, but implies nothing about correctness.
    -   `stdout_blob_id` (Optional[str], FK -> `Blob`).
    -   `stderr_blob_id` (Optional[str], FK -> `Blob`).
-   **Relationships:** Belongs to a `TaskExecution`. References `ExecutionContext` and `Blob`.
-   **Ownership:** The `TaskExecution` record.
-   **Lifecycle:** Created by the `Executor` after every operation. It is a permanent, immutable historical record.

---

## 5. `TaskExecution`

-   **Purpose:** The central, mutable "journal" or "transaction log" that links a `Task` to all its associated artifacts and results.
-   **Fields:**
    -   `execution_id` (str, PK): A unique identifier for this execution attempt.
    -   `task_id` (str, FK -> `Task`).
    -   `status` (Enum: `PENDING`, `PLANNING`, `BUILDING`, `EXECUTING`, `VERIFYING`, `COMPLETED_SUCCESS`, `COMPLETED_FAILURE`).
    -   `proposed_artifact_ids` (List[str], FK -> `Artifact`).
    -   `execution_result_ids` (List[str], FK -> `ExecutionResult`).
    -   `verification_report_id` (Optional[str], FK -> `VerificationReport`).
-   **Relationships:** The central hub model, linking all other major contracts for a given task.
-   **Ownership:** The Orchestrator / State Manager.
-   **Lifecycle:** Created by the `Manager`. It is mutable during its active lifecycle and becomes immutable upon reaching a terminal state (`COMPLETED_SUCCESS` or `COMPLETED_FAILURE`).

---

## 6. Contract Governance

-   **Versioning:** All Kernel Contracts will adhere to a versioning scheme. Any breaking change (e.g., removing a field) requires an accepted Architectural Decision Record (ADR) and a major version bump.
-   **Extension Strategy:** Prefer adding new, optional fields over modifying existing required ones to maintain backward compatibility.
