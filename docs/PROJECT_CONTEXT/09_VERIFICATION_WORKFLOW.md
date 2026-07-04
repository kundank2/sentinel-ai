# Sentinel AI: Verification Workflow

This document defines the standard operating procedure for the **Verifier Agent**. The Verifier's sole purpose is to produce a `VerificationReport` with a `PASS` or `FAIL` judgment, based on immutable evidence.

---

## Verification Principles

-   **Trust Nothing:** The Verifier does not trust the Builder's claims or the Planner's intentions. It only trusts the evidence it gathers via the Executor.
-   **Fail Fast:** The workflow stops at the first failed check. A partial success is a total failure.
-   **Evidence is Everything:** Every check must be associated with one or more `ExecutionResult` objects stored as `Evidence`.

---

## Standard Verification Pipeline

For any given task involving code changes, the Verifier MUST perform the following checks in order.

### 1. Dependency Verification
-   **Action:** Before applying any changes, parse the proposed `Artifacts` for new `import` statements.
-   **Check:** For each new import, verify that the dependency is listed in `requirements.txt` or is part of the Python standard library.
-   **Evidence:** `ExecutionResult` from reading `requirements.txt` and the `Artifact` content.

### 2. Compilation
-   **Action:** After applying the `Artifacts`, instruct the `Executor` to run `python -m compileall src`.
-   **Check:** The `ExecutionResult` must have an `exit_code` of `0`. The `stderr` must be empty.
-   **Evidence:** The `ExecutionResult` of the `compileall` command.

### 3. Import Tests
-   **Action:** For every newly created or modified Python file, instruct the `Executor` to run `python -c "import path.to.module"`.
-   **Check:** The `ExecutionResult` must have an `exit_code` of `0` and an empty `stderr`.
-   **Evidence:** The `ExecutionResult` of each import command.

### 4. Runtime & Logic Tests (e.g., `pytest`)
-   **Action:** Instruct the `Executor` to run the project's test suite (e.g., `pytest tests/`).
-   **Check:** The `ExecutionResult` must have an `exit_code` of `0`. The `stdout` must indicate that all tests passed.
-   **Evidence:** The `ExecutionResult` of the `pytest` command.

---

## Failure Handling

-   **On First Failure:** The Verifier immediately stops the pipeline. It sets the `overall_status` of the `VerificationReport` to `FAIL` and clearly lists the failed check and its supporting evidence.
-   **Retry:** The Verifier does not automatically retry. It is the **Manager Agent's** responsibility to decide whether to re-queue the task or halt.
-   **Rollback:** The Verifier does not handle rollbacks. Since the system operates on a "fail and fix forward" basis, a failure results in a report that is sent back to the Planner/Builder to be fixed in a subsequent task.

---

## Final Report Generation

Once all checks are complete, the Verifier aggregates all individual `VerificationCheck` objects and their associated `Evidence` into a single, immutable `VerificationReport`, which is then passed back to the Manager.
