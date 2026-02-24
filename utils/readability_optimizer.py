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

    def optimize_readability(self, text: str, target_grade: float = 7.5) -> str:
        """
        Adjusts text to target a specific readability grade.
        Preserves list structures by processing line by line.
        """
        lines = text.split('\n')
        processed_lines = []
        
        # Regex to detect list items
        list_pattern = r'^(\s*([-*•]|\d+\.|\w\.)\s+)(.*)$'
        
        for line in lines:
            match = re.match(list_pattern, line)
            if match:
                marker = match.group(1)
                content = match.group(3)
                # Optimize the content of the list item
                optimized_content = self._optimize_chunk(content)
                processed_lines.append(f"{marker}{optimized_content}")
            elif line.strip():
                # Regular paragraph
                processed_lines.append(self._optimize_chunk(line))
            else:
                processed_lines.append(line)
                
        return "\n".join(processed_lines)

    def _optimize_chunk(self, text: str) -> str:
        """Internal readability optimization for a text chunk."""
        current_grade = self.calculate_flesch_kincaid(text)
        
        # Aggressive rule: If grade is too high (>8), split sentences
        if current_grade > 8.0:
            sentences = re.split(r'([.!?]+)', text)
            new_sentences = []
            safe_split_words = ["and", "but", "because", "so", "which"]
            
            for i in range(0, len(sentences)-1, 2):
                s = sentences[i]
                p = sentences[i+1]
                words = s.split()
                
                if len(words) > 18:
                    start_idx = len(words) // 4
                    end_idx = 3 * (len(words) // 4)
                    
                    split_point = -1
                    for idx in range(start_idx, end_idx):
                        if ',' in words[idx] or words[idx].lower() in safe_split_words:
                            split_point = idx
                            break
                    
                    if split_point != -1:
                        part1 = " ".join(words[:split_point+1]).rstrip(',')
                        part2 = " ".join(words[split_point+1:])
                        new_sentences.append(part1 + ". " + part2[0].upper() + part2[1:] + p)
                    else:
                        mid = len(words) // 2
                        new_sentences.append(" ".join(words[:mid]) + ". " + " ".join(words[mid:]).capitalize() + p)
                else:
                    new_sentences.append(s + p)
            text = " ".join(new_sentences)
            
        return text

readability_optimizer = ReadabilityOptimizer()
