# Sentinel AI: End-to-End Development Workflow

This document defines the complete, mandatory workflow for all development tasks, from initial objective to final report.

---

### Phase 1: Task Initiation & Planning

1.  **Bootstrap:** The assigned **Manager Agent** starts and completes the bootstrap protocol defined in `00_START_HERE.md`.
2.  **Receive Objective:** The Manager receives a high-level objective from the user or an automated trigger.
3.  **Create Task:** The Manager formalizes the objective into a `Task` contract and creates a `TaskExecution` journal to track its lifecycle.
4.  **Delegate to Planner:** The Manager delegates the `TaskExecution` to the **Planner Agent**.
5.  **Generate Plan:** The Planner analyzes the objective, consults relevant documentation, and produces a `Plan` object containing a sequence of discrete, verifiable sub-tasks. The `TaskExecution` status is updated to `PLANNING`.

---

### Phase 2: Build & Implementation

6.  **Delegate to Builder:** The Manager delegates the `TaskExecution` (now containing the `Plan`) to the **Builder Agent**.
7.  **Iterate Through Tasks:** For each `Task` in the `Plan`:
    a. **Inspect Dependencies:** The Builder reads `07_EXISTING_APIS.md`, `06_KERNEL_CONTRACTS.md`, and any relevant source files to understand the current state and available tools.
    b. **Generate Code:** The Builder generates the necessary code and/or content changes.
    c. **Produce Artifacts:** The Builder packages these changes into a list of `Artifact` objects (e.g., `CREATE_FILE`, `UPDATE_FILE`).
8.  **Update Journal:** The Builder adds the `Artifact` IDs to the `TaskExecution` journal. The status is updated to `BUILDING`.

---

### Phase 3: Execution & Verification

9.  **Delegate to Verifier:** The Manager delegates the `TaskExecution` (now with `Artifacts`) to the **Verifier Agent**.
10. **Create Verification Plan:** The Verifier creates a plan of checks based on the task, as defined in `09_VERIFICATION_WORKFLOW.md`.
11. **Execute & Gather Evidence:** The Verifier instructs the **Executor** to apply the `Artifacts` and run all verification commands (compile, lint, test, etc.). It collects every `ExecutionResult` as `Evidence`. The `TaskExecution` status is updated to `VERIFYING`.
12. **Judge:** The Verifier analyzes all `Evidence` and produces a `VerificationReport` with a final `PASS` or `FAIL` judgment.

---

### Phase 4: Reporting & Completion

13. **Handle Failure (If Applicable):** If the `VerificationReport` is a `FAIL`, the Manager may decide to either:
    a. Halt execution and report the failure.
    b. Delegate back to the Planner or a `Debugger` agent to create a new plan to fix the issue.
14. **Delegate to Reporter:** If the `VerificationReport` is a `PASS`, the Manager delegates the completed `TaskExecution` to the **Reporter Agent**.
15. **Generate Report:** The Reporter generates the final human-readable report.
16. **Freeze State:** The `TaskExecution` is marked as `COMPLETED_SUCCESS` and becomes immutable.
17. **Update Project State:** A system agent updates `02_CURRENT_STATUS.md` and `16_PROJECT_STATE.md` to reflect the completion of the task.
18. **Deploy (Future):** In future phases, a `Deployer` agent would handle deployment to staging or production environments.
