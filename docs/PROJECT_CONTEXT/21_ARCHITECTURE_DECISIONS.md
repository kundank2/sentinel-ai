# Sentinel AI: Architectural Decision Records (ADR)

This document serves as a log of significant architectural decisions made during the project's lifecycle. Each entry provides context, justification, and consequences for the decision.

---

### **ADR-001: Adoption of an Evidence-Driven, Multi-Agent Architecture**

-   **Status:** Accepted
-   **Date:** 2024-08-01
-   **Decision:** The system will be architected as a pipeline of specialized, single-responsibility AI agents (Planner, Builder, Executor, Verifier, etc.) rather than a single, monolithic agent. All agent actions and their outcomes must be captured as immutable evidence.
-   **Reason:** Monolithic AI agents are prone to hallucination, role-crossing (e.g., verifying their own code), and producing untrustworthy results. A multi-agent system with strict separation of concerns enforces a verifiable, auditable workflow. The "Evidence-Driven" approach is the core solution to the problem of AI fabrication.
-   **Alternatives Considered:**
    -   A single, powerful agent given a high-level goal. (Rejected due to lack of verifiability and high risk of hallucination).
    -   A traditional software architecture with AI integrated as a simple code-completion tool. (Rejected as not ambitious enough to meet the project's autonomy goals).
-   **Impact:** This is the foundational decision for the entire project. It necessitates the creation of distinct agent classes, a central orchestrator, and a robust set of data contracts for communication. It increases initial complexity but provides long-term reliability and auditability.

---

### **ADR-002: Implementation of Immutable, Content-Addressable Storage (`Blob`)**

-   **Status:** Accepted
-   **Date:** 2024-08-01
-   **Decision:** All raw content, including source code and command outputs, will be stored in an immutable `Blob` object, referenced by its SHA-256 hash. Other contracts will store the `blob_id`, not the content itself.
-   **Reason:**
    1.  **Integrity:** Content-addressing guarantees that the data has not been tampered with.
    2.  **Deduplication:** The same content is only ever stored once, saving space.
    3.  **Lightweight Contracts:** Keeps other data models like `Artifact` and `ExecutionResult` small and efficient, as they only need to store a hash instead of potentially large amounts of text or binary data.
-   **Alternatives Considered:** Storing raw content directly within the `Artifact` or `ExecutionResult` models. (Rejected due to data duplication, lack of integrity guarantees, and inefficient data transfer).
-   **Impact:** Requires a content-addressable storage mechanism (which can be a simple key-value store or a more complex system). Adds a layer of indirection but significantly improves the robustness of the evidence chain.

---

### **ADR-003: Strict Separation of Executor and Verifier**

-   **Status:** Accepted
-   **Date:** 2024-08-01
-   **Decision:** The `Executor` agent is forbidden from making judgments (PASS/FAIL). Its sole responsibility is to execute commands and report raw facts. The `Verifier` agent is the sole authority on judging whether an outcome is a success or failure.
-   **Reason:** This enforces the "Separation of Fact from Judgment" principle. An executor that makes judgments is unreliable (e.g., it might not understand that a `grep` command with exit code 1 is not an error). A neutral, fact-reporting `Executor` provides clean, unbiased evidence for the `Verifier` to analyze.
-   **Alternatives Considered:** A single "Test" agent that both runs and evaluates tests. (Rejected as it violates the separation of concerns and re-introduces the risk of a component verifying its own actions).
-   **Impact:** Requires two distinct agents and a clear data contract (`ExecutionResult`) to pass information between them. This is a core part of the system's reliability.
