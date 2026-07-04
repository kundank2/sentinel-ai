"""
Main entry point for the Sentinel AI application.
"""
import asyncio
import logging
from pathlib import Path

from sentinel.config import config
from sentinel.core.orchestrator import Orchestrator
from sentinel.llm.factory import LLMProviderFactory
from sentinel.repository import RepositoryService
from sentinel.architecture import ArchitectureService
from sentinel.exceptions import SentinelError, HealthCheckError
from sentinel.architecture.models import ArchitectureReport

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def log_architecture_violations(report: ArchitectureReport):
    """Logs detailed information about each architecture violation."""
    for violation in report.violations:
        details = [
            "----------------------------------------",
            f"Violation Type: {violation.type.value}",
            f"Severity:       {violation.severity.value}",
            f"Source:         {violation.source}",
            f"Target:         {violation.target}",
            f"Rule:           {violation.message.split(':')[0]}",
            f"Description:    {violation.message}",
            "Suggested Fix:  Review the layer definitions in `layer_graph.py` or dependency rules in `dependency_rules.py`.",
            "----------------------------------------",
        ]
        logger.error("\n".join(details))

async def run_health_checks(llm_provider, repo_service, arch_service):
    """Performs critical startup health checks."""
    logger.info("Performing startup health checks...")
    
    llm_health = await llm_provider.health_check()
    if not llm_health.healthy:
        raise HealthCheckError(f"LLM provider health check failed: {llm_health.message}")
    logger.info("LLM provider is responsive.")
    
    available_models = [model.name for model in await llm_provider.list_models()]
    if config.llm.model_name not in available_models:
        raise HealthCheckError(f"Configured model '{config.llm.model_name}' not found. Available: {available_models}")
    logger.info(f"Required model '{config.llm.model_name}' is available.")

    repo_service.load()
    logger.info("Repository Intelligence service loaded successfully.")

    arch_report = arch_service.validate_repository()
    if arch_report.status != "PASS":
        log_architecture_violations(arch_report)
        raise HealthCheckError(f"Architecture validation failed: {len(arch_report.violations)} violations found. See logs for details.")
    logger.info("Architecture validation passed.")
    
    logger.info("All health checks passed.")

async def main():
    """Asynchronous main function to run the Sentinel AI agent workflow."""
    llm_provider = None
    try:
        logger.info("Initializing Sentinel services...")
        llm_provider = LLMProviderFactory.create(config.llm)
        # Correctly set the root_path to the project's root directory
        repo_service = RepositoryService(root_path=Path(__file__).resolve().parent.parent.parent)
        arch_service = ArchitectureService(repo_service)

        await run_health_checks(llm_provider, repo_service, arch_service)

        orchestrator = Orchestrator(
            llm_provider=llm_provider,
            repo_service=repo_service,
            arch_service=arch_service,
        )

        while True:
            objective = input("\nEnter objective (or 'exit' to quit): ")
            if not objective or objective.lower() == 'exit':
                print("Exiting.")
                break
            
            result = await orchestrator.handle_objective(objective)

            print("\n--- Orchestration Complete ---")
            if hasattr(result, 'model_dump_json'):
                print(result.model_dump_json(indent=2))
            else:
                print(result)

    except HealthCheckError as e:
        logger.error(f"A critical health check failed: {e}")
    except SentinelError as e:
        logger.error(f"A Sentinel-specific error occurred: {e}", exc_info=True)
    except Exception as e:
        logger.error(f"An unexpected error occurred: {e}", exc_info=True)
    finally:
        if llm_provider:
            await llm_provider.close()
            logger.info("LLM provider session closed.")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nApplication terminated by user.")
