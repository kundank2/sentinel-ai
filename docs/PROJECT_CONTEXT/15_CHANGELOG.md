# Sentinel AI: Changelog

All notable changes to this project will be documented in this file. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

---

## [Unreleased]

### Added
-   `ARCH-001`: Established the foundational `PROJECT_CONTEXT` documentation framework, including the AI Constitution, Agent Responsibilities, and Kernel Contracts.
-   `ARCH-002`: Defined the initial project structure, including `src`, `docs`, `tests`, `prompts`, and `reports` directories.

### Changed
-   (None)

### Deprecated
-   (None)

### Removed
-   (None)

### Fixed
-   (None)

### Security
-   (None)

---

## [0.1.0] - YYYY-MM-DD - Initial Design Phase

### Added
-   Initial architectural design specifications for the Sentinel Operating System.
-   First draft of Kernel Contracts (`Blob`, `Artifact`, `ExecutionResult`, `TaskExecution`).
-   Conceptual design for the core agent pipeline (Manager, Planner, Builder, Executor, Verifier, Reporter).

---
## Migration Notes

### Migrating from vX.X.X to vY.Y.Y
-   **Breaking Change:** The `Example` field was removed from the `ExampleContract`.
-   **Action Required:** All agents consuming `ExampleContract` must be updated to remove references to the `Example` field.
