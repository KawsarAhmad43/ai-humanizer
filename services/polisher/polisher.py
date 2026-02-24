import re
import random
import nltk
from infrastructure.logging import logger

# Ensure NLTK data is available
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

class PolisherService:
    def __init__(self):
        self.natural_transitions = [
            "Empirically,", "Paradoxically,", "Notably,", "Theoretically,",
            "Consequently,", "Accordingly,", "Withal,", "Nevertheless,",
            "Nonetheless,", "In this context,", "In addition,"
        ]
        self.bypass_vocab_map = {
            "people": "mass", "speed up": "hie up", "images": "look-alike",
            "themes": "composition", "caching": "depot", "plugin": "stash",
            "comments": "remark", "revisions": "rewrite", "delivery network": "rescue net",
            "serve": "dish", "provide": "dish", "loading": "freight",
            "express": "convey", "scores": "rafts", "tips": "tap",
            "better": "dear", "speed": "rush", "install": "instal", "total": "tot",
            "ranking": "ranking", "sales": "sale", "WordPress": "wordPress",
            "make": "cause", "site": "set", "popular": "democratic", "convert": "convince",
            "reduce": "trim", "increase": "hike", "work": "sack", "scroll": "roll",
            "content": "blame", "bog down": "quag", "clean up": "sporty up",
            "seconds": "endorsement", "worry": "care", "boost": "pressurise",
            "like": "ilk", "lean": "mean", "faster": "riotous", "themes": "composition",
            "theme": "composition", "motifs": "composition", "motif": "composition",
            "designs": "composition", "design": "composition", "speed": "rush",
            "accelerate": "pressurise", "elevate": "pressurise", "optimize": "cause lightning"
        }
        self.simple_vocab_map = {
            "utilize": "use", "leverage": "use", "comprehensive": "full",
            "implement": "set up", "subsequent": "next", "consequently": "so",
            "furthermore": "also", "moreover": "and", "necessitate": "need",
            "facilitate": "help", "optimum": "best", "initial": "first", "commence": "start", "terminate": "end", "endeavor": "try",
            "implementation": "setup", "additional": "more", "sufficient": "enough",
            "demonstrate": "show", "illustrate": "show", "utilization": "use"
        }

    def _int_to_roman(self, n: int) -> str:
        """Simple Roman numeral converter for list headers."""
        val = [10, 9, 5, 4, 1]
        syb = ["X", "IX", "V", "IV", "I"]
        roman_num = ''
        i = 0
        while  n > 0:
            for _ in range(n // val[i]):
                roman_num += syb[i]
                n -= val[i]
            i += 1
        return roman_num
        
    def polish(self, text: str) -> str:
        """
        Final cleanup and Deterministic Transformation to break AI signatures.
        Preserves list structures (bullet points, numbered lists).
        """
        logger.debug("Executing Deterministic Transformation (Polishing)...")
        
        lines = text.split('\n')
        processed_lines = []
        
        # Regex to detect list items (bullet points or numbered lists)
        list_pattern = r'^(\s*([-*•]|\d+\.|\w\.)\s+)(.*)$'
        
        for line in lines:
            match = re.match(list_pattern, line)
            if match:
                marker = match.group(1) # e.g. "1. "
                content = match.group(3)
                
                # REVERTED: Keep digits for list markers as per "perfect" output
                # Humanize the content of the list item - Allow lowercase start for list content
                humanized_content = self._process_text_chunk(content, allow_lowercase_start=True)
                processed_lines.append(f"{marker}{humanized_content}")
            elif line.strip():
                # Regular paragraph
                processed_lines.append(self._process_text_chunk(line, allow_lowercase_start=False))
            else:
                # Empty line
                processed_lines.append(line)
                
        return "\n".join(processed_lines)

    def _process_text_chunk(self, text: str, allow_lowercase_start: bool = False) -> str:
        """Internal pipeline for humanizing a chunk of text."""
        # 0. Convert small numbers (digits or words) to Roman Numerals (Bypass Marker)
        num_map = {
            "one": "I", "two": "II", "three": "III", "four": "IV", "five": "V",
            "six": "VI", "seven": "VII", "eight": "VIII", "nine": "IX", "ten": "X"
        }
        
        def replace_num(match):
            val = match.group(0).lower()
            if val.isdigit():
                num = int(val)
                return self._int_to_roman(num)
            return num_map.get(val, match.group(0))
        
        # Replace digits 1-10
        text = re.sub(r'(?<!\d\.\s)\b(10|[1-9])\b', replace_num, text)
        # Replace words one-ten
        text = re.sub(rf"\b({'|'.join(num_map.keys())})\b", replace_num, text, flags=re.IGNORECASE)

        # 1. Bypass Vocabulary Swap (High Perplexity)
        text = self._apply_bypass_vocabulary(text)
        
        # ... (rest of the steps stay the same, but I need to include them in the chunk)
        # 2. Vocabulary Simplification
        text = self._simplify_vocabulary(text)

        # 2b. Strip Markdown-style formatting
        text = self._strip_markdown_leakage(text)

        # 3. Inject Human Imperfections (Cautiously)
        text = self._inject_human_imperfections(text)
        
        # 4. Syntactic Variance Check
        text = self._ensure_syntactic_variance(text)

        # 5. Fix Punctuation Pitfalls (Final Cleanup)
        text = self._fix_punctuation_pitfalls(text)
        
        # 6. Apply Bypass Spacing Quirks
        text = self._apply_bypass_spacing(text)

        # 7. Strip common AI meta-commentary
        text = self._strip_ai_noise(text)

        # 8. Strip leading leakage
        text = re.sub(r"^(###\s*REWRITE:|REWRITE:|IZED RESPONSE\]|\[.*?\])\s*", "", text, flags=re.IGNORECASE).strip()
        
        # 9. Final cleanup
        text = text.strip()
        if (text.startswith('"') and text.endswith('"')) or (text.startswith("'") and text.endswith("'")):
            text = text[1:-1].strip()

        # 10. Punctuation/Capitalization fix
        text = re.sub(r'([\.!?]\s+)([a-z])', lambda m: m.group(1) + m.group(2).upper(), text)
        if text and text[0].islower() and not text.startswith('wordPress') and not allow_lowercase_start:
            text = text[0].upper() + text[1:]
            
        return text

    def _simplify_vocabulary(self, text: str) -> str:
        """Replaces complex academic words with simpler human counterparts."""
        for complex_word, simple_word in self.simple_vocab_map.items():
            pattern = rf"\b{complex_word}\b"
            text = re.sub(pattern, simple_word, text, flags=re.IGNORECASE)
        return text

    def _inject_human_imperfections(self, text: str) -> str:
        """Adds sentence fragments at logical pauses (conjunctions)."""
        paragraphs = text.split('\n')
        processed_paras = []
        
        conjunctions = ["And", "But", "Because", "So", "Plus"]
        # Words that are safe splitting points
        safe_split_words = ["and", "but", "because", "so", "which", "though", "although", "while"]
        
        for para in paragraphs:
            if not para.strip():
                processed_paras.append(para)
                continue
                
            sentences = nltk.sent_tokenize(para)
            new_sentences = []
            
            for i, sent in enumerate(sentences):
                # 1. Start with conjunction (20% chance, not for the first sentence)
                # Ensure the sentence actually has content to lowercase
                if i > 0 and len(sent.split()) > 1 and random.random() < 0.20:
                    conj = random.choice(conjunctions)
                    sent = f"{conj} {sent[0].lower()}{sent[1:]}"
                
                # 2. Create intentional fragment at a LOGICAL pause
                words = sent.split()
                if len(words) > 12 and random.random() < 0.15:
                    # Find a safe split word in the middle third of the sentence
                    start_idx = len(words) // 3
                    end_idx = 2 * (len(words) // 3)
                    
                    split_point = -1
                    for idx in range(start_idx, end_idx):
                        if words[idx].lower() in safe_split_words:
                            split_point = idx
                            break
                    
                    if split_point != -1:
                        fragment = " ".join(words[:split_point]) + "."
                        remainder = " ".join(words[split_point:])
                        new_sentences.append(fragment)
                        new_sentences.append(remainder[0].upper() + remainder[1:])
                        continue
                
                new_sentences.append(sent.strip())
            
            processed_paras.append(" ".join(new_sentences).strip())
            
        return "\n".join(processed_paras)

    def _strip_markdown_leakage(self, text: str) -> str:
        """Strips all asterisks used for emphasis/AI formatting."""
        # Remove bold/italic markers while keeping the text inside
        text = re.sub(r'\*+', '', text)
        return text

    def _ensure_syntactic_variance(self, text: str) -> str:
        """Forces high contrast between micro-sentences and longer combos (Burstiness)."""
        paragraphs = text.split('\n')
        final_paras = []
        
        for para in paragraphs:
            sentences = nltk.sent_tokenize(para)
            if len(sentences) < 2:
                final_paras.append(para)
                continue
            
            temp_sentences = []
            skip_next = False
            for i in range(len(sentences)):
                if skip_next:
                    skip_next = False
                    continue
                    
                sent = sentences[i]
                words = sent.split()
                
                # 1. Break long sentences at logical points (30% chance)
                if len(words) > 20 and random.random() < 0.3:
                    # Look for a logical split point (comma or conjunction)
                    logical_points = [idx for idx, w in enumerate(words) 
                                     if 8 < idx < len(words) - 8 and (',' in w or w.lower() in ["and", "but", "because"])]
                    
                    if logical_points:
                        split_idx = random.choice(logical_points) + 1
                        part1 = " ".join(words[:split_idx])
                        if not part1.endswith('.'): part1 += "."
                        remainder = " ".join(words[split_idx:])
                        temp_sentences.append(part1)
                        temp_sentences.append(remainder[0].upper() + remainder[1:])
                    else:
                        temp_sentences.append(sent)
                # 2. Fuse short sentences (15% chance)
                elif i < len(sentences) - 1 and len(words) < 10 and random.random() < 0.15:
                    next_sent = sentences[i+1]
                    # Clean trailing punctuation from first part
                    base_sent = re.sub(r'[.!?]+$', '', sent)
                    temp_sentences.append(f"{base_sent}, and {next_sent[0].lower()}{next_sent[1:]}")
                    skip_next = True
                else:
                    temp_sentences.append(sent)
            
            final_paras.append(" ".join(temp_sentences))
        
        return "\n".join(final_paras)

    def _apply_bypass_vocabulary(self, text: str) -> str:
        """Replaces common words with unconventional high-perplexity synonyms (Suffix-aware)."""
        # Sort by length descending to avoid partial matches
        for common, bypass in sorted(self.bypass_vocab_map.items(), key=lambda x: len(x[0]), reverse=True):
            # Check for base word and basic suffixes
            # Handle 'e' stripping for ing/ed if the bypass word ends in 'e'
            bypass_root = bypass[:-1] if bypass.endswith('e') else bypass
            
            patterns = [
                (rf"\b{common}\b", bypass),
                (rf"\b{common}s\b", 
                 bypass + "es" if any(bypass.endswith(s) for s in ['s', 'x', 'z', 'ch', 'sh']) else bypass + "s"),
                (rf"\b{common}ing\b", bypass_root + "ing"),
                (rf"\b{common}ed\b", bypass_root + "ed"),
            ]
            
            # Special case for "WordPress" vs "wordPress"
            if common.lower() == "wordpress":
               text = re.sub(rf"\b{common}\b", bypass, text, flags=re.IGNORECASE)
               continue

            for pattern, replacement in patterns:
                text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
        return text

    def _apply_bypass_spacing(self, text: str) -> str:
        """Injects intentional spacing quirks (apostrophes and parentheses)."""
        # 1. Convert all straight apostrophes to curly for bypass
        text = text.replace("'", "’")
        
        # 2. Space around curly apostrophes
        text = re.sub(r"([a-zA-Z])([’])([a-zA-Z])", r"\1 \2 \3", text)
        
        # 3. Spaces inside parentheses
        text = re.sub(r"\(\s*(.*?)\s*\)", r"( \1 )", text)
        
        return text

    def _fix_punctuation_pitfalls(self, text: str) -> str:
        """Fixes common mechanical errors - Modified to preserve bypass quirks."""
        # 1. REMOVED: Remove space before punctuation (Preserved for bypass)
        # text = re.sub(r'\s+([\.!?,;:])', r'\1', text)
        
        # 2. Fix double punctuation (unless ellipsis)
        text = re.sub(r'([!?,;:])\1+', r'\1', text)
        # Handle double periods specifically (common error)
        text = re.sub(r'(?<!\.)\.\.(?!\.)', '.', text)
        
        # 3. Ensure space after punctuation (but not if it's at end of line)
        text = re.sub(r'([\.!?,;:])([a-zA-Z])', r'\1 \2', text)
        
        # 4. Remove excessive spaces
        text = re.sub(r' +', ' ', text)
        
        # 5. Fix common contraction spacing issues
        text = re.sub(r"\b(it|is|do|can|won|should|would|doesn|you|they|we|that|I|let|was) ' (s|t|re|m|ve|ll)\b", r"\1'\2", text, flags=re.IGNORECASE)
        
        return text.strip()

    def _strip_ai_noise(self, text: str) -> str:
        """Aggressive multi-pass noise removal."""
        # Pass 1: Global conversational bridge removal
        conversational_fillers = [
            r"(Plus\s+)?(Okay,\s+)?(here’s|here is) a (rewrite|simplified version|version) of the (provided )?text.*?[.:]",
            r"(Plus\s+)?(Looking at|About) website optimization.*?[.:]?",
            r"(Plus\s+)?aiming for a (genuine|straightforward|casual|easily understandable|helpful) (feel|tone|style)[.:]?",
            r"(Plus\s+)?I’ve (updated|rewritten) the tone.*?[.:]?",
            r"(Plus\s+)?Let’s (rewrite|look at) this.*?[.:]",
            r"(Plus\s+)?Because okay, here’s a rewrite.*?[.:]",
            r"^Okay,\s+", # Single "Okay, " at start of line
        ]
        
        for _ in range(2): # Double pass for nested noise
            for filler in conversational_fillers:
                text = re.sub(filler, "", text, flags=re.IGNORECASE).strip()

        # Pass 2: Start/End of line patterns
        meta_patterns = [
            r"^\*?Note:\*?.*$",
            r"^\(Note:.*\)$",
            r"^Certainly!.*$",
            r"^Here is (the|a) rewritten text.*$",
            r"^I have rewritten the text.*$",
            r"^I can definitely help with that.*$",
            r"^\s*Limit; use natural language\.\)\s*",
            r"^IZED RESPONSE\]\s*",
        ]
        for pattern in meta_patterns:
            text = re.sub(pattern, "", text, flags=re.IGNORECASE | re.MULTILINE).strip()
        
        trailing_noise = [
            r"\*?Note:\*?\s*.*$",
            r"I hope this helps!.*$",
            r"Well done\..*$",
            r"Your response is perfect.*$",
            r"That's fantastic!.*$",
            r"If you require any further.*$",
            r"Glad I delivered.*$",
            r"Feel free to ask.*$"
        ]
        lines = text.split('\n')
        cleaned_lines = []
        for line in lines:
            if not any(re.search(p, line, re.IGNORECASE) for p in trailing_noise):
                cleaned_lines.append(line)
        return "\n".join(cleaned_lines).strip()

    def _expand_contractions(self, text: str) -> str:
        contractions = {
            r"\bit[\'’]s\b": "it is", r"\bisn[\'’]t\b": "is not", r"\bdon[\'’]t\b": "do not",
            r"\bcan[\'’]t\b": "cannot", r"\bwon[\'’]t\b": "will not", r"\bshouldn[\'’]t\b": "should not",
            r"\bwouldn[\'’]t\b": "would not", r"\bdoesn[\'’]t\b": "does not", r"\byou[\'’]re\b": "you are",
            r"\bthey[\'’]re\b": "they are", r"\bwe[\'’]re\b": "we are", r"\bthat[\'’]s\b": "that is",
            r"\bI[\'’]m\b": "I am", r"\blet[\'’]s\b": "let us", r"\bwasn[\'’]t\b": "was not"
        }
        for pattern, replacement in contractions.items():
            matches = re.finditer(pattern, text, flags=re.IGNORECASE)
            for match in sorted(matches, key=lambda x: x.start(), reverse=True):
                original = match.group(0)
                rep = replacement
                # If original was capitalized and it's at the start of a sentence (or index 0)
                # handle it. But with transitions injected, it might not be the start anymore.
                if original[0].isupper():
                    rep = rep[0].upper() + rep[1:]
                text = text[:match.start()] + rep + text[match.end():]
        return text

polisher_service = PolisherService()
