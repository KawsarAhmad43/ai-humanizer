import torch
import warnings
import asyncio
from openai import OpenAI
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
from app.configs.config import settings
from infrastructure.logging import logger
from models.prompts import HumanizerPrompts

# Suppress warnings
warnings.filterwarnings("ignore")

class LLMClient:
    _instance = None
    _model = None
    _tokenizer = None
    _openai_client = None

    def __init__(self):
        self.model_path = settings.GEMMA_MODEL_PATH
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        if settings.USE_OPENAI and settings.OPENAI_API_KEY:
            self._openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)
            logger.info(f"OpenAI Client initialized with model: {settings.OPENAI_MODEL_NAME}")
        
    def _load_local_if_needed(self):
        if LLMClient._model is not None:
            return

        logger.info(f"Loading local fallback LLM from {self.model_path} on {self.device}...")
        
        try:
            bnb_config = None
            compute_dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
            
            if self.device == "cuda":
                bnb_config = BitsAndBytesConfig(
                    load_in_4bit=True,
                    bnb_4bit_compute_dtype=compute_dtype,
                    bnb_4bit_quant_type="nf4"
                )

            LLMClient._tokenizer = AutoTokenizer.from_pretrained(self.model_path)
            LLMClient._tokenizer.padding_side = 'left'
            
            LLMClient._model = AutoModelForCausalLM.from_pretrained(
                self.model_path,
                quantization_config=bnb_config if self.device == "cuda" else None,
                torch_dtype=compute_dtype if self.device == "cuda" else torch.float32,
                device_map="auto" if self.device == "cuda" else None,
                attn_implementation="eager",
                low_cpu_mem_usage=True
            )
            
            logger.info("Local fallback LLM loaded successfully.")
            
        except Exception as e:
            logger.error(f"Failed to load local LLM: {e}")
            raise e

    def generate_batch(self, input_texts: list[str], context_chunks_list: list[list[str]], tones: list[str]) -> list[str]:
        """
        Generates humanized text for a batch of inputs using OpenAI or local RAG context.
        """
        if settings.USE_OPENAI and self._openai_client:
            return self._generate_openai_batch(input_texts, context_chunks_list, tones)
        else:
            return self._generate_local_batch(input_texts, context_chunks_list, tones)

    def _generate_openai_batch(self, input_texts: list[str], context_chunks_list: list[list[str]], tones: list[str]) -> list[str]:
        responses = []
        for input_text, context_chunks, tone in zip(input_texts, context_chunks_list, tones):
            # Create strategy summary from chunks
            if len(context_chunks) == 1 and context_chunks[0].startswith("Mimic"):
                 strategy_summary = context_chunks[0]
            else:
                 strategy_summary = "Mimic the following style:\n" + "\n- ".join(context_chunks)

            prompt = HumanizerPrompts.REWRITE_PROMPT.format(
                strategy_summary=strategy_summary,
                tone=tone,
                chunk=input_text
            )
            
            try:
                response = self._openai_client.chat.completions.create(
                    model=settings.OPENAI_MODEL_NAME,
                    messages=[
                        {"role": "system", "content": HumanizerPrompts.SYSTEM_PROMPT},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=settings.TEMPERATURE,
                    max_tokens=settings.MAX_NEW_TOKENS,
                    top_p=settings.TOP_P
                )
                responses.append(response.choices[0].message.content.strip())
            except Exception as e:
                logger.error(f"OpenAI API error: {e}. Falling back to local generation.")
                return self._generate_local_batch(input_texts, context_chunks_list, tones)
        
        return responses

    def _generate_local_batch(self, input_texts: list[str], context_chunks_list: list[list[str]], tones: list[str]) -> list[str]:
        self._load_local_if_needed()
        if not input_texts:
            return []

        formatted_prompts = []
        for input_text, context_chunks, tone in zip(input_texts, context_chunks_list, tones):
            if len(context_chunks) == 1 and context_chunks[0].startswith("Mimic"):
                 strategy_summary = context_chunks[0]
            else:
                 strategy_summary = "Mimic the following style:\n" + "\n- ".join(context_chunks)

            prompt = HumanizerPrompts.REWRITE_PROMPT.format(
                strategy_summary=strategy_summary,
                tone=tone,
                chunk=input_text
            )
            
            messages = [
                {"role": "system", "content": HumanizerPrompts.SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ]
            
            formatted_prompt = LLMClient._tokenizer.apply_chat_template(
                messages, 
                add_generation_prompt=True, 
                tokenize=False
            )
            formatted_prompts.append(formatted_prompt)

        inputs = LLMClient._tokenizer(
            formatted_prompts,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=2048
        ).to(LLMClient._model.device)

        with torch.no_grad():
            outputs = LLMClient._model.generate(
                **inputs,
                max_new_tokens=1024,
                do_sample=True,
                temperature=settings.TEMPERATURE, 
                top_p=settings.TOP_P,
                repetition_penalty=1.15,
                pad_token_id=LLMClient._tokenizer.pad_token_id,
                eos_token_id=LLMClient._tokenizer.eos_token_id
            )

        responses = []
        for i, output in enumerate(outputs):
            input_len = inputs.input_ids[i].shape[0]
            generated_ids = output[input_len:]
            response = LLMClient._tokenizer.decode(generated_ids, skip_special_tokens=True)
            responses.append(response.strip())
            
        return responses

    def generate(self, input_text: str, context_chunks: list[str], tone: str = "Natural") -> str:
        results = self.generate_batch([input_text], [context_chunks], [tone])
        return results[0] if results else ""

# Singleton instance (loaded on app startup via lifecycle)
# llm_client = LLMClient()
