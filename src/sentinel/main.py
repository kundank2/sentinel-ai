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

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def run_health_checks(llm_provider, repo_service, arch_service):
    """Performs critical startup health checks."""
    logger.info("Performing startup health checks...")
    
    # 1. LLM Health Check
    llm_health = await llm_provider.health_check()
    if not llm_health.healthy:
        raise HealthCheckError(f"LLM provider health check failed: {llm_health.message}")
    logger.info("LLM provider is responsive.")
    
    # 2. Model Availability Check
    available_models = [model.name for model in await llm_provider.list_models()]
    if config.llm.model_name not in available_models:
        raise HealthCheckError(f"Configured model '{config.llm.model_name}' not found in LLM provider. Available models: {available_models}")
    logger.info(f"Required model '{config.llm.model_name}' is available.")

    # 3. Repository Health Check
    try:
        repo_service.load()
        logger.info("Repository Intelligence service loaded successfully.")
    except Exception as e:
        raise HealthCheckError(f"Repository Intelligence service failed to load: {e}")

    # 4. Architecture Health Check
    arch_report = arch_service.validate_repository()
    if arch_report.status != "PASS":
        raise HealthCheckError(f"Architecture validation failed: {len(arch_report.violations)} violations found.")
    logger.info("Architecture validation passed.")
    
    logger.info("All health checks passed.")

async def main():
    """Asynchronous main function to run the Sentinel AI agent workflow."""
    try:
        # 1. Initialize Services
        logger.info("Initializing Sentinel services...")
        llm_provider = LLMProviderFactory.create(config.llm)
        repo_service = RepositoryService(root_path=Path(__file__).resolve().parent.parent)
        arch_service = ArchitectureService(repo_service)

        # 2. Run Health Checks
        await run_health_checks(llm_provider, repo_service, arch_service)

        # 3. Create the Orchestrator
        orchestrator = Orchestrator(
            llm_provider=llm_provider,
            repo_service=repo_service,
            arch_service=arch_service,
        )

        # 4. Main Application Loop
        while True:
            objective = input("\nEnter objective (or 'exit' to quit): ")
            if not objective or objective.lower() == 'exit':
                print("Exiting.")
                break
            
            logging.info(f"Orchestrating objective: '{objective}'...")
            result = await orchestrator.handle_objective(objective)

            print("\n--- Orchestration Complete ---")
            if hasattr(result, 'model_dump_json'):
                print(result.model_dump_json(indent=2))
            else:
                print(result)

    except SentinelError as e:
        logger.error(f"A Sentinel-specific error occurred: {e}", exc_info=True)
    except Exception as e:
        logger.error(f"An unexpected error occurred: {e}", exc_info=True)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nApplication terminated by user.")
