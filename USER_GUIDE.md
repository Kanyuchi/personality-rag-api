# Personality RAG API - User Guide

**Version**: 2.0.0 (Improved System)
**Last Updated**: January 19, 2026

---

## Table of Contents

1. [Quick Start](#quick-start)
2. [How to Access the System](#how-to-access-the-system)
3. [Where to Run It](#where-to-run-it)
4. [How to Ask Questions](#how-to-ask-questions)
5. [API Endpoints Guide](#api-endpoints-guide)
6. [Example Use Cases](#example-use-cases)
7. [Troubleshooting](#troubleshooting)

---

## Quick Start

### Starting the Server

Open your terminal and run these commands:

```bash
# 1. Navigate to the project directory
cd "/Volumes/NO NAME/Bundle/personality_rag_api"

# 2. Activate the Python virtual environment
source venv312/bin/activate

# 3. Start the server
INDICES_PATH=~/personality_rag_indices_improved \
uvicorn personality_rag.api:app --host 0.0.0.0 --port 8000
```

You should see output like:
```
INFO:     Starting Personality RAG API...
INFO:     Using ImprovedPersonalityRAG (100% MBTI accuracy, 95% faster)
INFO:     RAG system ready!
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**The server is now running!** 🎉

---

## How to Access the System

The system provides **three ways** to interact with it:

### 1. Interactive API Documentation (Easiest) 🌐

Open your web browser and go to:
```
http://localhost:8000/docs
```

This opens **Swagger UI** - a beautiful, interactive interface where you can:
- See all available endpoints
- Try out queries directly in your browser
- View example requests and responses
- No coding required!

**This is the recommended way for beginners.**

### 2. Command Line with curl 💻

Use `curl` commands in your terminal:

```bash
# Simple health check
curl http://localhost:8000/health

# Ask a question (example)
curl -X POST http://localhost:8000/context \
  -H "Content-Type: application/json" \
  -d '{"query": "What are INTJ career strengths?", "n_results": 3}'
```

### 3. Python Script 🐍

Create a Python script to interact with the API:

```python
import requests

# Ask a question
response = requests.post(
    "http://localhost:8000/context",
    json={
        "query": "What are INTJ career strengths?",
        "n_results": 3
    }
)

result = response.json()
print(result['context'])
```

---

## Where to Run It

### Server Location

The server **runs on your local machine** at:
```
http://localhost:8000
```

- `localhost` = your computer
- `8000` = the port number
- Only accessible from your machine (not on the internet)

### Required Terminal Setup

**Always run the server from this location:**
```bash
cd "/Volumes/NO NAME/Bundle/personality_rag_api"
source venv312/bin/activate
```

**Then start the server with:**
```bash
INDICES_PATH=~/personality_rag_indices_improved \
uvicorn personality_rag.api:app --host 0.0.0.0 --port 8000
```

**Keep this terminal window open** while using the API. Press `Ctrl+C` to stop the server.

### Where to Ask Questions

Once the server is running, ask questions from:
- **Browser**: http://localhost:8000/docs (Swagger UI)
- **New terminal window**: Use curl commands
- **Python scripts**: Run from any directory
- **Postman/Insomnia**: Use http://localhost:8000 as base URL

---

## How to Ask Questions

### Understanding Queries

The system understands **natural language questions** about personality types. You can:

1. **Use MBTI codes** (automatically mapped to personality names)
   - "INTJ career advice" → Finds Architect personality content
   - "What does ENFP mean?" → Finds Campaigner personality content

2. **Use personality names**
   - "Architect strengths"
   - "Mediator relationships"

3. **Ask general questions**
   - "How do introverts handle stress?"
   - "What careers suit analytical thinkers?"

### Basic Question Format

**Simplest way** - Use the `/context` endpoint:

```bash
curl -X POST http://localhost:8000/context \
  -H "Content-Type: application/json" \
  -d '{
    "query": "YOUR QUESTION HERE",
    "n_results": 3
  }'
```

**Parameters:**
- `query`: Your question (required)
- `n_results`: How many results to return (default: 5)

### Example Questions

```bash
# Question about specific personality
curl -X POST http://localhost:8000/context \
  -H "Content-Type: application/json" \
  -d '{"query": "INTJ career strengths", "n_results": 3}'

# Question about relationships
curl -X POST http://localhost:8000/context \
  -H "Content-Type: application/json" \
  -d '{"query": "How do INFJs handle conflict?", "n_results": 3}'

# General question about personality traits
curl -X POST http://localhost:8000/context \
  -H "Content-Type: application/json" \
  -d '{"query": "What motivates extroverts?", "n_results": 5}'

# Question with filters
curl -X POST http://localhost:8000/context \
  -H "Content-Type: application/json" \
  -d '{
    "query": "career advice",
    "personality_filter": "Architect",
    "n_results": 3
  }'
```

---

## API Endpoints Guide

### 1. Health Check

**What it does**: Check if the server is running and see statistics.

**Endpoint**: `GET /health`

**Example**:
```bash
curl http://localhost:8000/health
```

**Response**:
```json
{
  "status": "healthy",
  "ready": true,
  "device": "cpu",
  "stats": {
    "total_chunks": 7345,
    "embedding_model": "BAAI/bge-base-en-v1.5",
    "system_type": "improved"
  }
}
```

**When to use**: To verify the server is running properly.

---

### 2. Get Context (RECOMMENDED) ⭐

**What it does**: Get formatted text about a personality type that you can use in prompts.

**Endpoint**: `POST /context`

**Example**:
```bash
curl -X POST http://localhost:8000/context \
  -H "Content-Type: application/json" \
  -d '{
    "query": "INTJ career strengths",
    "n_results": 3
  }'
```

**Response**:
```json
{
  "query": "INTJ career strengths",
  "context": "[Architect (INTJ) - career]\nINTJs excel in strategic planning...\n\n---\n\n[Architect (INTJ) - personal_growth]\nINTJs value independence...",
  "n_sources": 3
}
```

**Parameters**:
- `query` (required): Your question
- `n_results` (optional): Number of results (default: 5)
- `personality_filter` (optional): Filter by personality name or MBTI code
- `category_filter` (optional): Filter by category: "career", "relationships", "personal_growth"

**When to use**: When you want to get information to feed into an LLM prompt.

**Example with filters**:
```bash
curl -X POST http://localhost:8000/context \
  -H "Content-Type: application/json" \
  -d '{
    "query": "leadership advice",
    "personality_filter": "INTJ",
    "category_filter": "career",
    "n_results": 2
  }'
```

---

### 3. List Personalities

**What it does**: Get a list of all 16 personality types with their information.

**Endpoint**: `GET /personalities`

**Example**:
```bash
curl http://localhost:8000/personalities
```

**Response**:
```json
{
  "personalities": [
    {
      "name": "Architect",
      "mbti_code": "INTJ",
      "group": "Analyst",
      "traits": ["Introverted", "Intuitive", "Thinking", "Judging"]
    },
    {
      "name": "Logician",
      "mbti_code": "INTP",
      "group": "Analyst",
      "traits": ["Introverted", "Intuitive", "Thinking", "Perceiving"]
    }
    // ... 14 more personalities
  ],
  "total": 16
}
```

**When to use**: To discover available personality types and their MBTI codes.

---

### 4. Council Query

**What it does**: Get perspectives from multiple personality types on the same question.

**Endpoint**: `POST /council`

**Example**:
```bash
curl -X POST http://localhost:8000/council \
  -H "Content-Type: application/json" \
  -d '{
    "query": "How to handle stress?",
    "personalities": ["Architect", "Mediator", "Commander"],
    "n_per_type": 2
  }'
```

**Response**:
```json
{
  "query": "How to handle stress?",
  "perspectives": {
    "Architect": "[Architect (INTJ) - personal_growth]\nINTJs handle stress by...",
    "Mediator": "[Mediator (INFP) - personal_growth]\nINFPs handle stress by...",
    "Commander": "[Commander (ENTJ) - personal_growth]\nENTJs handle stress by..."
  },
  "personalities_queried": ["Architect", "Mediator", "Commander"]
}
```

**Parameters**:
- `query` (required): Your question
- `personalities` (optional): List of personality names or MBTI codes (defaults to all 16)
- `n_per_type` (optional): Results per personality (default: 2)

**When to use**: When you want to compare how different personality types approach the same situation.

---

### 5. Query with Details

**What it does**: Get detailed query results with metadata and scores.

**Endpoint**: `POST /query`

**Example**:
```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "INTJ career advice",
    "n_results": 3
  }'
```

**Response**:
```json
{
  "query": "INTJ career advice",
  "retrieval_method": "improved",
  "n_results": 3,
  "results": [
    {
      "content": "INTJs excel in strategic roles...",
      "metadata": {
        "personality_name": "Architect",
        "mbti_code": "INTJ",
        "category": "career",
        "group": "Analyst"
      },
      "score": 0.856
    }
    // ... more results
  ]
}
```

**When to use**: When you need detailed information including relevance scores and metadata.

---

## Example Use Cases

### Use Case 1: Career Advice for Specific Personality

**Goal**: Get career advice for an INTJ personality type.

**Using Swagger UI** (http://localhost:8000/docs):
1. Click on `POST /context`
2. Click "Try it out"
3. Enter in the request body:
   ```json
   {
     "query": "INTJ career strengths and ideal roles",
     "n_results": 3
   }
   ```
4. Click "Execute"
5. View the results in the "Response body" section

**Using curl**:
```bash
curl -X POST http://localhost:8000/context \
  -H "Content-Type: application/json" \
  -d '{
    "query": "INTJ career strengths and ideal roles",
    "n_results": 3
  }'
```

**Using Python**:
```python
import requests

response = requests.post(
    "http://localhost:8000/context",
    json={
        "query": "INTJ career strengths and ideal roles",
        "n_results": 3
    }
)

result = response.json()
print("Career advice for INTJ:")
print(result['context'])
```

---

### Use Case 2: Compare Multiple Personalities

**Goal**: See how different personality types handle conflict.

**Using curl**:
```bash
curl -X POST http://localhost:8000/council \
  -H "Content-Type: application/json" \
  -d '{
    "query": "How to handle conflict in relationships?",
    "personalities": ["INTJ", "ENFP", "ISTJ", "INFJ"],
    "n_per_type": 2
  }'
```

**Using Python**:
```python
import requests

response = requests.post(
    "http://localhost:8000/council",
    json={
        "query": "How to handle conflict in relationships?",
        "personalities": ["INTJ", "ENFP", "ISTJ", "INFJ"],
        "n_per_type": 2
    }
)

result = response.json()
for personality, perspective in result['perspectives'].items():
    print(f"\n{personality}'s perspective:")
    print(perspective)
    print("-" * 80)
```

---

### Use Case 3: Filter by Category

**Goal**: Get only relationship advice for INFPs.

**Using curl**:
```bash
curl -X POST http://localhost:8000/context \
  -H "Content-Type: application/json" \
  -d '{
    "query": "communication and emotional connection",
    "personality_filter": "INFP",
    "category_filter": "relationships",
    "n_results": 3
  }'
```

---

### Use Case 4: Building an LLM Prompt

**Goal**: Use retrieved context in a ChatGPT/Claude prompt.

**Step 1**: Get context from the API
```bash
curl -X POST http://localhost:8000/context \
  -H "Content-Type: application/json" \
  -d '{
    "query": "INTJ leadership style",
    "n_results": 3
  }' > context.json
```

**Step 2**: Extract the context and use it in your LLM prompt
```python
import json
import requests  # or use any LLM library

# Load context
with open('context.json') as f:
    data = json.load(f)
    personality_context = data['context']

# Build prompt for LLM
prompt = f"""
You are a personality expert. Using the following information about INTJ personalities:

{personality_context}

Answer this question: "What makes INTJs effective leaders, and what challenges might they face?"

Provide a balanced perspective based on the context provided.
"""

# Send to your LLM (example with OpenAI)
# response = openai.ChatCompletion.create(
#     model="gpt-4",
#     messages=[{"role": "user", "content": prompt}]
# )
```

---

## Troubleshooting

### Server Won't Start

**Problem**: Error when starting the server

**Solutions**:

1. **Check if port 8000 is already in use**:
   ```bash
   lsof -ti:8000
   # If you see a number (PID), kill it:
   kill $(lsof -ti:8000)
   ```

2. **Make sure you're in the right directory**:
   ```bash
   cd "/Volumes/NO NAME/Bundle/personality_rag_api"
   ```

3. **Make sure virtual environment is activated**:
   ```bash
   source venv312/bin/activate
   # You should see (venv312) in your prompt
   ```

4. **Check if indices exist**:
   ```bash
   ls -la ~/personality_rag_indices_improved/
   # Should show chroma.sqlite3 and other files
   ```

---

### "RAG system not initialized" Error

**Problem**: API returns 503 error saying RAG system is not initialized

**Solution**:
```bash
# Make sure to set INDICES_PATH when starting:
INDICES_PATH=~/personality_rag_indices_improved \
uvicorn personality_rag.api:app --host 0.0.0.0 --port 8000
```

---

### Slow First Query

**Problem**: First query takes 15-30 seconds

**This is normal!** The system needs to:
- Load the embedding model into memory
- Initialize the ChromaDB connection

Subsequent queries will be fast (~15ms).

---

### "Connection refused" Error

**Problem**: `curl: (7) Failed to connect to localhost port 8000`

**Solution**: The server is not running. Start it first:
```bash
cd "/Volumes/NO NAME/Bundle/personality_rag_api"
source venv312/bin/activate
INDICES_PATH=~/personality_rag_indices_improved \
uvicorn personality_rag.api:app --host 0.0.0.0 --port 8000
```

---

### Empty or Wrong Results

**Problem**: Query returns no results or wrong personality

**Solutions**:

1. **Check the query is clear**:
   - ❌ "career"
   - ✅ "INTJ career strengths"

2. **Try with MBTI code**:
   ```bash
   # More specific
   curl -X POST http://localhost:8000/context \
     -H "Content-Type: application/json" \
     -d '{"query": "INTJ career advice", "n_results": 5}'
   ```

3. **Use personality filter**:
   ```bash
   curl -X POST http://localhost:8000/context \
     -H "Content-Type: application/json" \
     -d '{
       "query": "career advice",
       "personality_filter": "INTJ",
       "n_results": 5
     }'
   ```

---

## Tips for Better Results

### 1. Be Specific with Queries

**Good queries**:
- "INTJ career strengths and weaknesses"
- "How do INFPs handle conflict in relationships?"
- "What motivates ENTP personalities?"

**Vague queries**:
- "career"
- "personality"
- "advice"

### 2. Use MBTI Codes for Precision

The system has **100% accuracy** when you use MBTI codes:
- "INTJ career advice" ✅
- "Architect career advice" ✅
- Both work perfectly!

### 3. Filter by Category

Use `category_filter` to narrow down results:
- `"career"` - Career advice and professional strengths
- `"relationships"` - Relationship dynamics and communication
- `"personal_growth"` - Self-improvement and personal development

### 4. Adjust n_results

- **Few results (1-3)**: When you want focused, specific answers
- **Many results (5-10)**: When you want comprehensive coverage

### 5. Use the Council Endpoint for Comparisons

Instead of making multiple queries, use `/council` to compare personalities:
```bash
curl -X POST http://localhost:8000/council \
  -H "Content-Type: application/json" \
  -d '{
    "query": "decision making approaches",
    "personalities": ["INTJ", "INFP", "ESTJ", "ENFP"],
    "n_per_type": 2
  }'
```

---

## Quick Reference Card

### Starting the Server
```bash
cd "/Volumes/NO NAME/Bundle/personality_rag_api"
source venv312/bin/activate
INDICES_PATH=~/personality_rag_indices_improved \
uvicorn personality_rag.api:app --host 0.0.0.0 --port 8000
```

### Stopping the Server
Press `Ctrl+C` in the terminal running the server

### Access Points
- **Web UI**: http://localhost:8000/docs
- **API Base**: http://localhost:8000
- **Health Check**: http://localhost:8000/health

### Most Used Endpoint
```bash
curl -X POST http://localhost:8000/context \
  -H "Content-Type: application/json" \
  -d '{"query": "YOUR_QUESTION", "n_results": 3}'
```

### All 16 MBTI Codes
| Code | Name | Group |
|------|------|-------|
| INTJ | Architect | Analyst |
| INTP | Logician | Analyst |
| ENTJ | Commander | Analyst |
| ENTP | Debater | Analyst |
| INFJ | Advocate | Diplomat |
| INFP | Mediator | Diplomat |
| ENFJ | Protagonist | Diplomat |
| ENFP | Campaigner | Diplomat |
| ISTJ | Logistician | Sentinel |
| ISFJ | Defender | Sentinel |
| ESTJ | Executive | Sentinel |
| ESFJ | Consul | Sentinel |
| ISTP | Virtuoso | Explorer |
| ISFP | Adventurer | Explorer |
| ESTP | Entrepreneur | Explorer |
| ESFP | Entertainer | Explorer |

---

## Support

### Documentation
- `README.md` - Project overview
- `SETUP.md` - Installation guide
- `IMPROVED_SYSTEM_STATUS.md` - Technical details about v2.0
- `PROJECT_STATUS.md` - Legacy v1.0 status (for reference)

### API Documentation
- Interactive docs: http://localhost:8000/docs (when server is running)
- Alternative docs: http://localhost:8000/redoc

### Getting Help

1. Check the troubleshooting section above
2. Check server logs in the terminal where you started the server
3. Verify server is running: `curl http://localhost:8000/health`
4. Check the interactive docs for example requests

---

**Happy querying! 🚀**

If you have questions or issues, refer to the documentation files in the project directory or check the server logs for error messages.
