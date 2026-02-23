import sys
import os
import asyncio

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from services.ingestion import ingestion_service
from infrastructure.logging import logger

async def main():
    # Expecting the CSV to be in a 'data' folder
    # Ensure data folder exists
    os.makedirs("data", exist_ok=True)
    
    DATASET_PATH = "data/AI_Human.csv" 
    
    try:
        logger.info("Starting ingestion via script...")
        result = await ingestion_service.ingest_csv(DATASET_PATH, limit=50)
        logger.info(f"Ingestion complete: {result}")
    except Exception as e:
        logger.error(f"Ingestion failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())
