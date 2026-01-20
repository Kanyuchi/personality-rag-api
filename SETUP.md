# Personality RAG API - Detailed Setup Guide

This guide provides step-by-step instructions for setting up the Personality RAG API in production.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Data Preparation](#data-preparation)
- [Building Indices](#building-indices)
- [Running the Server](#running-the-server)
- [Verification](#verification)
- [Common Issues](#common-issues)

## Prerequisites

### Required

- **Python 3.12** (Required - ChromaDB has compatibility issues with Python 3.13+)
- **pip** (Python package manager)
- **2GB+ RAM** (4GB recommended for faster embedding)
- **1GB+ disk space** (for indices and models)

### Optional

- Docker & Docker Compose (for containerized deployment)
- CUDA-capable GPU (for faster embeddings)

### Verify Python Version

```bash
python3.12 --version
# Should output: Python 3.12.x
```

If Python 3.12 is not installed:
- **macOS**: `brew install python@3.12`
- **Ubuntu/Debian**: `sudo apt install python3.12 python3.12-venv`
- **Windows**: Download from [python.org](https://www.python.org/downloads/)

## Installation

### Step 1: Create Virtual Environment

```bash
cd personality_rag_api

# Create virtual environment with Python 3.12
python3.12 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# OR
venv\Scripts\activate  # On Windows
```

### Step 2: Upgrade pip

```bash
pip install --upgrade pip
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

**Expected installation time**: 3-5 minutes

**Key dependencies installed**:
- FastAPI & Uvicorn (API framework)
- ChromaDB (vector database)
- sentence-transformers (embeddings)
- PyTorch (ML framework)
- pypdf (PDF parsing)
- cryptography (encrypted PDF support)

## Data Preparation

### Directory Structure

Your `data/` directory must contain 16 personality folders:

```
data/
├── Architect/           # INTJ
│   ├── Career.pdf
│   ├── Personal Growth.pdf
│   └── Relationships.pdf
├── Advocate/            # INFJ
│   ├── Career.pdf
│   ├── Personal Growth.pdf
│   └── Relationships.pdf
├── Logician/            # INTP
│   └── ... (3 PDFs)
├── Commander/           # ENTJ
│   └── ... (3 PDFs)
├── Debater/             # ENTP
│   └── ... (3 PDFs)
├── Mediator/            # INFP
│   └── ... (3 PDFs)
├── Protagonist/         # ENFJ
│   └── ... (3 PDFs)
├── Campaigner/          # ENFP
│   └── ... (3 PDFs)
├── Logistician/         # ISTJ
│   └── ... (3 PDFs)
├── Defender/            # ISFJ
│   └── ... (3 PDFs)
├── Executive/           # ESTJ
│   └── ... (3 PDFs)
├── Consul/              # ESFJ
│   └── ... (3 PDFs)
├── Virtuoso/            # ISTP
│   └── ... (3 PDFs)
├── Adventurer/          # ISFP
│   └── ... (3 PDFs)
├── Entrepreneur/        # ESTP
│   └── ... (3 PDFs)
└── Entertainer/         # ESFP
    └── ... (3 PDFs)
```

**Total**: 48 PDF files (3 per personality type)

### Verify Data Structure

```bash
# Check folder count (should be 16)
ls data/ | wc -l

# Check total PDFs (should be 48)
find data/ -name "*.pdf" | wc -l
```

## Building Indices

The index building process extracts text from PDFs, creates embeddings, and builds search indices.

### Option 1: Standard Build (Recommended for Most Systems)

```bash
python scripts/build_index.py
```

### Option 2: Custom Indices Path (For USB/External Drives)

If you encounter ChromaDB SQLite "readonly database" errors (common on USB drives), use a local directory:

```bash
python scripts/build_index.py --indices-path ~/personality_rag_indices
```

### Build Process Details

The build process will:
1. **Extract PDFs** (~40-50 seconds for 48 files)
2. **Create hierarchical chunks**:
   - Parent chunks: ~3,783 (larger context units)
   - Child chunks: ~13,403 (smaller search units)
3. **Build BM25 index** (~0.25 seconds)
4. **Generate embeddings** (~7 minutes on CPU, ~2 minutes on GPU)

**Expected total time**: 7-8 minutes on CPU

### Verify Indices Built Successfully

```bash
# Check indices directory
ls indices/
# Should show: chroma_db/  bm25_index.pkl  parent_store.pkl

# Or if using custom path
ls ~/personality_rag_indices/
```

## Running the Server

### Option 1: Standard Configuration

If you used the default `./indices` path:

```bash
uvicorn personality_rag.api:app --host 0.0.0.0 --port 8000
```

### Option 2: Custom Indices Path

If you built indices in a custom location:

```bash
INDICES_PATH=~/personality_rag_indices uvicorn personality_rag.api:app --host 0.0.0.0 --port 8000
```

### Server Startup

The server will:
1. Load configuration
2. Initialize RAG system
3. Load embedding model (15-30 seconds)
4. Start accepting requests

**Expected startup time**: 30-45 seconds

You should see:
```
INFO:     Started server process [xxxxx]
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

## Verification

### 1. Health Check

```bash
curl http://localhost:8000/health | python3 -m json.tool
```

**Expected response**:
```json
{
  "status": "healthy",
  "ready": true,
  "device": "cpu",
  "stats": {
    "child_chunks": 13403,
    "parent_chunks": 3783,
    "bm25_documents": 13403,
    "ready": true
  }
}
```

### 2. Interactive API Docs

Open in browser: http://localhost:8000/docs

You should see Swagger UI with all endpoints documented.

### 3. Test Query

```bash
curl -X POST "http://localhost:8000/context" \
  -H "Content-Type: application/json" \
  -d '{"query": "career advice for introverts", "personality_filter": "Architect", "n_results": 2}' \
  | python3 -m json.tool
```

**Expected**: Returns personality-specific career advice with context.

### 4. List Personalities

```bash
curl http://localhost:8000/personalities | python3 -m json.tool
```

**Expected**: Returns all 16 personality types with MBTI codes.

## Production Deployment

### Using Docker

```bash
# Build and run
docker-compose up --build

# Or run in background
docker-compose up -d
```

### Using Render

1. Push to GitHub
2. Connect repository in Render dashboard
3. Render auto-detects `render.yaml`
4. Add PDF files via persistent disk or volume

### Using Railway

```bash
railway login
railway init
railway up
```

Set environment variables in Railway dashboard.

## Common Issues

### Issue: "cryptography>=3.1 is required for AES algorithm"

**Cause**: PDFs are encrypted
**Solution**: Install cryptography (now included in requirements.txt)
```bash
pip install cryptography>=3.1
```

### Issue: "attempt to write a readonly database"

**Cause**: ChromaDB cannot write to SQLite on certain filesystems (USB drives, network drives)
**Solution**: Build indices in home directory
```bash
python scripts/build_index.py --indices-path ~/personality_rag_indices
INDICES_PATH=~/personality_rag_indices uvicorn personality_rag.api:app --host 0.0.0.0 --port 8000
```

### Issue: Python 3.13+ compatibility errors

**Cause**: ChromaDB requires onnxruntime which doesn't support Python 3.13+
**Solution**: Use Python 3.12
```bash
python3.12 -m venv venv
```

### Issue: "Indices not found"

**Cause**: Indices haven't been built yet
**Solution**: Run the index builder
```bash
python scripts/build_index.py
```

### Issue: Slow first query (15-30 seconds)

**Cause**: Embedding model loads on first request
**Solution**: This is normal. Subsequent queries are fast (~2-3 seconds)

### Issue: Out of memory during indexing

**Cause**: Insufficient RAM
**Solution**: Use CPU mode and close other applications
```bash
export DEVICE=cpu
```

### Issue: /query endpoint validation error

**Cause**: Known scoring validation issue
**Solution**: Use `/context` endpoint instead for LLM integration

## Environment Variables

Create a `.env` file from `.env.example`:

```bash
cp .env.example .env
```

Key variables:
- `DATA_PATH`: Path to personality PDFs (default: `./data`)
- `INDICES_PATH`: Path to indices (default: `./indices`)
- `EMBEDDING_MODEL`: HuggingFace model (default: `BAAI/bge-base-en-v1.5`)
- `DEVICE`: `auto`, `cuda`, or `cpu` (default: `auto`)
- `API_PORT`: Server port (default: `8000`)
- `API_KEY`: Optional authentication key

## Performance Tuning

### CPU Optimization

Set explicit CPU mode:
```bash
export DEVICE=cpu
```

### GPU Acceleration

If you have CUDA GPU:
```bash
# Install PyTorch with CUDA
pip install torch --index-url https://download.pytorch.org/whl/cu118

# Set GPU mode
export DEVICE=cuda
```

**Expected speedup**: 3-4x faster indexing and queries

### Memory Optimization

For systems with limited RAM, reduce batch sizes in `personality_rag/core.py`:
- `batch_size` parameter in embedding functions

## Support

For issues or questions:
1. Check this guide's [Common Issues](#common-issues) section
2. Review the main [README.md](README.md)
3. Check server logs for error details

## Production Checklist

- [ ] Python 3.12 installed and verified
- [ ] Virtual environment created and activated
- [ ] All dependencies installed from requirements.txt
- [ ] All 48 PDFs in correct data/ structure
- [ ] Indices built successfully (13,403 chunks)
- [ ] Server starts without errors
- [ ] Health endpoint returns "healthy"
- [ ] Test query returns results
- [ ] .env file configured (if needed)
- [ ] Firewall allows port 8000 (for remote access)

## Current Production Status

✅ **Status**: Fully operational
✅ **Indexed**: 13,403 chunks from 48 PDFs
✅ **Personalities**: All 16 MBTI types
✅ **Endpoints**: `/health`, `/context`, `/personalities` operational
⚠️ **Note**: Use `/context` endpoint for LLM integration (known `/query` scoring issue)

**Last Updated**: January 17, 2026
