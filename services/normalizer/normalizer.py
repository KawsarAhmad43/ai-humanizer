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
        Preserves newlines for structural integrity.
        """
        logger.debug("Normalizing text...")
        
        lines = text.split('\n')
        normalized_lines = []
        
        for line in lines:
            line = line.strip()
            if not line:
                normalized_lines.append("")
                continue
                
            # 1. Remove excessive spaces (but keep line)
            line = re.sub(r'[ \t]+', ' ', line)
            
            # 2. Fix common typos and contractions
            words = line.split()
            line_words = []
            for word in words:
                clean_word = word.lower()
                if clean_word in self.typo_map:
                    replacement = self.typo_map[clean_word]
                    if word[0].isupper():
                        replacement = replacement.capitalize()
                    line_words.append(replacement)
                else:
                    line_words.append(word)
            
            normalized_lines.append(" ".join(line_words))
            
        return "\n".join(normalized_lines)

normalizer_service = NormalizerService()
