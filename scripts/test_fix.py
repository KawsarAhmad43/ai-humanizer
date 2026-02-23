import asyncio
import re
from services.polisher.polisher import polisher_service
from utils.readability_optimizer import readability_optimizer

async def test_user_example():
    test_text = """
    A slow website can really hurt your business, it drives away visitors, impacts sales, and affects how highly google ranks you. 
    In 2025, people expect websites to load incredibly quickly, and Google definitely cares about speed these days. 
    If your site takes more than three seconds to load, you’re probably losing potential customers. 
    Okay, let’s rewrite this about website optimization. Here’s a version aiming for a casual, helpful feel: 
    Having too many plugins on your website can really slow things down. 
    And it’s pretty common, actually, lots of folks add plugins hoping to boost functionality, but sometimes it’s best to simplify.
    """
    
    print("--- User's Problematic Text ---")
    
    # Simulate the pipeline from Polisher onwards as Orchestrator logic is simple to duplicate
    # 1. Polish
    polished_text = polisher_service.polish(test_text.strip())
    
    # 2. Readability Optimization
    final_text = readability_optimizer.optimize_readability(polished_text)
    
    # 3. GLOBAL SANITIZATION (as updated in orchestrator)
    dashes = ["—", "–", "−", "--"]
    for dash in dashes:
        final_text = final_text.replace(dash, ", ")
        
    final_text = final_text.replace("*", "")
    final_text = final_text.replace("_", "")
            
    final_text = re.sub(r',\s*,', ',', final_text)
    final_text = re.sub(r'\s+,', ',', final_text)
    final_text = re.sub(r'\s+', ' ', final_text).strip()
    
    print("\n--- Final Output ---")
    print(final_text)
    
    if "*" in final_text:
        print("\nFAILURE: Asterisks still present!")
    else:
        print("\nSUCCESS: No asterisks found.")
        
    if "aiming for a casual" in final_text.lower():
        print("FAILURE: AI meta-talk still present!")
    else:
        print("SUCCESS: AI meta-talk removed.")

if __name__ == "__main__":
    asyncio.run(test_user_example())
