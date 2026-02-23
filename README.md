# AI Humanizer

### Requirements
Goal/Requirements: We need to build a text humanizer. The output text must be high quality - no more than 30-40% longer than the original (definitely not 2x longer). It must remain fully readable, natural, and suitable for students, with no major grammar issues. The quality must be strong enough that Gemini 3 Pro or ChatGPT 5.2 would confirm the text is well-written and acceptable.

**Speed of generation**: The humanized version of a 1,000-word text must be generated in under 10 seconds.
**Preferred Type**: RAG based system.

### Setup using uv (Recommended for Local Development)

1.  **Install uv** (if not installed):
    ```bash
    curl -LsSf https://astral.sh/uv/install.sh | sh
    ```

2.  **Create Virtual Environment & Install Dependencies**:
    ```bash
    uv venv
    source .venv/bin/activate
    uv pip install -r requirements.txt
    ```

3.  **Run the API**:
    ```bash
    uv run uvicorn app.main:app --reload --port 7000
    ```

4.  **Run Streamlit**:
    ```bash
    uv run streamlit run app/streamlit_app.py
    ```

### Docker Setup (Production/Alternative)

```bash
    Client (Web / API / SDK)
            ↓
    API Gateway
            ↓
    Orchestrator (Document Controller)
            ↓
    ┌─────────────────────────────────────────────┐
    │              Core Processing                │
    │                                             │
    │ 1. Input Normalizer                         │
    │ 2. Content Profiler                         │
    │ 3. Tone & Intent Classifier                 │
    │ 4. RAG Retrieval Engine                     │
    │    (Fetches style/idiom chunks)             │
    │ 5. Context-Aware Rewrite Engine (LLM)       │
    │ 6. Structural Harmonizer                    │
    │ 7. Final Polish Pass                        │
    └─────────────────────────────────────────────┘
            ↓
        Aggregator
            ↓
        Response
```
### flow diagram 
![alt text](image.png)

### Project Architecture

```bash
ai-humanizer/
│
├── pyproject.toml
├── uv.lock
│
├── app/
│   ├── main.py                # FastAPI app, includes routes
│   ├── config.py              # Config paths, model paths, vector DB paths
│   └── lifecycle.py           # Model & Vector DB load at startup
│
├── api/
│   ├── routes.py              # POST /humanize endpoint
│   └── schemas.py             # Pydantic request/response models
│
├── services/
│   ├── orchestrator.py        # Coordinates the whole pipeline
│   ├── normalizer.py          # Cleans, tokenizes, fixes typos, expands contractions
│   ├── profiler.py            # Analyzes AI-generated text for style hints
│   ├── classifier.py          # Detects text type/tone (blog, essay, opinion)
│   ├── retriever.py           # [NEW] Retrieves relevant human text chunks
│   ├── rewriter.py            # RAG-based rewriting via local LLM
│   ├── harmonizer.py          # Smooths transitions between chunks
│   └── polisher.py            # Final grammar/formatting clean-up
│
├── models/
│   ├── llm/
│   │   ├── client.py          # Interface for Gemma 3 4B model
│   │   └── prompts.py         # Prompt templates for RAG rewriting
│   └── vector/
│       └── encoder.py         # Embedding model for retrieval
│
├── infrastructure/
│   ├── vector_store.py        # [NEW] FAISS/ChromaDB interface
│   ├── cache.py               # Optional: cache chunks if needed
│   ├── queue.py               # Optional: async queue for parallel rewriting
│   └── logging.py             # Central logging
│
├── utils/
│   ├── text_metrics.py        # Optional: sentence length, burstiness
│   ├── readability.py         # Optional: readability scoring
│   └── helpers.py             # Any helper functions
│
├── tests/                     # Unit & integration tests
└── docker/                    # Dockerfiles, GPU setup scripts
```

### System Flow

```bash
        Client
        ↓
        API Gateway
        ↓
        Orchestrator
        ↓
        Normalize
        ↓
        Profile & Classify Tone
        ↓
        Retrieve Style Context (RAG)
        ↓
        Context-Aware Rewrite
        ↓
        Harmonize
        ↓
        Polish
        ↓
        Return
```

### Script Responsibilities

```bash
Folder / Script	Responsibility
app/main.py	Initialize FastAPI, register routes
app/config.py	Model paths, chunk size, vector DB paths
app/lifecycle.py	Load Gemma 3 4B and Vector Store at startup
api/routes.py	POST /humanize endpoint
api/schemas.py	Pydantic models for request/response
services/orchestrator.py	Coordinates normalize → retrieve → rewrite → polish
services/normalizer.py	Remove whitespace, fix headings, tokenize paragraphs, fix typos 
services/profiler.py	Optional: compute sentence variance, style hints
services/classifier.py	Detect type/tone of text (blog, opinion, essay)
services/retriever.py	[NEW] Query vector DB for matching human-written text/styles
services/rewriter.py	Rewrites chunks using retrieved context + LLM
services/harmonizer.py	Smooth transitions between chunks
services/polisher.py	Final grammar and formatting clean-up
models/llm/client.py	Load LLM, send prompt with RAG context
models/llm/prompts.py	RAG-based Prompt templates
models/vector/encoder.py	[NEW] Embedding model wrapper
infrastructure/vector_store.py	[NEW] Manage vector DB (FAISS/Chroma)
infrastructure/cache.py	Optional caching of chunks for speed
infrastructure/queue.py	Optional async queue for parallelism
infrastructure/logging.py	
```

## Model Description
 - **Generation Model**: `gemma-3-4b-it` (Local)
 - **Embedding Model**: `nomic-embed-multimodal-7b` (Local)

## RAG Embedding Strategy
To achieve high-quality humanization, we use a **Retrieval-Augmented Generation (RAG)** approach:

1.  **Reference Corpus**: We maintain a vector database of high-quality "Human Reference Text" (e.g., essays, articles, creative writing) that exhibits desirable human traits (varied sentence structure, natural flow, idiomatic richness).
2.  **Embedding**: These reference texts are embedded using `nomic-embed-multimodal-7b` to capture their semantic style and structural properties.
3.  **Retrieval**: When normalizing AI text, we retrieve structurally similar human text chunks to serve as "style guides" for the rewriting model.
4.  **Configurable Dimensions**: The system is configured to support the specific embedding dimension of the Nomic model (defaulting to 768, but adjustable in `configs/config.py`).