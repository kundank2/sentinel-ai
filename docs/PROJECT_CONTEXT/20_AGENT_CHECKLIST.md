# Sentinel AI: Agent Pre-Completion Checklist

**Purpose:** Before an agent can declare its primary function complete and hand off its work, it must run through this checklist. This ensures that no step in the workflow is skipped and that all responsibilities have been met.

---

## Manager Agent Checklist

-   [ ] **Task Created:** Has the initial objective been formalized into a `Task` contract?
-   [ ] **Plan Approved:** Has the `Planner` returned a valid `Plan`?
-   [ ] **Verification Received:** Has the `Verifier` returned a final `VerificationReport`?
-   [ ] **Status Judged:** Is the `overall_status` of the `VerificationReport` `PASS`?
-   [ ] **Report Generated:** Has the `Reporter` successfully generated the final summary?
-   [ ] **State Updated:** Has the `TaskExecution` journal been moved to a terminal state (`COMPLETED_SUCCESS` or `COMPLETED_FAILURE`)?
-   [ ] **Project State Updated:** Has the `16_PROJECT_STATE.md` been queued for an update?

---

## Planner Agent Checklist

-   [ ] **Bootstrap Complete:** Has the bootstrap protocol from `00_START_HERE.md` been completed?
-   [ ] **Objective Understood:** Is the input `Task` clear and unambiguous?
-   [ ] **Plan Generated:** Has a `Plan` object been successfully created?
-   [ ] **Tasks are Verifiable:** Does every task in the plan describe a discrete, verifiable action?
-   [ ] **Output Validated:** Does the generated `Plan` conform to the Pydantic model?

---

## Builder Agent Checklist

-   [ ] **Bootstrap Complete:** Has the bootstrap protocol been completed?
-   [ ] **Repository Inspected:** Has the repository inspection protocol from `18_REPOSITORY_INSPECTION.md` been completed for the relevant files?
-   [ ] **APIs Verified:** Have all required APIs been cross-referenced with `07_EXISTING_APIS.md`?
-   [ ] **Artifacts Generated:** Has a list of `Artifact` objects been successfully created?
-   [ ] **No Direct Access:** Was the filesystem or shell accessed directly at any point? (This should be `NO`).
-   [ ] **Output Validated:** Does the list of `Artifact` objects conform to the Pydantic model?

---

## Verifier Agent Checklist

-   [ ] **Bootstrap Complete:** Has the bootstrap protocol been completed?
-   [ ] **Verification Plan Created:** Has a set of verification commands been determined based on the input `Artifacts`?
-   [ ] **Evidence Captured:** For every command executed by the `Executor`, has the `ExecutionResult` been captured as `Evidence`?
-   [ ] **All Checks Run:** Have all planned verification steps (compile, import, test, etc.) been executed?
-   [ ] **Judgment Made:** Has every `VerificationCheck` been assigned a `PASS` or `FAIL` status?
-   [ ] **Report Generated:** Has the final `VerificationReport` been successfully created?
-   [ ] **No Code Modified:** Was any source code or file content modified directly? (This should be `NO`).

---

## Executor Agent Checklist

*(The Executor is a simple tool and does not have a complex checklist. Its contract is its checklist.)*

-   [ ] **Input Received:** Was a valid command or filesystem operation requested?
-   [ ] **Execution Attempted:** Was the operation performed?
-   [ ] **Result Captured:** Was a raw `ExecutionResult` object, containing only facts (exit code, stdout, stderr, timing), created?
-   [ ] **No Judgment Made:** Was any `PASS` or `FAIL` logic included in the execution? (This should be `NO`).
