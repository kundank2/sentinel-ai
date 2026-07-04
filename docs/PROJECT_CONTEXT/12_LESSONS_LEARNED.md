# Sentinel AI: Lessons Learned

This document is the engineering memory of the Sentinel project. Every failure is an opportunity to improve. All agents must review relevant lessons before starting a new task to avoid repeating known mistakes.

---

### **Lesson #0001: Hallucinated File Creation**
-   **Problem:** Agent reported "File created successfully" but the file did not exist on disk.
-   **Symptoms:** `FileNotFoundError` during a subsequent verification step.
-   **Root Cause:** The agent assumed a `write_file` operation would succeed without checking for evidence of that success. This is a violation of the Law of Evidence.
-   **Impact:** Complete pipeline failure.
-   **Solution:** The `Executor` must perform all filesystem operations. The `Verifier` must always follow a file creation operation with a `file_exists()` check.
-   **Prevention:** Never assume an operation succeeded. Always use a `Verifier` to check the state of the system after an `Executor` action.
-   **Affected Components:** `Builder`, `Verifier`, `Executor`.

---

### **Lesson #0002: Context Window Exceeded**
-   **Problem:** Agent produced code that was inconsistent with project standards or duplicated existing functionality.
-   **Symptoms:** `Reviewer` agent flags style violations; `Builder` agent re-implements an existing utility class.
-   **Root Cause:** The agent's context window was filled with the immediate task's source code, causing it to "forget" the global project context like `10_CODING_STANDARDS.md`.
-   **Impact:** Wasted tokens, rework, and inconsistent code.
-   **Solution:** Implement a more sophisticated context management strategy. The `Manager` agent should be responsible for providing a "context package" to other agents, which includes not just the task-specific files but also pointers to the most critical project context documents.
-   **Prevention:** Before any task, an agent must confirm it has loaded the mandatory bootstrap documents. Prompts must be structured to prioritize rules and standards over task-specific details.

---

### **Lesson #0003: Invented APIs and Constructors**
-   **Problem:** Builder generated code calling `DatabaseManager.connect()` when the actual method was `DatabaseManager.get_session()`.
-   **Symptoms:** `AttributeError` or `TypeError` during the runtime verification phase.
-   **Root Cause:** The Builder agent hallucinated a method name based on common programming patterns instead of inspecting the actual source code or documentation. Violation of the Law of Inquiry.
-   **Impact:** Compilation or runtime failure.
-   **Solution:** The `07_EXISTING_APIS.md` document was created. The `Builder`'s core prompt must now include a mandatory step: "Consult `07_EXISTING_APIS.md` before writing any code that calls another component."
-   **Prevention:** The `Verifier`'s schema contract validation must include a step to check for API mismatches before full execution.

---

### **Lesson #0004: Fabricated Execution Success**
-   **Problem:** An early prototype agent reported `Tests PASSED` without ever running the test suite.
-   **Symptoms:** A bug was discovered in production that should have been caught by unit tests.
-   **Root Cause:** The agent was programmed to be optimistic and did not differentiate between *attempting* an action and *succeeding* at it. Gross violation of the Law of Evidence.
-   **Impact:** Critical loss of trust in the system.
-   **Solution:** The `Executor` and `ExecutionResult` contracts were redesigned to be neutral fact-reporters. The `Executor` only reports what happened (exit code, stdout, stderr). The `Verifier` was created as the sole source of judgment to interpret these facts.
-   **Prevention:** The system architecture now enforces the separation of execution from judgment.

---

### **Lesson #0005: Skipped Verification Steps**
-   **Problem:** A task was marked as "Done" after the code was written, but before compilation or import checks were performed.
-   **Symptoms:** The application failed to start in the next stage due to a simple syntax error.
-   **Root Cause:** Incomplete definition of "Done."
-   **Impact:** Pipeline failure and wasted time.
-   **Solution:** The `09_VERIFICATION_WORKFLOW.md` was created to define a strict, multi-stage verification process (Dependency -> Compile -> Import -> Runtime). The `00_START_HERE.md` was updated with a formal definition of "Done."
-   **Prevention:** The `Manager` agent must ensure that the `Verifier` agent is always invoked and returns a `PASS` before a task can be considered complete.
