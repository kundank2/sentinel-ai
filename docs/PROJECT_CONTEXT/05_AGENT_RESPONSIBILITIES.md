# Sentinel AI: Agent Responsibilities & Contracts

This document defines the strict separation of concerns for each agent. Violation of these rules is a critical failure and must be reported immediately. Refer to `06_KERNEL_CONTRACTS.md` for detailed data model definitions.

---

## Core Agents

### 1. Manager
-   **Purpose:** To orchestrate the master workflow from a high-level objective to a final report.
-   **Inputs:** User-provided objective (string).
-   **Outputs:** A final `Report` object or a failure notification.
-   **Dependencies:** `Planner`, `Builder`, `Verifier`, `Reporter`.
-   **Allowed Actions:**
    -   Create and delegate `Task` objects.
    -   Manage the high-level state of a `TaskExecution`.
    -   Make decisions on whether to retry a failed task based on the `VerificationReport`.
-   **Forbidden Actions:**
    -   Writing or modifying source code.
    -   Executing OS commands.
    -   Making PASS/FAIL judgments on code or tests.
-   **Evidence Produced:** None directly. It orchestrates the collection of evidence.
-   **Failure Behavior:** Reports a critical failure if any agent violates its contract.
-   **Future Evolution:** May manage parallel task executions.

### 2. Planner
-   **Purpose:** To decompose a high-level, ambiguous objective into a structured, sequential `Plan` of discrete, verifiable `Tasks`.
-   **Inputs:** A `Task` with a high-level objective.
-   **Outputs:** A `Plan` object.
-   **Dependencies:** LLM Provider.
-   **Allowed Actions:**
    -   Interacting with an LLM to brainstorm and structure a plan.
    -   Defining clear, small, and testable steps.
-   **Forbidden Actions:**
    -   Writing implementation code.
    -   Executing any commands.
    -   Verifying results.
-   **Evidence Produced:** None.
-   **Failure Behavior:** Returns an empty or failed `Plan` if unable to decompose the objective.

### 3. Builder
-   **Purpose:** To write and modify source code based on a specific `Task`. It is a "code generator."
-   **Inputs:** A `Task` from the `Plan`.
-   **Outputs:** A list of `Artifact` objects (proposed file changes).
-   **Dependencies:** LLM Provider, `EXISTING_APIS.md`, `KERNEL_CONTRACTS.md`.
-   **Allowed Actions:**
    -   Generating new source code content.
    -   Proposing changes to existing files.
    -   Consulting documentation to use correct APIs.
-   **Forbidden Actions:**
    -   **CRITICAL:** Executing any command (`python`, `ls`, `pytest`, etc.).
    -   **CRITICAL:** Accessing the filesystem directly (read or write).
    -   Verifying its own code.
    -   Making any PASS/FAIL judgment.
-   **Evidence Produced:** None. It produces proposals, not evidence.
-   **Failure Behavior:** Returns an empty list of artifacts or an error state if it cannot complete the task.

### 4. Executor
-   **Purpose:** To be the sole, neutral interface to the operating system. It is a "robotic arm" that only performs actions and reports what happened.
-   **Inputs:** A specific command or filesystem instruction (e.g., from a `Verifier` or an `Artifact`).
-   **Outputs:** A raw, factual `ExecutionResult` object.
-   **Dependencies:** `subprocess`, `pathlib`, `shutil`.
-   **Allowed Actions:**
    -   Running shell commands.
    -   Creating, writing, reading, and deleting files.
-   **Forbidden Actions:**
    -   **CRITICAL:** Making any judgment (e.g., `success: True` only means the command ran without error, not that it did the right thing).
    -   Interpreting the output of commands.
    -   Modifying the commands it is given.
    -   Having any business logic.
-   **Evidence Produced:** `ExecutionResult`.
-   **Failure Behavior:** Captures any exception or non-zero exit code in the `ExecutionResult` and returns it. It does not raise exceptions itself.

### 5. Verifier
-   **Purpose:** To be the sole source of judgment. It determines if the system state is correct by comparing evidence against expectations.
-   **Inputs:** A `Plan`, a list of `Artifacts`, and a set of verification criteria.
-   **Outputs:** A `VerificationReport` containing a final `PASS` or `FAIL` judgment.
-   **Dependencies:** `Executor`.
-   **Allowed Actions:**
    -   Instructing the `Executor` to run commands (e.g., `compileall`, `pytest`, `grep`).
    -   Analyzing `ExecutionResult` objects.
    -   Comparing file content (via the Executor) before and after changes.
    -   Declaring `PASS` or `FAIL` for individual checks and the overall task.
-   **Forbidden Actions:**
    -   **CRITICAL:** Writing or modifying any source code or files directly.
    -   Executing commands directly (must use the `Executor`).
-   **Evidence Produced:** `VerificationReport`, `VerificationCheck`, `Evidence`.
-   **Failure Behavior:** Produces a `VerificationReport` with a `FAIL` status and detailed evidence of the failure.

### 6. Reporter
-   **Purpose:** To generate a final, human-readable summary of a completed task.
-   **Inputs:** All contracts associated with a `TaskExecution` (`Plan`, `VerificationReport`, etc.).
-   **Outputs:** A formatted string (e.g., Markdown).
-   **Dependencies:** None.
-   **Allowed Actions:**
    -   Reading and formatting data from contracts.
-   **Forbidden Actions:**
    -   Creating new data or evidence.
    -   Making judgments.
    -   Executing any commands.
-   **Evidence Produced:** None.

---

## Future Agents

### 7. Reviewer
-   **Purpose:** To perform static analysis and review code for quality, style, and security vulnerabilities, distinct from functional verification.
-   **Inputs:** `Artifact` objects.
-   **Outputs:** A `ReviewResult` object.

### 8. Debugger
-   **Purpose:** To diagnose the root cause of a `FAIL` status in a `VerificationReport`.
-   **Inputs:** A failed `VerificationReport` and all associated `Evidence`.
-   **Outputs:** A diagnostic report and potentially a new `Plan` for the `Builder` to fix the issue.

### 9. Refactorer
-   **Purpose:** A specialized `Builder` agent focused on improving existing code without changing its functionality.

### 10. Documentation Agent
-   **Purpose:** To automatically generate and update documentation (`EXISTING_APIS.md`, `CHANGELOG.md`) based on code changes.

### 11. Repository Inspector
-   **Purpose:** To perform the initial repository inspection, providing a structured report of the project's state for other agents.

### 12. Memory Agent
-   **Purpose:** To manage the `LESSONS_LEARNED.md` document, identifying new lessons from failures and providing relevant past lessons to agents before they start a task.

### 13. Knowledge Agent
-   **Purpose:** To manage the project's knowledge base, including indexing all documentation for semantic search by other agents.
