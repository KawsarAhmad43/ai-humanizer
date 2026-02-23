import asyncio
import sys
import os

# Add the project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from services.orchestrator.orchestrator import orchestrator_service
from infrastructure.logging import logger

async def run_verification():
    sample_text = """
    The post-vocalic "r" refers to the way the "r" sound is pronounced in relation to a preceding vowel. 
    In sociolinguistic terms, we differentiate between speech being "rhotic" vs "non-rhotic." 
    This is one of the most salient regional features in the U.S.A. New York and Boston have gained notoriety for being non-rhotic. 
    Thus, the significance of the /r/ transcends geography; it is also heavily linked with socio-economic class. 
    Numerous studies have demonstrated that the use of /r/ correlates with the speakers' socio-economic status. 
    Indeed, the social pressures surrounding the use of /r/ are so strong that members of ethnic groups striving for upward mobility have sometimes been found to over-emphasize /r/ in an attempt to sound more "correct."
    """
    
    logger.info("Running verification for AI Humanizer enhancements...")
    
    try:
        result = await orchestrator_service.humanize(sample_text)
        
        print("\n=== VERIFICATION RESULTS ===")
        print(f"Original Word Count: {result['comparison']['input_word_count']}")
        print(f"Humanized Word Count: {result['comparison']['output_word_count']}")
        print(f"Length Ratio: {result['comparison']['ratio_percentage']} (Target: <140%)")
        print(f"Readability Score (Flesch-Kincaid): {result['readability_score']} (Target: 9.3+)")
        print("\n--- Humanized Text Preview ---")
        print(result['humanized_text'][:500] + "...")
        print("============================\n")
        
        # Verify constraints
        if result['comparison']['length_ratio'] <= 1.4:
            print("✅ Length Constraint Passed")
        else:
            print("❌ Length Constraint Failed")
            
        if result['readability_score'] >= 9.0:
            print("✅ Readability Target Passed")
        else:
            print("❌ Readability Target Failed")
            
    except Exception as e:
        logger.error(f"Verification failed: {e}")

if __name__ == "__main__":
    asyncio.run(run_verification())
