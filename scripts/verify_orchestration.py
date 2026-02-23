import asyncio
import re
from services.polisher.polisher import polisher_service
from utils.readability_optimizer import readability_optimizer

async def test_humanization_logic():
    test_text = """
    In today's *comprehensive* analysis, we will utilize various methodologies to leverage the data for **optimum** results. 
    The initial findings suggest that subsequent actions will necessitate a further investigation. 
    Furthermore, we endeavor to commence the implementation of these strategies to facilitate growth. 
    This is a medium-length sentence that we will use to test the burstiness and micro-sentence generation logic in the polisher service.
    """
    
    print("--- Original Text ---")
    print(test_text.strip())
    input_wc = len(re.findall(r'\w+', test_text))
    print(f"Original Word Count: {input_wc}")
    
    # Simulate Harmonized Text (Input to Polisher)
    harmonized_text = test_text.strip()
    
    # 1. Polish
    polished_text = polisher_service.polish(harmonized_text)
    
    # 2. Readability Optimization
    final_text = readability_optimizer.optimize_readability(polished_text)
    
    # 3. GLOBAL SANITIZATION (as done in orchestrator)
    dashes = ["—", "–", "−", "--"]
    for dash in dashes:
        final_text = final_text.replace(dash, ", ")
    final_text = re.sub(r',\s*,', ',', final_text)
    final_text = re.sub(r'\s+,', ',', final_text)
    final_text = re.sub(r'\s+', ' ', final_text).strip()
    
    output_wc = len(re.findall(r'\w+', final_text))
    ratio = output_wc / input_wc
    readability = readability_optimizer.calculate_flesch_kincaid(final_text)
    
    print("\n--- Processed Text ---")
    print(final_text)
    print(f"\nMetrics:")
    print(f"Word Count: {input_wc} -> {output_wc} ({ratio:.2%})")
    print(f"Readability Score: {readability}")
    
    # Check for conjunction starts
    conjunction_starts = re.findall(r'[.!?]\s+(And|But|Because|So|Plus)\s+', final_text)
    print(f"Conjunction Starts Found: {conjunction_starts}")
    
    # Check for fragments/short sentences
    sentences = re.split(r'[.!?]+', final_text)
    short_sentences = [s.strip() for s in sentences if 0 < len(s.strip().split()) <= 6]
    print(f"Short Sentences/Fragments Found: {short_sentences}")
    
    # Check for simplified vocab
    complex_words = ["comprehensive", "utilize", "leverage", "optimum", "initial", "subsequent", "necessitate", "furthermore", "endeavor", "commence", "implementation", "facilitate"]
    found_complex = [w for w in complex_words if w in final_text.lower()]
    print(f"Complex Words Remaining: {found_complex}")

if __name__ == "__main__":
    asyncio.run(test_humanization_logic())
