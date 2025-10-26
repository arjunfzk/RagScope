# RAGScope 🔬

**A Glass Box Framework for RAG Analysis**

RAGScope is an interactive web-based framework that deconstructs and visualizes the inner workings of Retrieval-Augmented Generation (RAG) pipelines. Unlike black-box AI systems, RAGScope provides complete transparency into every stage of the RAG process.

## ✨ Features (Iteration 1)

- **📄 Document Processing**: Intelligent chunking of Nvidia's 2025 Annual Report
- **🔍 Semantic Retrieval**: Vector similarity search with ChromaDB
- **🤖 Smart Generation**: GPT-4o-mini powered answers with source citations
- **⚡ Modern LangChain**: Latest LCEL (LangChain Expression Language) patterns
- **🏢 Enterprise Support**: OpenAI organization account integration
- **👁️ Glass Box Visualization**:
  - Real-time pipeline progress tracking
  - Retrieved chunks with similarity scores
  - Latency breakdown by stage
  - Token usage and cost tracking
- **🎨 Professional UI**: Modern dark theme with smooth animations

## 🚀 Quick Start

### Prerequisites

- Python 3.11.x (avoid 3.13 for compatibility)
- OpenAI API key

### Installation

1. **Clone the repository** (or navigate to the project directory):
```bash
cd RagScope
```

2. **Create a virtual environment**:
```bash
python3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**:
```bash
# Create .env file
cp .env.example .env

# Edit .env and add your OpenAI API key
# OPENAI_API_KEY=your_api_key_here
```

5. **Ensure the Nvidia PDF is in place**:
```bash
# The PDF should already be at:
# data/raw/NVIDIA-2025-Annual-Report.pdf
```

### Running the Application

```bash
python api.py
```

The server will start on `http://localhost:8000`

**First Run**: The system will process the Nvidia PDF and generate embeddings (~60-90 seconds). This happens automatically on startup.

**Subsequent Runs**: Cached embeddings are loaded instantly (~1-2 seconds).

### Using the Application

1. Open your browser to `http://localhost:8000`
2. Wait for the status indicator to show "Ready" (green dot)
3. Try sample questions or ask your own:
   - "What was Nvidia's total revenue in fiscal year 2025?"
   - "What are Nvidia's main business segments?"
   - "What were the key drivers of revenue growth?"
   - "How much did Nvidia invest in R&D?"

## 🏗️ Architecture

```
Query Input
    ↓
Query Embedding (text-embedding-3-small)
    ↓
Vector Similarity Search (ChromaDB)
    ↓
Retrieve Top-5 Chunks
    ↓
Prompt Construction (with sources)
    ↓
LLM Generation (gpt-4o-mini)
    ↓
Answer + Sources + Metadata
```

### Technology Stack

- **Backend**: FastAPI + Python 3.11
- **RAG Framework**: LangChain
- **Vector Store**: ChromaDB (embedded)
- **LLM**: OpenAI GPT-4o-mini
- **Embeddings**: OpenAI text-embedding-3-small
- **Frontend**: Vanilla HTML/CSS/JavaScript

## 📊 Glass Box Features

### Pipeline Visualization
See exactly what happens at each stage:
- **Embedding** (~85ms): Query converted to vector
- **Retrieval** (~120ms): Top-5 similar chunks found
- **Generation** (~2-4s): LLM generates answer

### Retrieved Chunks Inspector
- View all retrieved chunks with similarity scores
- See exact content that informed the answer
- Understand why specific chunks were selected

### Metrics Dashboard
- **Latency**: Total and per-stage timing
- **Tokens**: Input/output token counts
- **Cost**: Precise API cost tracking ($0.003-0.010 per query)
- **Quality**: Number of chunks retrieved

## 📁 Project Structure

```
RagScope/
├── data/
│   ├── raw/                    # Source documents
│   ├── processed/              # Chunked documents (future)
│   ├── golden/                 # Test questions (future)
│   └── chroma_db/              # Vector store (auto-generated)
├── src/
│   ├── pipeline.py            # Main RAG orchestration
│   └── utils.py               # Helpers, cost tracking, logging
├── frontend/
│   ├── index.html             # Main UI
│   ├── styles.css             # Professional styling
│   └── app.js                 # Frontend logic
├── api.py                     # FastAPI backend
├── config.py                  # Configuration management
├── requirements.txt           # Dependencies
├── .env                       # API keys (create from .env.example)
└── docs/
    ├── PROGRESS.md            # Iteration tracking
    ├── ARCHITECTURE.md        # System design
    └── iteration_1.md         # This iteration's notes
```

## 🔧 Configuration

Edit `config.py` to customize:

```python
# RAG Configuration
CHUNK_SIZE = 1000           # Tokens per chunk
CHUNK_OVERLAP = 200         # Token overlap between chunks
RETRIEVAL_K = 5             # Number of chunks to retrieve

# Model Configuration
EMBEDDING_MODEL = "text-embedding-3-small"
LLM_MODEL = "gpt-4o-mini"
```

## 💰 Cost Analysis

Based on typical queries:

- **Embedding** (one-time): ~$0.008 for entire document
- **Per Query**:
  - Query embedding: ~$0.0001
  - Generation: ~$0.003-0.010 (depending on answer length)
- **Total per query**: ~$0.003-0.010

The system caches embeddings, so you only pay the one-time embedding cost once.

## 🛠️ Development

### Running in Development Mode

```bash
# Enable auto-reload
uvicorn api:app --reload --host 0.0.0.0 --port 8000
```

### Force Re-ingestion

To re-process the document (e.g., after changing chunking strategy):

```bash
curl -X POST http://localhost:8000/ingest -H "Content-Type: application/json" -d '{"force_reingest": true}'
```

## 📝 API Endpoints

- `GET /` - Serve frontend
- `GET /health` - System health check
- `POST /query` - Submit a query
  ```json
  {"question": "What was Nvidia's revenue?"}
  ```
- `POST /ingest` - Trigger document re-ingestion
- `GET /chunks` - Retrieve all document chunks

## 🎯 Iteration Roadmap

- ✅ **Iteration 1**: Vanilla RAG with glass box UI
- 🔜 **Iteration 2**: Chunk inspector + alternative strategies
- 🔜 **Iteration 3**: Query transformation (Multi-Query, HyDE)
- 🔜 **Iteration 4**: Hybrid retrieval + reranking
- 🔜 **Iteration 5**: Evaluation metrics (latency, cost, faithfulness)
- 🔜 **Iteration 6**: Ground truth metrics + A/B testing
- 🔜 **Iteration 7**: Layout-aware chunking + prompt inspector
- 🔜 **Iteration 8**: Open-source models + production polish

## 📚 Documentation

See the `docs/` directory for:
- `PROGRESS.md` - Development progress tracking
- `ARCHITECTURE.md` - Detailed system architecture
- `iteration_X.md` - Per-iteration implementation notes

## 🤝 Contributing

This is a portfolio project demonstrating RAG engineering expertise. Each iteration adds new capabilities while maintaining full backward compatibility.

## 📄 License

MIT License - Feel free to use this project as a reference or starting point for your own RAG systems.

## 🙏 Acknowledgments

Built with:
- [LangChain](https://github.com/langchain-ai/langchain) - RAG orchestration
- [ChromaDB](https://www.trychroma.com/) - Vector database
- [OpenAI](https://openai.com/) - Embeddings and LLM
- [FastAPI](https://fastapi.tiangolo.com/) - Backend framework

---

**RAGScope** - Making RAG transparent, one query at a time. 🔬
