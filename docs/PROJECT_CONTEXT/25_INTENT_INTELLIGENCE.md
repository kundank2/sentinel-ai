# Sentinel AI: Intent Intelligence & Capability Framework

## 1. Purpose

The Intent Intelligence subsystem is a critical architectural layer that sits between the user and the agent execution pipeline. Its primary purpose is to **understand the user's intent** before deciding **how to act**.

This prevents a major architectural flaw where the system incorrectly assumes every user request is a software engineering task.

## 2. Architecture

The framework consists of three core components that work in sequence:

**User Objective -> [Intent Classifier] -> [Capability Registry] -> [Intent Router] -> Correct Agent**

### a. Intent Classifier
-   **Responsibility:** To analyze the user's raw text objective and classify it into a predefined `Intent` (e.g., `ENGINEERING_TASK`, `REPOSITORY_QUERY`, `GENERAL_KNOWLEDGE`).
-   **Implementation:** The initial version uses a simple keyword-based classifier. This is a placeholder for a more sophisticated LLM-based classification model in a future phase.

### b. Capability Registry
-   **Responsibility:** To act as the single source of truth for all actions the Sentinel platform can perform. Each `Capability` is a formally registered and described action.
-   **Implementation:** The registry is a class that holds a dictionary of `CapabilityDetails` models, defining each capability's name, description, responsible agent, and current availability status (`is_available`).

### c. Intent Router
-   **Responsibility:** To make the final decision on how to handle a user objective.
-   **Workflow:**
    1.  It receives the `ClassifiedIntent` from the classifier.
    2.  It checks the `CapabilityRegistry` to see if the required capability is available.
    3.  If available, it routes the objective to the appropriate, pre-wired agent or service (e.g., `PlannerAgent`, `RepositoryService`).
    4.  If the capability is not available or the intent is `UNKNOWN`, it returns a clear error message to the user.

## 3. Impact on Other Agents

### Planner Agent
The `PlannerAgent`'s contract has been hardened. It is no longer allowed to invent abstract tasks like "research online."
-   The `Task` model within a `Plan` now contains a mandatory `capability` field.
-   The Planner's system prompt is dynamically constructed to include a list of all currently **available** capabilities from the `CapabilityRegistry`.
-   The Planner is explicitly forbidden from generating a task that requires a capability not on this list. This grounds its plans in the reality of the system's current abilities.

## 4. Example Routing Logic

-   **User Input:** "Create a new FastAPI service for user authentication."
    -   **Intent:** `ENGINEERING_TASK`
    -   **Capability:** `PLAN`
    -   **Route:** `PlannerAgent`

-   **User Input:** "What is the purpose of the Executor agent?"
    -   **Intent:** `GENERAL_KNOWLEDGE`
    -   **Capability:** `KNOWLEDGE_QUERY`
    -   **Route:** `KnowledgeAgent` (or returns "Not Available" if not implemented)

-   **User Input:** "Find all classes related to data models."
    -   **Intent:** `REPOSITORY_QUERY`
    -   **Capability:** `REPOSITORY_SEARCH`
    -   **Route:** `RepositoryService`
