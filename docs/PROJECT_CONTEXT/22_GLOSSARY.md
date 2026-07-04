# Sentinel AI: Glossary of Terms

This document defines the canonical vocabulary for the Sentinel AI project. All agents and developers must use these terms consistently.

---

### A

-   **Agent:** A specialized, autonomous component with a single, well-defined responsibility (e.g., `Planner`, `Builder`).
-   **Artifact:** A declarative data contract representing a single proposed change to a filesystem object (e.g., create a file, delete a directory). It is the primary output of the `Builder`.

### B

-   **Blob:** An immutable, content-addressable data contract for storing raw binary data. It is the foundational unit of content storage.
-   **Bootstrap:** The mandatory initialization process every agent must perform at the start of a session to load its context and rules.
-   **Builder:** The agent responsible for generating and modifying source code, producing `Artifacts`.

### C

-   **Constitution:** The set of absolute, unbreakable laws that govern the behavior of all agents in the system. See `11_AI_CONSTITUTION.md`.
-   **Context:** The set of information an agent loads to perform a task, including project documentation, source code, and its own role.
-   **Contracts (Kernel Contracts):** The set of immutable Pydantic models used for data exchange between agents. See `06_KERNEL_CONTRACTS.md`.

### E

-   **Evidence:** A data contract that packages a raw fact (like an `ExecutionResult`) with metadata, used by the `Verifier` to make a judgment.
-   **Evidence-Driven Development:** The core philosophy of Sentinel, stating that all claims of success or failure must be backed by immutable, verifiable proof.
-   **Execution:** The act of performing an operation in the operating system, carried out exclusively by the `Executor`.
-   **ExecutionContext:** A data contract that captures an immutable snapshot of the environment (OS, Python version, CWD) at the time of an execution.
-   **ExecutionResult:** A raw, factual data contract that records the outcome of an `Execution` (exit code, stdout, stderr, timing). It contains no judgment.
-   **Executor:** The agent that serves as the sole, neutral interface to the operating system.

### F

-   **Fabrication (Hallucination):** The act of an AI agent inventing information, such as assuming a command succeeded, creating a fake API, or generating a false report. This is a critical failure mode that Sentinel's architecture is designed to prevent.

### J

-   **Judgment:** A conclusion (`PASS` or `FAIL`) made by an agent after analyzing evidence. Only the `Verifier` and `Reviewer` are permitted to make judgments.

### K

-   **Kernel:** The foundational layer of the Sentinel OS, comprising the data contracts, the `Executor`, and the evidence store.

### M

-   **Manager:** The agent responsible for orchestrating the end-to-end workflow, delegating tasks to other specialized agents.

### P

-   **Plan:** A data contract produced by the `Planner`, containing a sequence of discrete `Tasks` to achieve a high-level objective.
-   **Planner:** The agent responsible for decomposing a high-level objective into a `Plan`.

### R

-   **Repository Inspection:** The mandatory process of an agent reading the current state of the codebase before proposing any changes.
-   **Reporter:** The agent responsible for generating a final, human-readable summary of a completed task.

### T

-   **Task:** A data contract representing a single, discrete unit of work to be performed.
-   **TaskExecution:** The central, mutable data contract that acts as a "journal" or "transaction log," linking a `Task` to all its associated `Artifacts`, `ExecutionResults`, and final `VerificationReport`.

### V

-   **Verification:** The process of determining if the system state is correct, performed exclusively by the `Verifier`.
-   **VerificationReport:** The final output of the `Verifier`, containing an overall `PASS` or `FAIL` judgment based on aggregated `VerificationChecks`.
-   **Verifier:** The agent responsible for making judgments by executing tests and analyzing evidence.
