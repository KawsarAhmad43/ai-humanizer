import torch
import torch.nn.functional as F
from transformers import AutoModel, AutoProcessor, BitsAndBytesConfig
from peft import PeftModel, PeftConfig
from app.configs.config import settings
from infrastructure.logging import logger
import os

class MemoryEncoder:
    _model = None
    _processor = None

    def __init__(self):
        self.model_path = settings.EMBEDDING_MODEL_PATH
        self.device = "cpu"
        self.default_instruction = 'You are a helpful assistant.'

    def _load_if_needed(self):
        if MemoryEncoder._model is not None:
            return

        logger.info(f"Loading embedding model from {self.model_path} on {self.device}...")
        self.is_adapter = os.path.exists(os.path.join(self.model_path, "adapter_config.json"))
        
        try:
            if self.is_adapter:
                self._load_adapter()
            else:
                self._load_standalone()
                
            MemoryEncoder._model.eval()
            logger.info("Local Embedding Model loaded successfully on CPU.")
            
        except Exception as e:
            logger.error(f"Failed to load local embedding model: {e}")
            raise e

    def _load_adapter(self):
        logger.info("Detected LoRA Adapter. Loading Base Model + Adapter (CPU)...")
        config = PeftConfig.from_pretrained(self.model_path)
        base_model_path = config.base_model_name_or_path
        
        base_model = AutoModel.from_pretrained(
            base_model_path,
            trust_remote_code=True,
            device_map=None,
            torch_dtype=torch.float32,
            attn_implementation="eager"
        )
        
        MemoryEncoder._model = PeftModel.from_pretrained(base_model, self.model_path)
        
        try:
            MemoryEncoder._processor = AutoProcessor.from_pretrained(self.model_path, trust_remote_code=True)
        except:
             MemoryEncoder._processor = AutoProcessor.from_pretrained(base_model_path, trust_remote_code=True)
             
        MemoryEncoder._processor.tokenizer.padding_side = 'right'

    def _load_standalone(self):
        logger.info("Loading Standalone Qwen2-VL Model on CPU...")
        try:
            MemoryEncoder._model = AutoModel.from_pretrained(
                self.model_path,
                trust_remote_code=True,
                device_map=None,
                torch_dtype=torch.float32,
                attn_implementation="eager"
            )
            MemoryEncoder._processor = AutoProcessor.from_pretrained(self.model_path, trust_remote_code=True)
            MemoryEncoder._processor.tokenizer.padding_side = 'right'
        except Exception as e:
            logger.error(f"Error loading Qwen2-VL (Local): {e}")
            raise e

    def embed(self, texts: list[str], task_type: str = "search_document"):
        if not texts:
            return []
            
        self._load_if_needed()
        try:
            return self._embed_qwen(texts)
        except Exception as e:
            logger.error(f"Error during local embedding: {e}")
            raise e

    def _embed_qwen(self, texts: list[str]):
        input_texts = []
        for t in texts:
             msg = f'<|im_start|>system\n{self.default_instruction}<|im_end|>\n<|im_start|>user\n{t}<|im_end|>\n<|im_start|>assistant\n'
             input_texts.append(msg)
             
        inputs = MemoryEncoder._processor(
            text=input_texts,
            images=None,
            padding=True,
            truncation=True,
            max_length=8192,
            return_tensors='pt'
        )
        # On CPU, device is already 'cpu'
        
        with torch.no_grad():
            outputs = MemoryEncoder._model(
                input_ids=inputs['input_ids'],
                attention_mask=inputs['attention_mask']
            )
            
            if isinstance(outputs, torch.Tensor) and outputs.ndim == 2:
                return outputs.cpu().float().numpy().tolist()
            
            if hasattr(outputs, 'last_hidden_state'):
                last_hidden_state = outputs.last_hidden_state
            elif isinstance(outputs, torch.Tensor):
                last_hidden_state = outputs
            else:
                last_hidden_state = outputs[0]
            
            sequence_lengths = inputs['attention_mask'].sum(dim=1) - 1
            batch_size = last_hidden_state.shape[0]
            
            embeddings = last_hidden_state[torch.arange(batch_size, device=MemoryEncoder._model.device), sequence_lengths]
            embeddings = F.normalize(embeddings, p=2, dim=1)
            
        return embeddings.cpu().float().numpy().tolist()
