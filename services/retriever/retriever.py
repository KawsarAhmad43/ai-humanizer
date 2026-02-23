from app.configs.config import settings
from infrastructure.logging import logger
from models.vector.encoder import MemoryEncoder
from infrastructure.vector_store import vector_store

class RetrieverService:
    def __init__(self):
        # We need the encoder to embed the query text
        self.encoder = MemoryEncoder()

    def retrieve_style_context(self, text: str, limit: int = 3) -> list[str]:
        """
        Retrieves human text chunks that are structurally/stylistically similar to the input.
        """
        logger.debug("Retrieving style context...")
        
        # Embed the input text (query)
        # We use 'search_query' task type if the model supports it to optimize retrieval
        query_vector = self.encoder.embed([text], task_type="search_query")[0]
        
        # Search Qdrant
        results = vector_store.search(query_vector, limit=limit)
        
        # Extract text payloads and truncate to prevent content leakage
        context_chunks = []
        for hit in results:
            if hit.payload and "text" in hit.payload:
                # Truncate to 400 chars: enough for style, too short for content takeover
                text_content = hit.payload["text"]
                if len(text_content) > 400:
                    text_content = text_content[:400] + "..."
                context_chunks.append(text_content)
                
        logger.debug(f"Retrieved {len(context_chunks)} chunks.")
        return context_chunks

retriever_service = RetrieverService()
