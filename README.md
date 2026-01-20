# Personality RAG API

Production-grade RAG (Retrieval-Augmented Generation) system for MBTI personality profiles.

## Features

- **Hybrid Search**: BM25 keyword matching + dense vector search
- **Cross-Encoder Re-ranking**: Precise relevance scoring with ms-marco-MiniLM
- **Hierarchical Chunking**: Parent/child architecture for optimal context
- **Query Expansion**: Automatic synonym and MBTI code expansion
- **Rich Filtering**: Filter by personality name, MBTI code, group, or category
- **FastAPI**: Modern async API with automatic OpenAPI docs
- **Docker Ready**: Easy deployment to any cloud platform

## Requirements

- **Python 3.12** (Required - ChromaDB compatibility issues with Python 3.13+)
- 2GB+ RAM recommended
- 1GB+ disk space for indices

## Quick Start

### Option 1: Local Setup (Recommended for Development)

```bash
# 1. Clone and enter directory
cd personality_rag_api

# 2. Create virtual environment with Python 3.12
python3.12 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# 4. Copy your personality PDFs to data/
#    Expected structure:
#    data/
#      Architect/
#        Career.pdf
#        Personal Growth.pdf
#        Relationships.pdf
#      Advocate/
#        ...
#      (all 16 personality types)

# 5. Build the indices (first time only)
# Note: If running on USB/external drive with read-only SQLite issues,
# specify a local directory for indices:
python scripts/build_index.py --indices-path ~/personality_rag_indices

# 6. Start the server
# If you used a custom indices path, set it as an environment variable:
INDICES_PATH=~/personality_rag_indices uvicorn personality_rag.api:app --host 0.0.0.0 --port 8000

# 7. Open http://localhost:8000/docs for interactive API docs
```

### Production Status

✅ **Currently Running**: 13,403 indexed chunks from 48 PDFs across 16 personality types
✅ **Endpoints**: All endpoints operational (`/health`, `/context`, `/personalities`)
⚠️ **Note**: `/query` endpoint has a scoring validation issue; use `/context` for LLM integration

### Option 2: Docker

```bash
# 1. Copy your PDFs to data/ directory

# 2. Build and run
docker-compose up --build

# The API will be available at http://localhost:8000
```

### Option 3: Deploy to Cloud

#### Railway

```bash
# 1. Install Railway CLI
npm install -g @railway/cli

# 2. Login and deploy
railway login
railway init
railway up

# 3. Set environment variables in Railway dashboard
```

#### Render

1. Push to GitHub
2. Connect repo in Render dashboard
3. It will auto-detect `render.yaml`

## API Endpoints

### Query

```bash
POST /query
```

Search the personality knowledge base.

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "How do introverts handle leadership?",
    "n_results": 5,
    "personality_filter": "Architect",
    "category_filter": "career"
  }'
```

### Get Context (for LLMs)

```bash
POST /context
```

Get formatted context ready for LLM prompting.

```bash
curl -X POST http://localhost:8000/context \
  -H "Content-Type: application/json" \
  -d '{
    "query": "career advice",
    "personality_filter": "INTJ",
    "n_results": 3
  }'
```

### Council Query (Multiple Perspectives)

```bash
POST /council
```

Query multiple personality types for diverse perspectives.

```bash
curl -X POST http://localhost:8000/council \
  -H "Content-Type: application/json" \
  -d '{
    "query": "How do you handle stress?",
    "personalities": ["Architect", "Advocate", "Logistician", "Virtuoso"],
    "n_per_type": 2
  }'
```

### Health Check

```bash
GET /health
```

Check system status and statistics.

## Using with Claude or Other AI

### Python Example

```python
import requests

API_URL = "http://localhost:8000"  # or your deployed URL

def get_personality_context(question, personality=None):
    """Get context from the RAG system."""
    response = requests.post(
        f"{API_URL}/context",
        json={
            "query": question,
            "personality_filter": personality,
            "n_results": 5
        }
    )
    return response.json()["context"]

# Use with any LLM
from anthropic import Anthropic

client = Anthropic()
context = get_personality_context("career advice", "INTJ")

response = client.messages.create(
    model="claude-sonnet-4-20250514",
    messages=[{
        "role": "user",
        "content": f"""Using this personality context:

{context}

Answer the question: What career paths suit an INTJ?"""
    }]
)
print(response.content[0].text)
```

### Claude Code MCP Integration

You can create an MCP server to integrate this API with Claude Code:

```python
# mcp_server.py
from mcp import Server
import requests

server = Server("personality-rag")

@server.tool("query_personality")
def query_personality(query: str, personality: str = None):
    """Query personality profiles."""
    response = requests.post(
        "http://localhost:8000/context",
        json={"query": query, "personality_filter": personality}
    )
    return response.json()["context"]
```

## Configuration

All settings can be configured via environment variables. See `.env.example` for the full list.

### Key Settings

| Variable | Default | Description |
|----------|---------|-------------|
| `DATA_PATH` | `./data` | Path to personality PDFs |
| `INDICES_PATH` | `./indices` | Path for generated indices |
| `EMBEDDING_MODEL` | `BAAI/bge-base-en-v1.5` | HuggingFace embedding model |
| `DEVICE` | `auto` | `auto`, `cuda`, or `cpu` |
| `API_KEY` | _(none)_ | Optional API key for auth |
| `API_PORT` | `8000` | Server port |

## Data Structure

Your `data/` directory should contain:

```
data/
├── Architect/
│   ├── Career.pdf
│   ├── Personal Growth.pdf
│   └── Relationships.pdf
├── Advocate/
│   ├── Career.pdf
│   ├── Personal Growth.pdf
│   └── Relationships.pdf
├── ... (all 16 personality types)
```

## Supported Personality Types

| Group | Types |
|-------|-------|
| **Analysts** | Architect (INTJ), Logician (INTP), Commander (ENTJ), Debater (ENTP) |
| **Diplomats** | Advocate (INFJ), Mediator (INFP), Protagonist (ENFJ), Campaigner (ENFP) |
| **Sentinels** | Logistician (ISTJ), Defender (ISFJ), Executive (ESTJ), Consul (ESFJ) |
| **Explorers** | Virtuoso (ISTP), Adventurer (ISFP), Entrepreneur (ESTP), Entertainer (ESFP) |

## Troubleshooting

### "cryptography>=3.1 is required for AES algorithm"

Your PDFs are encrypted. Install cryptography:
```bash
pip install cryptography>=3.1
```

This is now included in `requirements.txt`.

### "attempt to write a readonly database" (ChromaDB error)

This occurs when building indices on USB drives or certain filesystems. Solution:
```bash
# Build indices in your home directory instead
python scripts/build_index.py --indices-path ~/personality_rag_indices

# Then start server with custom path
INDICES_PATH=~/personality_rag_indices uvicorn personality_rag.api:app --host 0.0.0.0 --port 8000
```

### Python 3.13+ compatibility issues

ChromaDB requires `onnxruntime` which doesn't support Python 3.13+ yet. Use Python 3.12:
```bash
python3.12 -m venv venv
```

### "Indices not found"

Run the index builder:
```bash
python scripts/build_index.py
```

### GPU not detected

Install PyTorch with CUDA:
```bash
pip install torch --index-url https://download.pytorch.org/whl/cu118
```

### Out of memory

Use CPU mode:
```bash
export DEVICE=cpu
```

Or reduce batch size in code.

### Slow first query

The embedding model loads on first query (15-30 seconds). Subsequent queries are fast (~2-3 seconds).

## License

MIT
