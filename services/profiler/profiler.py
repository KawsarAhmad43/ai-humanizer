import statistics
import re
from infrastructure.logging import logger

class ProfilerService:
    def analyze(self, text: str) -> dict:
        """
        Analyzes the text to extract style metrics.
        Useful for guiding the rewriter or evaluating the input diversity.
        """
        logger.debug("Profiling text...")
        
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if not sentences:
            return {"avg_sentence_length": 0, "variance": 0}
            
        words = text.split()
        word_count = len(words)
        
        lengths = [len(s.split()) for s in sentences]
        avg_len = statistics.mean(lengths)
        variance = statistics.variance(lengths) if len(lengths) > 1 else 0
        
        # Simple complexity heuristic: avg_sentence_length + unique_word_ratio
        unique_words = len(set(words))
        unique_ratio = unique_words / word_count if word_count > 0 else 0
        complexity = (avg_len * 0.5) + (unique_ratio * 10)
        
        logger.debug(f"Word Count: {word_count}, Avg Sentence Length: {avg_len:.1f}, Complexity: {complexity:.2f}")
        
        return {
            "word_count": word_count,
            "sentence_count": len(sentences),
            "avg_sentence_length": avg_len,
            "sentence_length_variance": variance,
            "complexity_score": complexity
        }

profiler_service = ProfilerService()
