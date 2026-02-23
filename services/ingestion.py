import pandas as pd
import os
from app.configs.config import settings
from infrastructure.vector_store import vector_store
from models.vector.encoder import MemoryEncoder
from qdrant_client.http import models
from infrastructure.logging import logger

class IngestionService:
    def __init__(self):
        # Initialize encoder lazily or on init
        self.encoder = MemoryEncoder()

    async def ingest_csv(self, file_path: str, limit: int = 50):
        """
        Ingests data from a CSV file.
        Expects columns 'text' and 'generated' (1 for AI, 0 for Human).
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        logger.info(f"Reading dataset from {file_path}...")
        try:
            df = pd.read_csv(file_path)
        except Exception as e:
            logger.error(f"Error reading CSV: {e}")
            raise ValueError(f"Invalid CSV format: {e}")
        
        # Validation
        if 'text' not in df.columns:
            raise ValueError("CSV must contain 'text' column.")

        # Process Human Texts (for RAG retrieval)
        # Assuming all uploaded data is Human if user intends to train from it.
        # Alternatively, honor 'generated' logic if present, but since user said "all human", we take all.
        if 'generated' in df.columns:
             # Legacy support: if generated column exists, we can log how many are labeled human/AI
             pass
             
        human_texts = df['text'].head(limit).tolist()
        logger.info(f"Found {len(human_texts)} human texts for embedding.")

        points = []
        if human_texts:
            logger.info("Embedding Human texts...")
            human_embeddings = self.encoder.embed(human_texts, task_type="search_document")
            
            for i, (text, vector) in enumerate(zip(human_texts, human_embeddings)):
                points.append(
                    models.PointStruct(
                        id=i, # Simple ID strategy. In prod, use UUIDs.
                        vector=vector,
                        payload={"text": text, "type": "human", "source": "ingested_dataset"}
                    )
                )
            
            logger.info(f"Upserting {len(points)} human text chunks...")
            vector_store.upsert(points)

        return {"status": "success", "processed_human_texts": len(points)}

    async def ingest_dataframe(self, df: pd.DataFrame):
        """
        Ingests directly from a DataFrame (useful for flexibility).
        """
        # Logic similar to above, can be refactored further
        pass

ingestion_service = IngestionService()
