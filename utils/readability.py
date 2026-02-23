import re

class Readability:
    @staticmethod
    def count_syllables(word):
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

    @staticmethod
    def flesch_kincaid_grade(text):
        sentences = re.split(r'[.!?]+', text)
        sentences = [s for s in sentences if s.strip()]
        if not sentences:
            return 0
            
        words = re.findall(r'\b\w+\b', text)
        if not words:
            return 0
            
        syllables = sum(Readability.count_syllables(word) for word in words)
        
        avg_sentence_length = len(words) / len(sentences)
        avg_syllables_per_word = syllables / len(words)
        
        score = 0.39 * avg_sentence_length + 11.8 * avg_syllables_per_word - 15.59
        return round(score, 1)

    @staticmethod
    def gunning_fog(text):
        sentences = re.split(r'[.!?]+', text)
        sentences = [s for s in sentences if s.strip()]
        if not sentences:
            return 0
            
        words = re.findall(r'\b\w+\b', text)
        if not words:
            return 0
            
        complex_words = sum(1 for word in words if Readability.count_syllables(word) >= 3)
        
        avg_sentence_length = len(words) / len(sentences)
        percentage_complex_words = (complex_words / len(words)) * 100
        
        score = 0.4 * (avg_sentence_length + percentage_complex_words)
        return round(score, 1)
