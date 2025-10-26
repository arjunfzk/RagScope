# RAGScope Quick Start Guide

Get RAGScope running in under 5 minutes! 🚀

## Prerequisites

- **Python 3.11.x** (check with `python3.11 --version`)
- **OpenAI API Key** ([Get one here](https://platform.openai.com/api-keys))
- **Terminal/Command Line** access

## Installation (5 Steps)

### 1. Navigate to Project Directory

```bash
cd /Users/arjungullbadhar/RagScope
```

### 2. Create Virtual Environment

```bash
python3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

You should see `(venv)` in your terminal prompt.

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs LangChain, OpenAI, ChromaDB, FastAPI, and other dependencies (~2 minutes).

### 4. Configure API Key

Create a `.env` file:

```bash
cp .env.example .env
```

Then edit `.env` and add your OpenAI API key:

```bash
# Open in your favorite editor
nano .env  # or: vim .env, code .env, etc.

# Add this line (replace with your actual key):
OPENAI_API_KEY=sk-proj-your-actual-key-here
```

Save and close the file.

### 5. Start the Server

```bash
python api.py
```

**First Run**: You'll see:
```
[14:23:45.123] Starting RAGScope API - Initializing pipeline...
[14:23:45.234] Loading PDF - data/raw/NVIDIA-2025-Annual-Report.pdf
[14:23:50.123] PDF loaded - 150 pages extracted
[14:23:53.456] Chunking complete - 203 chunks created
[14:23:54.123] Generating embeddings - This may take 30-60 seconds...
[14:24:39.789] Embeddings complete - Took 45623ms
[14:24:40.234] Startup complete - Status: ingested, Chunks: 203, Time: 55000ms
```

**Subsequent Runs**: Much faster!
```
[14:25:10.123] Loading cached embeddings - Collection: nvidia_annual_report_iter1
[14:25:11.456] Startup complete - Status: loaded_from_cache, Chunks: 203, Time: 1333ms
```

## Using RAGScope

### 1. Open Your Browser

Navigate to: **http://localhost:8000**

You should see the RAGScope interface with a green "Ready" indicator.

### 2. Try a Sample Question

Click any sample question button, or type your own:

**Good starter questions**:
- "What was Nvidia's total revenue in fiscal year 2025?"
- "What are Nvidia's main business segments?"
- "How much did Nvidia invest in R&D?"

### 3. Watch the Glass Box in Action

As your query processes, you'll see:

1. **Pipeline Tracker** animates through stages:
   - 🔤 Embedding Query → 🔍 Retrieving Chunks → ✨ Generating Answer

2. **Answer Section** displays the response with:
   - Full answer text
   - Latency, source count, and cost chips

3. **Sources Section** shows retrieved chunks:
   - Similarity scores (e.g., 87.3%)
   - Page numbers
   - Chunk content preview

4. **Metrics Dashboard** reveals performance:
   - Total latency (~2-3 seconds)
   - Token usage (~3,000 tokens)
   - API cost (~$0.004)
   - Latency breakdown by stage

5. **Chunk Inspector** (right drawer):
   - Detailed view of all retrieved chunks
   - Full content + metadata

## Troubleshooting

### "OPENAI_API_KEY not found"

**Problem**: `.env` file missing or incorrect.

**Solution**:
```bash
# Verify .env exists
ls -la .env

# Check contents
cat .env

# Should show: OPENAI_API_KEY=sk-proj-...
```

### "Module not found: langchain"

**Problem**: Virtual environment not activated or dependencies not installed.

**Solution**:
```bash
# Activate venv
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### "PDF not found"

**Problem**: Nvidia PDF missing from `data/raw/`.

**Solution**:
```bash
# Check if file exists
ls -lh data/raw/NVIDIA-2025-Annual-Report.pdf

# If missing, ensure it's in the correct location
# The file should already be there!
```

### Port 8000 Already in Use

**Problem**: Another process is using port 8000.

**Solution**:
```bash
# Find and kill the process
lsof -ti:8000 | xargs kill -9

# Or use a different port
uvicorn api:app --port 8001
```

### Slow First Run

**This is normal!** First run takes ~60 seconds to:
- Load the 150-page PDF
- Create 203 chunks
- Generate embeddings for all chunks (~$0.008 cost)

**After first run**, embeddings are cached and loading takes <2 seconds.

## Understanding the Costs

### One-Time Costs
- **Document embedding**: $0.008 (happens once, cached forever)

### Per-Query Costs
- **Query embedding**: $0.0001
- **Answer generation**: $0.003-0.010 (depending on answer length)
- **Average per query**: ~$0.004

### Example Usage
- 100 queries = $0.40
- 1,000 queries = $4.00
- 10,000 queries = $40.00

**Budget-friendly!** You can experiment extensively for under $1.

## Next Steps

### Explore the UI
- Click on source cards to see full chunks
- Check the latency breakdown to identify bottlenecks
- Monitor cost per query in real-time

### Try Different Questions
- **Factual**: "What was the gross margin in Q4 2025?"
- **Analytical**: "What are the key risks mentioned?"
- **Comparative**: "How did revenue growth compare to previous year?"

### Read the Documentation
- `README.md` - Full feature overview
- `docs/ARCHITECTURE.md` - System design deep-dive
- `docs/iteration_1.md` - Implementation details

### Customize the System
Edit `config.py` to change:
- Chunk size (default: 1000 tokens)
- Number of retrieved chunks (default: 5)
- Models (embedding, LLM)

## Stopping the Server

Press `Ctrl+C` in the terminal where the server is running.

## Restarting

Just run:
```bash
python api.py
```

The cached embeddings will load in ~2 seconds. No re-processing needed!

## Using the Convenience Script

For even faster startup:

```bash
chmod +x run.sh  # Make executable (one-time)
./run.sh         # Start the server
```

The script automatically:
- Checks for virtual environment
- Validates `.env` file
- Installs dependencies if needed
- Starts the server

## Common Workflows

### Development Workflow
```bash
# Activate venv
source venv/bin/activate

# Make code changes
vim src/pipeline.py

# Restart server (Ctrl+C, then:)
python api.py
```

### Force Re-ingestion
If you modify chunking logic or want to re-process:

```bash
# While server is running, in another terminal:
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{"force_reingest": true}'
```

### Check Server Health
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "ready": true,
  "message": "RAGScope is ready to process queries",
  "version": "0.1.0-iteration-1"
}
```

## Getting Help

### Check Logs
The server logs everything to the terminal. Look for:
- Error messages (in red, usually)
- Timing information
- Cost tracking

### Common Issues

| Issue | Likely Cause | Solution |
|-------|--------------|----------|
| 503 Service Unavailable | Pipeline still initializing | Wait 60s on first run |
| 400 Bad Request | Empty query | Type a question |
| 500 Internal Server Error | API key invalid | Check `.env` |
| Slow queries | Large answer | Normal, ~2-4s |

## Performance Tips

### Faster Startup (After First Run)
- Keep ChromaDB files (`data/chroma_db/`) - these are your cache!
- Don't delete the collection

### Faster Queries
- Use shorter questions (fewer embedding tokens)
- Request fewer sources in config (RETRIEVAL_K)
- Consider GPT-4o-mini (already the default, fastest)

### Cost Optimization
- Already using cheapest models (GPT-4o-mini, text-embedding-3-small)
- Cache is automatic (no re-embedding)
- Batch queries if testing many at once

## What's Next?

You've successfully set up RAGScope! 🎉

**Explore these features**:
- ✅ Glass box visualization (see the pipeline in action)
- ✅ Performance metrics (latency, cost, tokens)
- ✅ Source attribution (see which chunks informed the answer)
- ✅ Chunk inspector (examine retrieval quality)

**Future iterations will add**:
- 🔜 Alternative chunking strategies
- 🔜 Query transformation (Multi-Query, HyDE)
- 🔜 Hybrid retrieval + reranking
- 🔜 Comprehensive evaluation metrics
- 🔜 A/B testing framework

## Resources

- **Documentation**: `docs/` directory
- **API Reference**: http://localhost:8000/docs (FastAPI auto-docs)
- **Project Plan**: `ragscope-iterative-build.plan.md`

---

**Happy exploring!** 🔬

If you encounter any issues, check `docs/PROGRESS.md` for troubleshooting tips or review the detailed architecture in `docs/ARCHITECTURE.md`.

