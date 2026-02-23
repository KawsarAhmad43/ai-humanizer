from qdrant_client import QdrantClient
from qdrant_client.http import models
from app.configs.config import settings
from infrastructure.logging import logger

class VectorStore:
    def __init__(self):
        self.client = QdrantClient(host=settings.QDRANT_HOST, port=settings.QDRANT_PORT)
        self.collection_name = settings.COLLECTION_NAME
        self.vector_size = settings.EMBEDDING_DIMENSION
        self._ensure_collection()

    def _ensure_collection(self):
        """Ensures the collection exists with the correct configuration."""
        try:
            collection_info = self.client.get_collection(self.collection_name)
            existing_size = collection_info.config.params.vectors.size
            
            if existing_size != self.vector_size:
                logger.warning(f"Dimension mismatch for {self.collection_name}: existing={existing_size}, expected={self.vector_size}. Recreating...")
                self.client.delete_collection(self.collection_name)
                self._create_collection()
            else:
                logger.info(f"Connected to Qdrant collection: {self.collection_name} (dim={existing_size})")
        except Exception:
            logger.info(f"Collection {self.collection_name} not found. Creating...")
            self._create_collection()

    def _create_collection(self):
        """Internal helper to create the collection."""
        self.client.create_collection(
            collection_name=self.collection_name,
            vectors_config=models.VectorParams(size=self.vector_size, distance=models.Distance.COSINE),
        )
        logger.info(f"Collection {self.collection_name} created with dimension {self.vector_size}.")

    def search(self, vector: list[float], limit: int = 3):
        """Search for similar vectors."""
        try:
            # Use query_points instead of search for newer qdrant-client versions
            results = self.client.query_points(
                collection_name=self.collection_name,
                query=vector,
                limit=limit
            ).points
            return results
        except Exception as e:
            logger.error(f"Error searching vector store: {e}")
            return []

    def upsert(self, points: list[models.PointStruct]):
        """Upload vectors to the store."""
        try:
            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )
            logger.info(f"Upserted {len(points)} points.")
        except Exception as e:
            logger.error(f"Error upserting to vector store: {e}")

# Global instance
vector_store = VectorStore()
