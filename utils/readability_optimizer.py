import re
from infrastructure.logging import logger

class ReadabilityOptimizer:
    def calculate_flesch_kincaid(self, text: str) -> float:
        """
        Calculates the Flesch-Kincaid Grade Level.
        Formula: 0.39 * (total_words / total_sentences) + 11.8 * (total_syllables / total_words) - 15.59
        """
        words = self._count_words(text)
        sentences = self._count_sentences(text)
        syllables = self._count_syllables(text)

        if words == 0 or sentences == 0:
            return 0.0

        grade = 0.39 * (words / sentences) + 11.8 * (syllables / words) - 15.59
        return round(grade, 2)

    def _count_words(self, text: str) -> int:
        return len(re.findall(r'\w+', text))

    def _count_sentences(self, text: str) -> int:
        return max(1, len(re.findall(r'[.!?]+', text)))

    def _count_syllables(self, text: str) -> int:
        text = text.lower()
        words = re.findall(r'\w+', text)
        total_syllables = 0
        for word in words:
            total_syllables += self._syllable_count(word)
        return total_syllables

    def _syllable_count(self, word: str) -> int:
        word = word.lower()
        count = 0
        vowels = "aeiouy"
        if word[0] in vowels:
            count += 1
        for index in range(1, len(word)):
            if word[index] in vowels and word[index - 1] not in vowels:
                count += 1
        if word.endswith("e"):
            count -= 1
        if count == 0:
            count += 1
        return count

    def optimize_readability(self, text: str, target_grade: float = 9.5) -> str:
        """
        Adjusts text to target a specific readability grade.
        For now, this just reports the score and performs minor adjustments.
        """
        current_grade = self.calculate_flesch_kincaid(text)
        logger.info(f"Current Flesch-Kincaid Grade Level: {current_grade}")
        
        # Simple rule: If grade is too high (>12), split long sentences
        if current_grade > 12.0:
            logger.debug("Readability too complex. Splitting long sentences.")
            sentences = re.split(r'([.!?]+)', text)
            new_sentences = []
            for i in range(0, len(sentences)-1, 2):
                s = sentences[i]
                p = sentences[i+1]
                if len(s.split()) > 25:
                    mid = len(s.split()) // 2
                    words = s.split()
                    new_sentences.append(" ".join(words[:mid]) + ". " + " ".join(words[mid:]).capitalize() + p)
                else:
                    new_sentences.append(s + p)
            text = " ".join(new_sentences)
            
        return text

readability_optimizer = ReadabilityOptimizer()
