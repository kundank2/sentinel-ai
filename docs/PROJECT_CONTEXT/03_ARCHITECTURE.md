# Sentinel AI: System Architecture

## 1. High-Level Architecture

Sentinel's architecture is designed as a pipeline of specialized intelligence layers, ensuring a clear, unidirectional data flow from user intent to verified outcome.

```
+------------------------------------------------+
|                  User Interface                  |
|              (CLI, Future Web UI)                |
+------------------------------------------------+
                         |
                         v
+------------------------------------------------+
|               Orchestration Layer              |
|                  [Orchestrator]                  |
+------------------------------------------------+
                         |
                         v
+------------------------------------------------+
|              Intent Intelligence Layer           |
| [IntentRouter] -> [CapabilityRegistry]         |
+------------------------------------------------+
                         |
                         v
+------------------------------------------------+
|                   Agent Layer                    |
| [Planner] [Builder] [Verifier] [Knowledge]...  |
+------------------------------------------------+
                         |
                         v
+------------------------------------------------+
|                Intelligence Services             |
| [RepositorySvc] [ArchitectureSvc] [MemorySvc]  |
+------------------------------------------------+
                         |
                         v
+------------------------------------------------+
|                   Runtime Layer                  |
|                   [Executor]                     |
+------------------------------------------------+
                         |
                         v
+------------------------------------------------+
|                Kernel & Data Layer               |
| [Contracts] [LLM Providers] [OS/Filesystem]    |
+------------------------------------------------+
```

## 2. Execution & Data Flow

The workflow begins with a user objective and proceeds through the layers:

1.  **Objective -> Intent:** The **Orchestrator** receives the user's objective and passes it to the **IntentRouter**.
2.  **Intent -> Capability -> Route:** The `IntentRouter` classifies the intent (e.g., `ENGINEERING_TASK`), checks the `CapabilityRegistry` for an available capability (e.g., `PLAN`), and routes the task to the appropriate agent or service.
3.  **Route -> Agent Execution:**
    -   If the route is the **PlannerAgent**, it consumes the objective and produces a `Plan`.
    -   If the route is the **RepositoryService**, it executes a query and returns repository data.
    -   If the route is the **ArchitectureService**, it runs a validation and returns an `ArchitectureReport`.
4.  **Plan -> Build -> Verify:** For an engineering task, the `Orchestrator` will then manage the subsequent flow, passing the `Plan` to the `Builder`, the resulting `Artifacts` to the `Verifier`, and so on.
5.  **Evidence & Reporting:** Throughout the process, the `Executor` generates factual `ExecutionResult` objects, which the `Verifier` uses to create a `VerificationReport`. The `Reporter` then summarizes the outcome.

## 3. Agent Communication

Communication remains mediated through the **Kernel Contracts**. The introduction of the Intent Layer formalizes the initial dispatch, ensuring that agents are only invoked for tasks that match their designated capabilities.
