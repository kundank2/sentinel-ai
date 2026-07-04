# Sentinel AI: Repository Inspection Protocol

## 1. Purpose

This document defines the mandatory protocol for inspecting the project repository. No `Builder` agent may generate or modify code without first completing this protocol. The purpose is to provide the agent with the necessary context of the existing codebase to prevent hallucinations, duplication, and integration errors.

This protocol is executed by the **Repository Inspector** agent, or as the first step by a **Builder** agent.

## 2. Inspection Checklist

The following items must be inspected and their results loaded into the agent's context before proceeding with a build task.

### Step 1: Filesystem Structure
-   **Action:** List all files and directories under `src/`.
-   **Purpose:** To understand the current project layout and confirm the correct paths for new or modified files.
-   **Reference:** `04_FOLDER_STRUCTURE.md`.

### Step 2: Existing Classes and APIs
-   **Action:** For the modules relevant to the current task, identify all public classes and their public methods.
-   **Purpose:** To prevent the invention of methods or classes that do not exist. This is the most critical step for preventing `AttributeError` and `ImportError` failures.
-   **Reference:** `07_EXISTING_APIS.md` (as a primary source), and direct source code inspection as a fallback.

### Step 3: Constructor and Method Signatures
-   **Action:** For every API that will be used, inspect the exact constructor (`__init__`) and method signatures, including parameter names, types, and return types.
-   **Purpose:** To prevent `TypeError` exceptions caused by calling methods with incorrect arguments.
-   **Reference:** `07_EXISTING_APIS.md` and source code.

### Step 4: Dependencies and Imports
-   **Action:** Review `requirements.txt` and the existing `import` statements in relevant files.
-   **Purpose:** To ensure that any required libraries are available and to reuse existing imports rather than adding redundant ones.

### Step 5: Configuration
-   **Action:** Review `src/sentinel/config.py` and the project's `.env` file structure.
-   **Purpose:** To understand how the application is configured and to use existing configuration objects rather than hardcoding values.

### Step 6: Version Compatibility
-   **Action:** Check the versions of key libraries and tools listed in `16_PROJECT_STATE.md` (e.g., Python, Pydantic).
-   **Purpose:** To ensure that generated code is compatible with the project's existing technology stack (e.g., using Pydantic V2 syntax, not V1).

### Step 7: Documentation Compatibility
-   **Action:** Cross-reference the findings from the source code with the contents of the `PROJECT_CONTEXT` documentation.
-   **Purpose:** To identify and flag any discrepancies where the documentation is out of sync with the actual implementation.

## 3. Stop Conditions

The agent **MUST STOP** and report a failure if any of the following conditions are met during inspection:

-   A required file or directory for the task does not exist.
-   A dependency API documented in `07_EXISTING_APIS.md` does not match the signature found in the source code.
-   The agent is instructed to modify a file that does not exist (unless the operation is `CREATE_FILE`).
-   A circular dependency is detected.
