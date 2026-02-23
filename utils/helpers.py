import re

def clean_text(text: str) -> str:
    """
    Standard text cleaning: removes extra whitespaces, normalizes quotes.
    """
    if not text:
        return ""
    
    # Replace various quote types
    text = text.replace('“', '"').replace('”', '"').replace("‘", "'").replace("’", "'")
    
    # Collapse whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text

def truncate_text(text: str, max_chars: int = 500) -> str:
    """
    Truncates text to a maximum length, ensuring it ends at a sentence boundary if possible.
    """
    if len(text) <= max_chars:
        return text
        
    cut_text = text[:max_chars]
    
    # Try to find the last sentence ending
    last_period = max(cut_text.rfind('.'), cut_text.rfind('!'), cut_text.rfind('?'))
    
    if last_period > 0:
        return cut_text[:last_period+1]
    
    return cut_text + "..."
