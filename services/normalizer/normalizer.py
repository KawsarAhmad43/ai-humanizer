import re
from infrastructure.logging import logger

class NormalizerService:
    def __init__(self):
        # Basic typo mappings (expand as needed or use a library)
        self.typo_map = {
            "teh": "the",
            "hte": "the",
            "dont": "do not",
            "cant": "can not",
            "wont": "will not",
            "its": "it is",
            "im": "i am"
        }
        
    def normalize(self, text: str) -> str:
        """
        Cleans text, fixes typos, and expands contractions to prepare for rewriting.
        """
        logger.debug("Normalizing text...")
        
        # 1. Remove excessive whitespace
        text = " ".join(text.split())
        
        # 2. Fix common typos and contractions
        # Note: A real implementation would use a more robust tokenizer/spacy, but this is a fast regex approach
        words = text.split()
        normalized_words = []
        for word in words:
            clean_word = word.lower()
            if clean_word in self.typo_map:
                # Maintain original casing if possible (simple heuristic)
                replacement = self.typo_map[clean_word]
                if word[0].isupper():
                    replacement = replacement.capitalize()
                normalized_words.append(replacement)
            else:
                normalized_words.append(word)
        
        normalized_text = " ".join(normalized_words)
        
        return normalized_text

normalizer_service = NormalizerService()
