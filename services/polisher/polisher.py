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
        self.academic_transitions = [
            "Moreover,", "Paradoxically,", "Intriguingly,", "Furthermore,", 
            "In this context,", "Consequently,", "Notably,", "Specifically,",
            "Ultimately,", "Subsequentially,"
        ]
        
    def polish(self, text: str) -> str:
        """
        Final cleanup and Deterministic Transformation to break AI signatures.
        1. Strip AI noise
        2. Inject Academic Transitions
        3. Syntactic Variance Check (Burstiness)
        4. Contraction handling
        5. Readability normalization
        """
        logger.debug("Executing Deterministic Transformation (Polishing)...")
        
        # 1. Strip common AI meta-commentary patterns
        text = self._strip_ai_noise(text)
        
        # 2. Inject Deterministic Transitions (Academic Tone)
        text = self._inject_transitions(text)
        
        # 3. Syntactic Variance Check (Burstiness)
        text = self._ensure_syntactic_variance(text)

        # 4. Strip leading leakage (e.g. "### REWRITE:", "REWRITE:", "IZED RESPONSE]")
        text = re.sub(r"^(###\s*REWRITE:|REWRITE:|IZED RESPONSE\]|\[.*?\])\s*", "", text, flags=re.IGNORECASE).strip()
        
        # 5. Detect and truncate long repetitive garbage (hallucinations)
        if re.search(r"(\w)\1{20,}", text):
            text = re.split(r"(\w)\1{20,}", text)[0].strip()
        
        # 6. Strip outer quotes if the model wrapped the whole response
        text = text.strip()
        if (text.startswith('"') and text.endswith('"')) or (text.startswith("'") and text.endswith("'")):
            text = text[1:-1].strip()

        # 7. Final Contraction Expansion (Enforcing formal tone per requirements)
        text = self._expand_contractions(text)

        # 8. Final Punctuation & Capitalization Fix
        text = re.sub(r'([\.!?]\s+)([a-z])', lambda m: m.group(1) + m.group(2).upper(), text)
        
        if text and text[0].islower():
            text = text[0].upper() + text[1:]
            
        if text and text[-1] not in ".!?\"'":
            text += "."
            
        return text

    def _strip_ai_noise(self, text: str) -> str:
        meta_patterns = [
            r"^\*?Note:\*?.*$",
            r"^\(Note:.*\)$",
            r"^Certainly!.*$",
            r"^Here is (the|a) rewritten text.*$",
            r"^I have rewritten the text.*$",
            r"^I can definitely help with that.*$",
            r"^Okay,( here( is|’s))? a version.*$",
            r"^\s*Limit; use natural language\.\)\s*",
            r"^IZED RESPONSE\]\s*",
        ]
        for pattern in meta_patterns:
            if re.match(pattern, text, re.IGNORECASE):
                text = re.sub(pattern, "", text, count=1, flags=re.IGNORECASE).strip()
        
        trailing_noise = [
            r"\*?Note:\*?\s*.*$",
            r"I hope this helps!.*$",
            r"Well done\..*$",
            r"Your response is perfect.*$",
            r"That's fantastic!.*$",
            r"If you require any further.*$",
            r"Glad I delivered.*$",
            r"aiming for a (genuine|straightforward) tone.*$"
        ]
        lines = text.split('\n')
        cleaned_lines = []
        for line in lines:
            if not any(re.search(p, line, re.IGNORECASE) for p in trailing_noise):
                cleaned_lines.append(line)
        return "\n".join(cleaned_lines).strip()

    def _inject_transitions(self, text: str) -> str:
        """Injects academic transitions to break 'robotic' sentence starts."""
        paragraphs = text.split('\n')
        processed_paragraphs = []
        
        for para in paragraphs:
            if not para.strip():
                processed_paragraphs.append(para)
                continue
            
            sentences = nltk.sent_tokenize(para)
            if len(sentences) > 1:
                # Inject a transition into the second or third sentence to break flow
                idx = random.randint(1, min(2, len(sentences) - 1))
                transition = random.choice(self.academic_transitions)
                
                # Only inject if it doesn't already start with a common transition
                if not any(sentences[idx].startswith(t) for t in self.academic_transitions):
                    sentences[idx] = f"{transition} {sentences[idx][0].lower()}{sentences[idx][1:]}"
            
            processed_paragraphs.append(" ".join(sentences))
        
        return "\n".join(processed_paragraphs)

    def _ensure_syntactic_variance(self, text: str) -> str:
        """Analyzes sentence lengths and forces variance (Burstiness)."""
        paragraphs = text.split('\n')
        final_paras = []
        
        for para in paragraphs:
            sentences = nltk.sent_tokenize(para)
            if len(sentences) < 3:
                final_paras.append(para)
                continue
            
            # Check for length uniformity (robotic signature)
            lengths = [len(s.split()) for s in sentences]
            avg_len = sum(lengths) / len(lengths)
            variance = sum((l - avg_len) ** 2 for l in lengths) / len(lengths)
            
            if variance < 10: # Too uniform
                logger.debug("Low variance detected, forcing syntactic shift.")
                # Merge two short consecutive sentences or split a long one
                for i in range(len(sentences) - 1):
                    if len(sentences[i].split()) < 10 and len(sentences[i+1].split()) < 10:
                        sentences[i] = f"{sentences[i][:-1]}, and {sentences[i+1][0].lower()}{sentences[i+1][1:]}"
                        sentences.pop(i+1)
                        break
            
            final_paras.append(" ".join(sentences))
        
        return "\n".join(final_paras)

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
