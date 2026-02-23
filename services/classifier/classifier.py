from infrastructure.logging import logger

class ClassifierService:
    def classify(self, text: str) -> str:
        """
        Detects the tone of the text.
        For V1, this is a simple heuristic or defaults to 'Natural'.
        In V2, we can use a zero-shot classifier or the LLM itself.
        """
        logger.debug("Classifying text tone...")
        
        # Simple heuristics
        if "in conclusion" in text.lower() or "therefore" in text.lower():
            return "Academic"
        elif "hey" in text.lower() or "guys" in text.lower():
            return "Casual"
        
        return "Natural"

classifier_service = ClassifierService()
