import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
import os
import sys

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app.configs.config import settings

def test_inference():
    model_path = settings.GEMMA_MODEL_PATH
    print(f"Loading model from {model_path} on CPU...")
    
    tokenizer = AutoTokenizer.from_pretrained(model_path)
    model = AutoModelForCausalLM.from_pretrained(
        model_path,
        torch_dtype=torch.float32,
        device_map=None,
        low_cpu_mem_usage=True
    )
    
    input_text = "The cat sat on the mat."
    inputs = tokenizer(input_text, return_tensors="pt")
    
    print("Starting generation...")
    with torch.no_grad():
        outputs = model.generate(**inputs, max_new_tokens=20)
    
    print("Generation complete!")
    print(tokenizer.decode(outputs[0], skip_special_tokens=True))

if __name__ == "__main__":
    test_inference()
