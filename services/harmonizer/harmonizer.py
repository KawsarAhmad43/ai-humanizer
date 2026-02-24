from infrastructure.logging import logger
import re

class HarmonizerService:
    def harmonize(self, text: str) -> str:
        """
        Smooths transitions between chunks and ensures consistent flow.
        For V1, this focuses on ensuring punctuation consistency and spacing.
        """
        logger.debug("Harmonizing text...")
        
        # 1. Fix spacing around punctuation (common issue in chunk joining)
        # Ensure space after period if missing
        text = re.sub(r'(?<=[.!?])(?=[A-Z])', ' ', text)
        
        # 2. Remove double spaces but PRESERVE newlines
        text = re.sub(r'[ \t]+', ' ', text).strip()
        
        # 3. Check for disjointed transitions (simple heuristics)
        # e.g., if a sentence starts with lowercase (artifact of bad splitting)
        # This acts as a safety net for the rewriter.
        
        return text

harmonizer_service = HarmonizerService()
