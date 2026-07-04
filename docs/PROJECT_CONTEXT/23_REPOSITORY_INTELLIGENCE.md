# Sentinel AI: Repository Intelligence Engine

## 1. Purpose

The Repository Intelligence Engine is a core subsystem of the Sentinel platform, designed to provide all AI agents with a factual, verifiable, and queryable understanding of the project's source code. It acts as the "eyes" of the system, replacing guesswork and hallucination with static analysis.

This subsystem is the foundation for features like:
-   Automated API documentation generation (`07_EXISTING_APIS.md`).
-   Accurate dependency analysis for the `Builder` agent.
-   Detection of circular dependencies.
-   Providing context-aware code snippets to the LLM.
-   Impact analysis of proposed code changes.

## 2. Architecture

The engine is composed of several modular, single-responsibility components:

-   **`RepositoryScanner`**: Traverses the `src/` directory to discover all Python source files. It supports **incremental scanning** by comparing file content hashes to a cached manifest, ensuring only new or modified files are processed.
-   **`ASTParser`**: Uses Python's built-in `ast` module to parse a single source file into a structured `Module` object. It captures a rich set of metadata, including classes, functions (sync and async), methods, decorators, parameters, type hints, docstrings, and base classes. It maintains a parent stack during traversal for contextual accuracy.
-   **`SymbolIndex`**: An in-memory database that stores and indexes all symbols discovered by the parser. Each symbol is assigned a stable, unique identifier (`symbol_id`), and can be looked up via this ID or its fully qualified name (FQN).
-   **`DependencyGraph`**: Builds a directed graph of relationships between modules based on their `import` statements. It features an **import resolver** that can distinguish between internal project dependencies and external libraries.
-   **`APIExtractor`**: Consumes data from the `SymbolIndex` to automatically generate the content for `07_EXISTING_APIS.md`.
-   **`RepositoryCache`**: A file-based cache that stores the parsed index and graph. It uses a collective hash of all source files as its primary key, ensuring data consistency. It also manages a manifest to clean up stale cache entries intelligently.
-   **`RepositoryService`**: The main public-facing service that integrates all the above components and provides a clean query API (`find_symbol`, `find_dependencies`, etc.) for other agents.

## 3. Workflow

1.  On startup, the `RepositoryService` is initialized.
2.  It calculates a collective hash of all `*.py` files in the `src/` directory.
3.  It checks the `RepositoryCache` for an entry matching this hash.
4.  **Cache Hit:** If a valid cache entry is found, the service loads the pre-parsed `SymbolIndex` and `DependencyGraph` from the cache file, resulting in a near-instantaneous startup.
5.  **Cache Miss:** If no valid cache exists (i.e., files have changed), the `RepositoryScanner` is invoked to parse only the new or modified files. The resulting `Module` objects are used to update the `SymbolIndex` and `DependencyGraph`. This new data is then saved to the cache.
6.  **Artifact Generation:** After a successful scan, the service automatically invokes the `APIExtractor` to regenerate `07_EXISTING_APIS.md` and saves a complete `repository_snapshot.json`.
7.  Other agents can now query the `RepositoryService` for up-to-date information.

## 4. Constraints & Guarantees

-   **Static Analysis Only:** The engine **never** imports or executes the project's source code during analysis. It uses the `ast` module to parse the code as text, which is a safe and reliable method that avoids runtime side effects or dependency issues.
-   **Factual Basis:** All information provided by this service is based directly on the content of the source code files on disk at the time of the scan. It is the ground truth of the repository's state.
