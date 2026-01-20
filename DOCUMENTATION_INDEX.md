# Documentation Index

Complete documentation for the Personality RAG API project.

## Quick Navigation

### 🚀 Getting Started
- [README.md](README.md) - Project overview, features, and quick start
- [SETUP.md](SETUP.md) - Detailed step-by-step installation guide
- [CHANGELOG.md](CHANGELOG.md) - Version history and production status

### ⚙️ Configuration
- [.env.example](.env.example) - Environment variables template
- [requirements.txt](requirements.txt) - Python dependencies

### 🐳 Deployment
- [Dockerfile](Dockerfile) - Container build configuration
- [docker-compose.yml](docker-compose.yml) - Container orchestration
- [render.yaml](render.yaml) - Render platform deployment
- [railway.json](railway.json) - Railway platform deployment

### 📚 Documentation Files

| File | Purpose | Last Updated |
|------|---------|--------------|
| README.md | Main documentation, API reference | 2026-01-17 |
| SETUP.md | Production installation guide | 2026-01-17 |
| CHANGELOG.md | Version history, status updates | 2026-01-17 |
| .env.example | Configuration template | 2026-01-17 |
| requirements.txt | Python dependencies | 2026-01-17 |
| Dockerfile | Container build (Python 3.12) | 2026-01-17 |
| docker-compose.yml | Docker orchestration | 2026-01-17 |
| render.yaml | Render deployment config | 2026-01-17 |
| railway.json | Railway deployment config | 2026-01-17 |
| .gitignore | Git exclusions | 2026-01-17 |

## Documentation Structure

```
personality_rag_api/
├── README.md                    # Main documentation
├── SETUP.md                     # Installation guide
├── CHANGELOG.md                 # Version history
├── DOCUMENTATION_INDEX.md       # This file
├── .env.example                 # Config template
├── requirements.txt             # Dependencies
├── Dockerfile                   # Container build
├── docker-compose.yml           # Container orchestration
├── render.yaml                  # Render config
├── railway.json                 # Railway config
├── .gitignore                   # Git exclusions
│
├── personality_rag/             # Python package
│   ├── __init__.py             # Package init
│   ├── config.py               # Configuration management
│   ├── core.py                 # RAG system core
│   ├── models.py               # Pydantic models
│   └── api.py                  # FastAPI application
│
├── scripts/
│   └── build_index.py          # Index builder script
│
├── data/                        # PDF data (48 files)
│   ├── Architect/
│   ├── Advocate/
│   └── ... (14 more)
│
└── venv312/                     # Virtual environment (Python 3.12)
```

## For Different Use Cases

### 🆕 New Users
1. Start with [README.md](README.md) for overview
2. Follow [SETUP.md](SETUP.md) for installation
3. Check [CHANGELOG.md](CHANGELOG.md) for current status

### 🔧 Developers
1. Review [requirements.txt](requirements.txt) for dependencies
2. Check [Dockerfile](Dockerfile) for build process
3. See `.env.example` for configuration options

### 🚢 DevOps/Deployment
1. Use [Dockerfile](Dockerfile) and [docker-compose.yml](docker-compose.yml) for containers
2. Review [render.yaml](render.yaml) or [railway.json](railway.json) for cloud deployment
3. Check [SETUP.md](SETUP.md) for production checklist

### 🐛 Troubleshooting
1. See [SETUP.md](SETUP.md) "Common Issues" section
2. Check [README.md](README.md) "Troubleshooting" section
3. Review [CHANGELOG.md](CHANGELOG.md) "Known Issues"

## Key Information Quick Reference

### Python Version
**Required**: Python 3.12 (not 3.13+)
- ChromaDB dependency (onnxruntime) doesn't support Python 3.13+

### Critical Dependencies
- fastapi, uvicorn (API framework)
- chromadb (vector database)
- sentence-transformers (embeddings)
- torch (ML framework)
- pypdf (PDF parsing)
- **cryptography** (for encrypted PDFs) ⚠️ Important!

### Known Issues
1. **ChromaDB on USB drives**: Use `--indices-path ~/personality_rag_indices`
2. **Encrypted PDFs**: Requires `cryptography>=3.1` (now in requirements.txt)
3. **Query endpoint**: Use `/context` instead (scoring validation issue)

### Production Status
✅ **OPERATIONAL** as of 2026-01-17
- 13,403 indexed chunks
- 16 personality types
- All core endpoints working

### Server Access
- **Local**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

### File Sizes
- `venv312/`: ~2.0GB (virtual environment)
- `indices/`: ~100MB (local filesystem recommended)
- `data/`: 48 PDFs (~40MB)

## Documentation Maintenance

### When to Update

Update documentation when:
- [ ] Dependencies change (update requirements.txt, README)
- [ ] Configuration options change (update .env.example, README, SETUP)
- [ ] Deployment process changes (update Dockerfile, docker-compose.yml, SETUP)
- [ ] Known issues are fixed (update CHANGELOG, README, SETUP)
- [ ] New features added (update README, CHANGELOG)
- [ ] Python version requirements change (update README, SETUP, Dockerfile)

### Documentation Standards

All documentation files should:
1. Have clear, concise language
2. Include examples where applicable
3. Be updated with accurate dates
4. Reference related docs for cross-navigation
5. Include troubleshooting where relevant

### Verification Checklist

Before considering documentation complete:
- [ ] All files have correct information
- [ ] No conflicting information across files
- [ ] All commands are tested and work
- [ ] Version numbers are consistent
- [ ] Dates are current
- [ ] File paths are correct
- [ ] Links work (for web deployment)

## Recent Updates (2026-01-17)

All documentation files updated to reflect:
- ✅ Python 3.12 requirement (not 3.14)
- ✅ Cryptography dependency for encrypted PDFs
- ✅ ChromaDB USB drive workaround
- ✅ Current production status (13,403 chunks indexed)
- ✅ Known issue with `/query` endpoint
- ✅ Recommended use of `/context` endpoint
- ✅ Actual deployment commands that work
- ✅ Complete troubleshooting guides
- ✅ Removed outdated venv directory
- ✅ Updated .gitignore patterns

## Status: PRODUCTION READY ✅

All documentation is current, accurate, and verified as of **January 17, 2026**.
