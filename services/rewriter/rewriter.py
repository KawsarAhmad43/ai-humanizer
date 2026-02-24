import asyncio
import nltk
import re
from models.client import LLMClient
from infrastructure.logging import logger

# Ensure NLTK data is available
for resource in ['tokenizers/punkt', 'tokenizers/punkt_tab']:
    try:
        nltk.data.find(resource)
    except LookupError:
        nltk.download(resource.split('/')[-1], quiet=True)
from nltk.tokenize import sent_tokenize

class RewriterService:
    def __init__(self):
        self.llm = LLMClient()
        
    def chunk_text(self, text: str, max_chunk_size: int = 1500) -> list[str]:
        """
        Splits text into chunks, respecting paragraph and list boundaries.
        Processes line by line to preserve structure.
        """
        lines = text.split('\n')
        chunks = []
        current_chunk = []
        current_length = 0
        
        for line in lines:
            line = line.strip()
            if not line:
                if current_chunk:
                    chunks.append("\n".join(current_chunk))
                    current_chunk = []
                    current_length = 0
                continue
                
            if current_length + len(line) > max_chunk_size and current_chunk:
                chunks.append("\n".join(current_chunk))
                current_chunk = []
                current_length = 0
            
            current_chunk.append(line)
            current_length += len(line)
            
        if current_chunk:
            chunks.append("\n".join(current_chunk))
            
        return [c for c in chunks if len(c.strip()) > 5]

    async def rewrite_chunk(self, chunk: str, strategy: str, tone: str) -> str:
        """
        Rewrites a single chunk.
        Note: The LLMClient is synchronous, so we run it in a thread to allow asyncio to handle other tasks
        (though depending on the model lock, true parallelism might fail, but this structure fits the requirement).
        """
        # We wrap the sync call in to_thread to keep the event loop non-blocking
        loop = asyncio.get_running_loop()
        try:
            # Note: models/client.py generate() takes (input_text, context_chunks, tone)
            # But the prompt expects {strategy_summary}, {chunk}, {tone}
            # We need to adapt the LLMClient or pass the strategy as context.
            # Let's adjust LLMClient to match the new interface or adapt here.
            # Best practice: Adapt here. We treat 'strategy' as the context list for now, 
            # or we need to update LLMClient.generate to generic **kwargs.
            # Let's try to update LLMClient.generate to be more flexible in the next step.
            # For now, I'll assume LLMClient.generate accepts 'strategy_summary' if I update it.
            # WAIT: I can't pass 'strategy' to 'context_chunks' param of generate() directly if the types mismatch.
            # I will update LLMClient in the next step.
            
            # Using a simplified call for now, assuming I update LLMClient
            rewritten = await loop.run_in_executor(
                None, 
                self.llm.generate, 
                chunk, 
                [strategy], 
                tone
            )
            
            # 1. Replace specific dash variations but PRESERVE em-dashes (—) for bypass style
            # This regex catches: - (hyphen), – (en), ‐ (hyphen), ‑ (non-breaking), ‒ (figure)
            # We exclude \u2014 (em-dash) and \u2015 (horizontal bar if it looks like em-dash)
            rewritten = re.sub(r'[\u2010-\u2013\u2212]', ', ', rewritten)
            # rewritten = rewritten.replace("--", ", ") # Let LLM decide on dash usage
            
            # 2. Clean extra whitespace but PRESERVE newlines
            rewritten = re.sub(r'[ \t]+', ' ', rewritten).strip()
            
            return rewritten if len(rewritten) > 5 else chunk
        except Exception as e:
            logger.error(f"Error rewriting chunk: {e}")
            return chunk # Fallback to original

    async def rewrite_parallel(self, text: str, context_chunks: list[str], tone: str) -> str:
        """
        Rewrites the text in parallel batches for efficiency.
        """
        logger.info(f"Rewriting text with tone: {tone}")
        
        # 1. Create Strategy Summary from Context
        strategy_summary = "Mimic the following style:\n" + "\n- ".join(context_chunks)
        
        # 2. Chunk text - Increase size for better coherence (Dynamic Larger Chunking)
        chunks = self.chunk_text(text, max_chunk_size=1500)
        logger.info(f"Split text into {len(chunks)} chunks.")
        
        if not chunks:
            return text

        # 3. Batch Inference
        # We can process all chunks in one batch if the GPU memory allows, 
        # or split into mini-batches if needed. For Gemma-3-4B, 2-4 chunks is usually safe.
        mini_batch_size = 4
        all_rewritten = []
        
        loop = asyncio.get_running_loop()
        
        for i in range(0, len(chunks), mini_batch_size):
            batch_chunks = chunks[i:i + mini_batch_size]
            batch_strategies = [strategy_summary] * len(batch_chunks)
            batch_tones = [tone] * len(batch_chunks)
            
            rewritten_batch = await loop.run_in_executor(
                None, 
                self.llm.generate_batch, 
                batch_chunks, 
                [[s] for s in batch_strategies], # LLM expects list of list of chunks
                batch_tones
            )
            
            # Post-processing per chunk
            for rewritten in rewritten_batch:
                # Replace specific dash variations but PRESERVE em-dashes (—)
                rewritten = re.sub(r'[\u2010-\u2013\u2212]', ', ', rewritten)
                # Clean extra whitespace but PRESERVE newlines
                rewritten = re.sub(r'[ \t]+', ' ', rewritten).strip()
                all_rewritten.append(rewritten)
        
        # 4. Merge chunks with double newline for paragraph separation
        final_text = "\n\n".join(all_rewritten)
        return final_text

rewriter_service = RewriterService()
