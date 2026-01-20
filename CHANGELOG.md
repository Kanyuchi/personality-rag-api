# Changelog

All notable changes and production status updates for the Personality RAG API project.

## [1.0.0] - 2026-01-17 - PRODUCTION READY

### Production Status
✅ **Fully Operational** - All core features working and tested

### Deployment Info
- **Environment**: Python 3.12.12
- **Indexed Data**: 13,403 chunks from 48 PDFs across 16 MBTI personality types
- **Server**: FastAPI on http://localhost:8000
- **Indices Location**: ~/personality_rag_indices (local filesystem to avoid USB drive issues)

### Added
- Complete RAG system with hybrid search (BM25 + vector embeddings)
- Cross-encoder re-ranking capability
- Hierarchical chunking (parent/child architecture)
- FastAPI server with async support
- Interactive API documentation (Swagger UI)
- Docker support with multi-stage builds
- Deployment configurations for Render and Railway
- Comprehensive documentation (README, SETUP.md)
- All 16 MBTI personality profiles indexed

### Fixed
- **Python 3.14 Compatibility Issue**: Downgraded to Python 3.12 due to ChromaDB's onnxruntime dependency not supporting Python 3.13+
- **Encrypted PDF Support**: Added `cryptography>=3.1` to requirements.txt for AES-encrypted PDF files
- **ChromaDB SQLite Issue**: Documented workaround for "readonly database" errors on USB/external drives by using local indices path
- **Missing Dependencies**: All dependencies now properly specified in requirements.txt

### Known Issues
- `/query` endpoint has a scoring validation issue (scores can be NaN in some cases)
- **Workaround**: Use `/context` endpoint for LLM integration (fully functional)

### Operational Endpoints
- ✅ `GET /health` - System health check and statistics
- ✅ `POST /context` - Get formatted context for LLM prompting (recommended)
- ✅ `GET /personalities` - List all personality types
- ✅ `POST /council` - Multi-personality queries
- ⚠️ `POST /query` - Search with detailed results (scoring validation issue)

### Dependencies
Core production dependencies:
- fastapi>=0.109.0
- uvicorn[standard]>=0.27.0
- pydantic>=2.0.0
- chromadb>=0.5.0
- sentence-transformers>=3.0.0
- pypdf>=4.0.0
- cryptography>=3.1 (for encrypted PDFs)
- numpy>=1.24.0
- torch>=2.0.0

### Configuration
Environment variables (see .env.example):
- `DATA_PATH`: ./data (48 PDFs organized by personality type)
- `INDICES_PATH`: ~/personality_rag_indices (local filesystem)
- `EMBEDDING_MODEL`: BAAI/bge-base-en-v1.5
- `DEVICE`: cpu (auto-detects GPU if available)
- `API_PORT`: 8000

### Performance
- **Index Build Time**: ~7-8 minutes on CPU for 48 PDFs
- **First Query**: 15-30 seconds (embedding model loading)
- **Subsequent Queries**: 2-3 seconds
- **Indexed Chunks**:
  - Child chunks: 13,403 (search units)
  - Parent chunks: 3,783 (context units)
  - BM25 documents: 13,403

### Data Structure
```
data/
├── Architect (INTJ)/
├── Advocate (INFJ)/
├── Logician (INTP)/
├── Commander (ENTJ)/
├── Debater (ENTP)/
├── Mediator (INFP)/
├── Protagonist (ENFJ)/
├── Campaigner (ENFP)/
├── Logistician (ISTJ)/
├── Defender (ISFJ)/
├── Executive (ESTJ)/
├── Consul (ESFJ)/
├── Virtuoso (ISTP)/
├── Adventurer (ISFP)/
├── Entrepreneur (ESTP)/
└── Entertainer (ESFP)/
    └── Each contains: Career.pdf, Personal Growth.pdf, Relationships.pdf
```

### Testing Completed
- ✅ Health endpoint returns correct statistics
- ✅ Context endpoint returns personality-specific insights
- ✅ Personalities endpoint lists all 16 types with metadata
- ✅ PDF extraction from encrypted files
- ✅ Embedding generation and vector search
- ✅ BM25 keyword search
- ✅ Hybrid search combining both methods
- ✅ Personality filtering
- ✅ Interactive API documentation

### Documentation Files
- `README.md` - Quick start and API reference
- `SETUP.md` - Detailed production setup guide
- `CHANGELOG.md` - This file
- `.env.example` - Configuration template
- `requirements.txt` - Python dependencies
- `Dockerfile` - Container build instructions
- `docker-compose.yml` - Container orchestration
- `render.yaml` - Render deployment config
- `railway.json` - Railway deployment config

### Files Updated in This Release
1. ✅ `requirements.txt` - Added cryptography dependency
2. ✅ `README.md` - Updated with Python 3.12 requirement, USB drive workaround, production status
3. ✅ `.env.example` - Added note about indices path for USB drives
4. ✅ `Dockerfile` - Updated from Python 3.11 to 3.12
5. ✅ `.gitignore` - Added venv* pattern
6. ✅ `SETUP.md` - Created comprehensive setup guide
7. ✅ `CHANGELOG.md` - Created this changelog

### Removed/Cleaned Up
- ❌ Old `venv/` directory (incomplete Python 3.14 environment) - removed
- ✅ Kept `venv312/` as production virtual environment

### Next Steps for Future Development
- [ ] Fix scoring validation issue in `/query` endpoint
- [ ] Add caching layer for frequently accessed queries
- [ ] Implement rate limiting
- [ ] Add API key authentication (infrastructure exists, not enabled)
- [ ] Add query logging and analytics
- [ ] Performance optimization for embedding generation
- [ ] Add more comprehensive test suite
- [ ] GPU acceleration support in Docker

### Deployment Verification Checklist
- [x] Python 3.12 environment active
- [x] All dependencies installed from requirements.txt
- [x] 48 PDFs in correct data structure
- [x] Indices built successfully (13,403 chunks)
- [x] Server starts without errors
- [x] Health endpoint returns "healthy"
- [x] Context endpoint returns valid results
- [x] Personalities endpoint lists all 16 types
- [x] Documentation up to date

### Reproducibility
This release is fully reproducible. Follow `SETUP.md` for step-by-step instructions.

**Key reproduction steps**:
1. Install Python 3.12
2. Create virtual environment: `python3.12 -m venv venv`
3. Install dependencies: `pip install -r requirements.txt`
4. Place 48 PDFs in data/ directory (16 personalities × 3 categories)
5. Build indices: `python scripts/build_index.py --indices-path ~/personality_rag_indices`
6. Start server: `INDICES_PATH=~/personality_rag_indices uvicorn personality_rag.api:app --host 0.0.0.0 --port 8000`

### Contact & Support
- See `SETUP.md` for common issues and solutions
- See `README.md` for API usage examples
- Check server logs for debugging

---

**Build Date**: January 17, 2026
**Build Status**: ✅ Production Ready
**Last Verified**: January 17, 2026 11:43 UTC
