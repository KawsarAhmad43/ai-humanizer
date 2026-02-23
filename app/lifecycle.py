from contextlib import asynccontextmanager
from fastapi import FastAPI
from infrastructure.logging import logger
# We import services here to ensure they are initialized (though they are global singletons)
from services.orchestrator.orchestrator import orchestrator_service

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Application startup: Initializing services...")
    # Add any explicit initialization here (e.g. warming up models, connecting DBs)
    # Currently, models are lazy-loaded or loaded on import, so we just log.
    
    yield
    
    # Shutdown
    logger.info("Application shutdown: Cleaning up resources...")
    # Close DB connections if any explicit close is needed
    # e.g., await database.disconnect() or redis.close()
