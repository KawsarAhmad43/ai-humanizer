import math
from collections import Counter
import re

class TextMetrics:
    @staticmethod
    def type_token_ratio(text):
        """
        Calculates Type-Token Ratio (TTR) - a measure of lexical diversity.
        """
        words = re.findall(r'\b\w+\b', text.lower())
        if not words:
            return 0.0
        return len(set(words)) / len(words)

    @staticmethod
    def shannon_entropy(text):
        """
        Calculates Shannon Entropy of the text - a measure of randomness/information content.
        """
        if not text:
            return 0.0
            
        # Character-level entropy
        char_counts = Counter(text)
        total_chars = len(text)
        entropy = 0
        
        for count in char_counts.values():
            p = count / total_chars
            entropy -= p * math.log2(p)
            
        return entropy

    @staticmethod
    def sentence_burstiness(text):
        """
        Calculates the variance of sentence structures based on length.
        """
        sentences = re.split(r'[.!?]+', text)
        sentences = [s for s in sentences if s.strip()]
        if len(sentences) < 2:
            return 0.0
            
        lengths = [len(s.split()) for s in sentences]
        mean = sum(lengths) / len(lengths)
        variance = sum((x - mean) ** 2 for x in lengths) / len(lengths)
        
        return math.sqrt(variance) # Standard Deviation as a proxy for burstiness
