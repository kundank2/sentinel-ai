# Sentinel AI: Engineering Principles

This document explains the core engineering principles that form the foundation of the Sentinel architecture. Understanding *why* the system is designed this way is as important as knowing *how* it works.

---

### 1. Why Builder Cannot Verify: The Principle of Independent Verification

-   **Principle:** A component cannot be the objective judge of its own work.
-   **Explanation:** Allowing the `Builder` agent, which writes code, to also verify it would create a fundamental conflict of interest. It might overlook its own errors, "hallucinate" a successful test run, or lack the specialized tools to perform rigorous checks.
-   **Implementation:** The `Verifier` is a separate, independent agent with a single mandate: to prove, with evidence, whether the system state is correct. This separation is the cornerstone of Sentinel's reliability.

### 2. Why Executor Cannot Judge: The Principle of Factual Neutrality

-   **Principle:** The layer that interacts with the world must only report facts, not interpret them.
-   **Explanation:** The `Executor` is the system's interface to the operating system. If it were to interpret results (e.g., deciding that a non-zero exit code is "bad"), it would be embedding policy and judgment in a low-level tool. This makes the system brittle. For example, some shell commands use non-zero exit codes to report states that are not errors (e.g., `grep` returning 1 for "no matches found").
-   **Implementation:** The `Executor` returns a raw `ExecutionResult` containing the exit code, stdout, and stderr. The `Verifier` is responsible for interpreting these facts within the context of the specific task and making a `PASS` or `FAIL` judgment.

### 3. Why We Separate Intent from Capability: The Principle of Deliberate Action

-   **Principle:** The system must understand *what* is being asked before it decides *how* to act.
-   **Explanation:** A system that directly maps user input to an execution engine is architecturally flawed. It might incorrectly try to write code when asked a question, or fail to use a specialized tool because it defaults to a single workflow.
-   **Implementation:** The **Intent Intelligence** layer sits at the front of the pipeline. It classifies the user's goal (the `Intent`) and maps it to a registered `Capability`. This ensures that only engineering tasks are sent to the `Planner`, while repository queries are sent to the `RepositoryService`, and so on. This makes the system's behavior deliberate and correct.

### 4. Why Evidence is Immutable: The Principle of Auditable History

-   **Principle:** The historical record of what happened must be tamper-proof.
-   **Explanation:** To trust the system, we must be able to audit its actions. If `ExecutionResult` objects or `Blob` content could be changed after the fact, the entire chain of evidence would be compromised. An immutable history allows for perfect reproducibility and post-mortem analysis.
-   **Implementation:** All evidence-related contracts are designed to be immutable upon creation. New states are created by new actions, not by modifying old records.

### 5. Why Repository Inspection is Mandatory: The Principle of Contextual Awareness

-   **Principle:** An agent cannot perform meaningful work without first understanding its environment.
-   **Explanation:** An LLM without context will hallucinate. Before writing a single line of code, the `Builder` must know what files already exist, what APIs are available, and what coding standards it must follow. Attempting to code "blind" is the primary source of errors in naive AI code generation.
-   **Implementation:** The bootstrap process and the development workflow mandate that repository inspection is the first step of any build task.

### 6. Why Local-First AI: The Principle of Security and Control

-   **Principle:** A software engineering system must have full control over its core intellectual property and operational environment.
-   **Explanation:** Relying on third-party, cloud-based LLM APIs introduces significant risks: data privacy concerns (sending proprietary code to an external service), vendor lock-in, unpredictable costs, and network-related failures.
-   **Implementation:** Sentinel is designed to use local, open-source LLMs via Ollama as its default, ensuring that all operations remain within the user's secure environment.

### 7. Why Documentation is Treated as Code: The Principle of a Single Source of Truth

-   **Principle:** The documentation that describes the system and the system itself must never be out of sync.
-   **Explanation:** Outdated documentation is worse than no documentation. In an AI-driven system, it is actively harmful, as it provides the AI with incorrect information, leading to flawed plans and implementations.
-   **Implementation:** The `PROJECT_CONTEXT` is a set of version-controlled documents. Any architectural change requires a change to these documents. Future agents will be tasked with automatically verifying and updating this documentation to ensure it always reflects the current state of the code.
