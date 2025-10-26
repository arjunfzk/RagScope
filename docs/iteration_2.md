# Iteration 2: Glass Box - Chunk Inspector

**Date**: October 26, 2025  
**Status**: Implementation Plan  
**Time Estimate**: 6-8 hours

## Overview

Iteration 2 focuses on making the chunking process completely transparent and adding alternative chunking strategies. The goal is to create a comprehensive "Chunk Inspector" that allows users to see exactly how documents were split, compare different chunking strategies, and experiment with system prompts.

## Goals

1. **Chunking Transparency**: Make chunking process completely visible
2. **Strategy Comparison**: Add Fixed-size chunking as alternative to Recursive
3. **Interactive Inspector**: Build comprehensive chunk inspection UI
4. **System Prompt Experimentation**: Allow users to test different prompts
5. **Visual Chunk Boundaries**: Show how chunks relate to original document

## Current State Analysis

### What's Already Implemented (Iteration 1)

✅ **Basic Recursive Chunking**:
```python
# Current implementation in pipeline.py
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=config.CHUNK_SIZE,
    chunk_overlap=config.CHUNK_OVERLAP,
    separators=["\n\n", "\n", ". ", " ", ""],
    length_function=len,
)
```

✅ **Chunk Metadata Storage**:
- Chunk ID, content, metadata, token count, page number
- Strategy information stored in `get_all_chunks()`

✅ **Basic Chunk Inspector**:
- `/chunks` endpoint returns all chunks
- Right drawer shows chunk details

### What Needs to Be Added

❌ **Alternative Chunking Strategy**: Fixed-size chunking
❌ **Strategy Comparison**: Side-by-side comparison
❌ **System Prompt Experimentation**: Dynamic prompt testing
❌ **Visual Chunk Boundaries**: Highlight chunks in original text
❌ **Advanced Chunk Inspector**: Interactive exploration

## Implementation Plan

### Phase 1: Backend Enhancements (3-4 hours)

#### 1.1 Add Multiple Chunking Strategies

**File**: `src/pipeline.py`

```python
from langchain_text_splitters import RecursiveCharacterTextSplitter, CharacterTextSplitter
from typing import Literal

class RAGPipeline:
    def __init__(self):
        # ... existing code ...
        self.chunking_strategy = "recursive"  # Default strategy
        self.chunking_metadata = {}
    
    def _get_text_splitter(self, strategy: Literal["recursive", "fixed"] = "recursive"):
        """
        Get text splitter based on strategy.
        
        Args:
            strategy: Chunking strategy to use
            
        Returns:
            Configured text splitter
        """
        if strategy == "recursive":
            return RecursiveCharacterTextSplitter(
                chunk_size=config.CHUNK_SIZE,
                chunk_overlap=config.CHUNK_OVERLAP,
                separators=["\n\n", "\n", ". ", " ", ""],
                length_function=len,
            )
        elif strategy == "fixed":
            return CharacterTextSplitter(
                chunk_size=config.CHUNK_SIZE,
                chunk_overlap=config.CHUNK_OVERLAP,
                separator="\n\n",  # Simple separator for fixed-size
                length_function=len,
            )
        else:
            raise ValueError(f"Unknown chunking strategy: {strategy}")
    
    def ingest_document_with_strategy(
        self, 
        strategy: Literal["recursive", "fixed"] = "recursive",
        force_reingest: bool = False
    ) -> Dict[str, Any]:
        """
        Ingest document with specified chunking strategy.
        
        Args:
            strategy: Chunking strategy to use
            force_reingest: Force re-processing even if cached
            
        Returns:
            Ingestion metadata with strategy information
        """
        self.chunking_strategy = strategy
        
        # Check for cached version with same strategy
        cache_key = f"{config.CHROMA_COLLECTION_NAME}_{strategy}"
        if not force_reingest and self._check_existing_collection(cache_key):
            return self._load_cached_collection(cache_key)
        
        # Process with new strategy
        return self._process_document_with_strategy(strategy)
    
    def _process_document_with_strategy(self, strategy: str) -> Dict[str, Any]:
        """Process document with specified chunking strategy."""
        # Load PDF (same as before)
        loader = PyMuPDFLoader(str(config.NVIDIA_PDF_PATH))
        documents = loader.load()
        
        # Use specified chunking strategy
        text_splitter = self._get_text_splitter(strategy)
        chunks = text_splitter.split_documents(documents)
        
        # Store strategy metadata
        self.chunking_metadata = {
            "strategy": strategy,
            "chunk_size": config.CHUNK_SIZE,
            "chunk_overlap": config.CHUNK_OVERLAP,
            "separators": text_splitter._separators if hasattr(text_splitter, '_separators') else None,
            "chunk_count": len(chunks),
        }
        
        # Continue with embedding and storage...
        # (rest of ingestion logic)
```

#### 1.2 System Prompt Experimentation

**File**: `src/pipeline.py`

```python
class RAGPipeline:
    def __init__(self):
        # ... existing code ...
        self.system_prompts = {
            "precise": """You are a precise financial analyst assistant. Use the following context from Nvidia's Annual Report to answer the question.

IMPORTANT INSTRUCTIONS:
1. Only use information from the provided context
2. If the context doesn't contain enough information, say so explicitly
3. For numerical data, include the exact figures from the context
4. Be concise but complete

Context:
{context}

Question: {question}

Answer:""",
            
            "conversational": """You are a helpful financial assistant. Use the provided context to answer questions about Nvidia's business.

Context:
{context}

Question: {question}

Please provide a helpful answer based on the context. If you're unsure about something, mention that the information might not be complete.""",
            
            "analytical": """You are a financial analyst. Analyze the provided context and answer the question with detailed insights.

Context:
{context}

Question: {question}

Provide a thorough analysis with specific data points and business insights."""
        }
        
        self.current_prompt = "precise"  # Default prompt
    
    def set_system_prompt(self, prompt_name: str):
        """Set the system prompt for the RAG chain."""
        if prompt_name not in self.system_prompts:
            raise ValueError(f"Unknown prompt: {prompt_name}")
        
        self.current_prompt = prompt_name
        if self.is_initialized:
            self._initialize_qa_chain()  # Re-initialize with new prompt
    
    def get_available_prompts(self) -> Dict[str, str]:
        """Get all available system prompts."""
        return {
            name: prompt.split('\n')[0]  # First line as description
            for name, prompt in self.system_prompts.items()
        }
    
    def _initialize_qa_chain(self):
        """Initialize RAG chain with current system prompt."""
        # Use current prompt
        prompt_template = self.system_prompts[self.current_prompt]
        
        PROMPT = PromptTemplate(
            template=prompt_template,
            input_variables=["context", "question"]
        )
        
        # ... rest of LCEL chain setup
```

#### 1.3 Enhanced Chunk Metadata

**File**: `src/pipeline.py`

```python
def get_chunks_with_strategy(self, strategy: str = None) -> Dict[str, Any]:
    """
    Get chunks with detailed metadata including strategy information.
    
    Args:
        strategy: Specific strategy to filter by (optional)
        
    Returns:
        Enhanced chunk metadata
    """
    if not self.is_initialized:
        raise RuntimeError("Pipeline not initialized.")
    
    collection = self.vectorstore._collection
    results = collection.get(include=["documents", "metadatas"])
    
    chunks = []
    for i, (doc, metadata) in enumerate(zip(results["documents"], results["metadatas"])):
        chunk_info = {
            "id": i + 1,
            "content": doc,
            "metadata": metadata,
            "token_count": count_tokens(doc),
            "page": metadata.get("page", "unknown"),
            "strategy": self.chunking_strategy,
            "chunk_size": config.CHUNK_SIZE,
            "chunk_overlap": config.CHUNK_OVERLAP,
            "boundaries": self._analyze_chunk_boundaries(doc, metadata),
        }
        chunks.append(chunk_info)
    
    return {
        "chunks": chunks,
        "total_count": len(chunks),
        "strategy": self.chunking_strategy,
        "parameters": self.chunking_metadata,
        "available_strategies": ["recursive", "fixed"],
    }

def _analyze_chunk_boundaries(self, content: str, metadata: dict) -> Dict[str, Any]:
    """Analyze chunk boundaries for visualization."""
    return {
        "starts_with_sentence": content[0].isupper(),
        "ends_with_sentence": content[-1] in ".!?",
        "starts_with_paragraph": content.startswith("\n\n"),
        "ends_with_paragraph": content.endswith("\n\n"),
        "sentence_count": len([s for s in content.split('.') if s.strip()]),
        "word_count": len(content.split()),
    }
```

### Phase 2: API Enhancements (1-2 hours)

#### 2.1 New API Endpoints

**File**: `api.py`

```python
from pydantic import BaseModel
from typing import Literal

class ChunkingStrategyRequest(BaseModel):
    strategy: Literal["recursive", "fixed"]
    force_reingest: bool = False

class SystemPromptRequest(BaseModel):
    prompt_name: str

class ChunkAnalysisRequest(BaseModel):
    chunk_id: int
    strategy: str = None

@app.post("/chunking/strategy")
async def set_chunking_strategy(request: ChunkingStrategyRequest):
    """Set chunking strategy and re-ingest if needed."""
    try:
        metadata = pipeline.ingest_document_with_strategy(
            strategy=request.strategy,
            force_reingest=request.force_reingest
        )
        return {
            "status": "success",
            "strategy": request.strategy,
            "metadata": metadata
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/prompt/set")
async def set_system_prompt(request: SystemPromptRequest):
    """Set system prompt for the RAG chain."""
    try:
        pipeline.set_system_prompt(request.prompt_name)
        return {
            "status": "success",
            "prompt": request.prompt_name,
            "available_prompts": pipeline.get_available_prompts()
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/prompt/available")
async def get_available_prompts():
    """Get all available system prompts."""
    return pipeline.get_available_prompts()

@app.get("/chunks/strategy/{strategy}")
async def get_chunks_by_strategy(strategy: str):
    """Get chunks for specific strategy."""
    try:
        return pipeline.get_chunks_with_strategy(strategy)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/chunking/compare")
async def compare_chunking_strategies():
    """Compare different chunking strategies."""
    try:
        # This would require storing multiple strategies
        # For now, return current strategy info
        return {
            "current_strategy": pipeline.chunking_strategy,
            "available_strategies": ["recursive", "fixed"],
            "metadata": pipeline.chunking_metadata
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

### Phase 3: Frontend Enhancements (3-4 hours)

#### 3.1 Enhanced Chunk Inspector UI

**File**: `frontend/index.html`

```html
<!-- Enhanced Chunk Inspector Panel -->
<aside class="right-drawer" id="chunkInspector">
    <div class="drawer-header">
        <h3>Chunk Inspector</h3>
        <div class="inspector-controls">
            <select id="strategySelector">
                <option value="recursive">Recursive Chunking</option>
                <option value="fixed">Fixed-Size Chunking</option>
            </select>
            <button id="compareStrategies" class="btn-secondary">Compare</button>
        </div>
    </div>
    
    <div class="inspector-content">
        <!-- Strategy Comparison View -->
        <div id="strategyComparison" class="comparison-view" style="display: none;">
            <div class="strategy-panel">
                <h4>Recursive Chunking</h4>
                <div id="recursiveStats" class="strategy-stats"></div>
            </div>
            <div class="strategy-panel">
                <h4>Fixed-Size Chunking</h4>
                <div id="fixedStats" class="strategy-stats"></div>
            </div>
        </div>
        
        <!-- Individual Chunk View -->
        <div id="chunkDetails" class="chunk-details">
            <div class="chunk-navigation">
                <button id="prevChunk" class="btn-icon">←</button>
                <span id="chunkCounter">1 / 885</span>
                <button id="nextChunk" class="btn-icon">→</button>
            </div>
            
            <div class="chunk-content">
                <div class="chunk-header">
                    <span class="chunk-id">Chunk #<span id="chunkId">1</span></span>
                    <span class="chunk-meta">
                        <span id="chunkTokens">487 tokens</span> • 
                        <span id="chunkPage">Page 12</span>
                    </span>
                </div>
                
                <div class="chunk-text" id="chunkText">
                    <!-- Chunk content will be displayed here -->
                </div>
                
                <div class="chunk-analysis">
                    <h5>Boundary Analysis</h5>
                    <div id="boundaryInfo" class="boundary-info">
                        <!-- Boundary analysis will be shown here -->
                    </div>
                </div>
            </div>
        </div>
    </div>
</aside>

<!-- System Prompt Experimentation Panel -->
<div class="prompt-experiment-panel" id="promptPanel">
    <div class="panel-header">
        <h3>System Prompt Experimentation</h3>
        <button id="togglePromptPanel" class="btn-icon">⚙️</button>
    </div>
    
    <div class="panel-content">
        <div class="prompt-selector">
            <label for="promptSelect">Choose Prompt Style:</label>
            <select id="promptSelect">
                <option value="precise">Precise Analyst</option>
                <option value="conversational">Conversational</option>
                <option value="analytical">Analytical</option>
            </select>
        </div>
        
        <div class="prompt-preview">
            <h5>Current Prompt:</h5>
            <div id="promptPreview" class="prompt-text">
                <!-- Current prompt will be displayed here -->
            </div>
        </div>
        
        <div class="prompt-actions">
            <button id="testPrompt" class="btn-primary">Test with Current Query</button>
            <button id="resetPrompt" class="btn-secondary">Reset to Default</button>
        </div>
    </div>
</div>
```

#### 3.2 Enhanced JavaScript Functionality

**File**: `frontend/app.js`

```javascript
// Enhanced state management
const state = {
    isInitialized: false,
    isQuerying: false,
    currentResult: null,
    currentChunk: 0,
    totalChunks: 0,
    currentStrategy: 'recursive',
    currentPrompt: 'precise',
    chunks: [],
    strategies: {}
};

// Chunk Inspector functionality
class ChunkInspector {
    constructor() {
        this.currentChunkIndex = 0;
        this.chunks = [];
        this.initializeElements();
        this.bindEvents();
    }
    
    initializeElements() {
        this.elements = {
            strategySelector: document.getElementById('strategySelector'),
            compareButton: document.getElementById('compareStrategies'),
            chunkCounter: document.getElementById('chunkCounter'),
            chunkId: document.getElementById('chunkId'),
            chunkText: document.getElementById('chunkText'),
            chunkTokens: document.getElementById('chunkTokens'),
            chunkPage: document.getElementById('chunkPage'),
            boundaryInfo: document.getElementById('boundaryInfo'),
            prevChunk: document.getElementById('prevChunk'),
            nextChunk: document.getElementById('nextChunk'),
            strategyComparison: document.getElementById('strategyComparison'),
            chunkDetails: document.getElementById('chunkDetails')
        };
    }
    
    bindEvents() {
        this.elements.strategySelector.addEventListener('change', (e) => {
            this.switchStrategy(e.target.value);
        });
        
        this.elements.compareButton.addEventListener('click', () => {
            this.compareStrategies();
        });
        
        this.elements.prevChunk.addEventListener('click', () => {
            this.navigateChunk(-1);
        });
        
        this.elements.nextChunk.addEventListener('click', () => {
            this.navigateChunk(1);
        });
    }
    
    async switchStrategy(strategy) {
        try {
            showLoading('Switching chunking strategy...');
            
            const response = await fetch('/chunking/strategy', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ 
                    strategy: strategy,
                    force_reingest: true 
                })
            });
            
            if (response.ok) {
                const result = await response.json();
                state.currentStrategy = strategy;
                await this.loadChunks();
                showSuccess(`Switched to ${strategy} chunking`);
            } else {
                throw new Error('Failed to switch strategy');
            }
        } catch (error) {
            showError(`Error switching strategy: ${error.message}`);
        } finally {
            hideLoading();
        }
    }
    
    async loadChunks() {
        try {
            const response = await fetch(`/chunks/strategy/${state.currentStrategy}`);
            const data = await response.json();
            
            this.chunks = data.chunks;
            state.totalChunks = data.total_count;
            this.currentChunkIndex = 0;
            
            this.updateChunkDisplay();
            this.updateChunkCounter();
        } catch (error) {
            console.error('Error loading chunks:', error);
        }
    }
    
    updateChunkDisplay() {
        if (this.chunks.length === 0) return;
        
        const chunk = this.chunks[this.currentChunkIndex];
        
        this.elements.chunkId.textContent = chunk.id;
        this.elements.chunkText.textContent = chunk.content;
        this.elements.chunkTokens.textContent = `${chunk.token_count} tokens`;
        this.elements.chunkPage.textContent = `Page ${chunk.page}`;
        
        // Update boundary analysis
        this.updateBoundaryAnalysis(chunk.boundaries);
    }
    
    updateBoundaryAnalysis(boundaries) {
        const boundaryInfo = `
            <div class="boundary-item">
                <span class="boundary-label">Starts with sentence:</span>
                <span class="boundary-value ${boundaries.starts_with_sentence ? 'good' : 'warning'}">
                    ${boundaries.starts_with_sentence ? '✓' : '✗'}
                </span>
            </div>
            <div class="boundary-item">
                <span class="boundary-label">Ends with sentence:</span>
                <span class="boundary-value ${boundaries.ends_with_sentence ? 'good' : 'warning'}">
                    ${boundaries.ends_with_sentence ? '✓' : '✗'}
                </span>
            </div>
            <div class="boundary-item">
                <span class="boundary-label">Sentences:</span>
                <span class="boundary-value">${boundaries.sentence_count}</span>
            </div>
            <div class="boundary-item">
                <span class="boundary-label">Words:</span>
                <span class="boundary-value">${boundaries.word_count}</span>
            </div>
        `;
        
        this.elements.boundaryInfo.innerHTML = boundaryInfo;
    }
    
    navigateChunk(direction) {
        const newIndex = this.currentChunkIndex + direction;
        
        if (newIndex >= 0 && newIndex < this.chunks.length) {
            this.currentChunkIndex = newIndex;
            this.updateChunkDisplay();
            this.updateChunkCounter();
        }
    }
    
    updateChunkCounter() {
        this.elements.chunkCounter.textContent = 
            `${this.currentChunkIndex + 1} / ${this.chunks.length}`;
    }
    
    async compareStrategies() {
        try {
            showLoading('Comparing chunking strategies...');
            
            // Load both strategies
            const [recursiveData, fixedData] = await Promise.all([
                fetch('/chunks/strategy/recursive').then(r => r.json()),
                fetch('/chunks/strategy/fixed').then(r => r.json())
            ]);
            
            this.displayStrategyComparison(recursiveData, fixedData);
            this.elements.strategyComparison.style.display = 'block';
            this.elements.chunkDetails.style.display = 'none';
            
        } catch (error) {
            showError(`Error comparing strategies: ${error.message}`);
        } finally {
            hideLoading();
        }
    }
    
    displayStrategyComparison(recursiveData, fixedData) {
        const recursiveStats = `
            <div class="stat-item">
                <span class="stat-label">Total Chunks:</span>
                <span class="stat-value">${recursiveData.total_count}</span>
            </div>
            <div class="stat-item">
                <span class="stat-label">Avg Tokens:</span>
                <span class="stat-value">${this.calculateAvgTokens(recursiveData.chunks)}</span>
            </div>
            <div class="stat-item">
                <span class="stat-label">Boundary Quality:</span>
                <span class="stat-value">${this.calculateBoundaryQuality(recursiveData.chunks)}%</span>
            </div>
        `;
        
        const fixedStats = `
            <div class="stat-item">
                <span class="stat-label">Total Chunks:</span>
                <span class="stat-value">${fixedData.total_count}</span>
            </div>
            <div class="stat-item">
                <span class="stat-label">Avg Tokens:</span>
                <span class="stat-value">${this.calculateAvgTokens(fixedData.chunks)}</span>
            </div>
            <div class="stat-item">
                <span class="stat-label">Boundary Quality:</span>
                <span class="stat-value">${this.calculateBoundaryQuality(fixedData.chunks)}%</span>
            </div>
        `;
        
        document.getElementById('recursiveStats').innerHTML = recursiveStats;
        document.getElementById('fixedStats').innerHTML = fixedStats;
    }
    
    calculateAvgTokens(chunks) {
        const total = chunks.reduce((sum, chunk) => sum + chunk.token_count, 0);
        return Math.round(total / chunks.length);
    }
    
    calculateBoundaryQuality(chunks) {
        const goodBoundaries = chunks.filter(chunk => 
            chunk.boundaries.starts_with_sentence && chunk.boundaries.ends_with_sentence
        ).length;
        return Math.round((goodBoundaries / chunks.length) * 100);
    }
}

// System Prompt Experimentation
class PromptExperimenter {
    constructor() {
        this.initializeElements();
        this.bindEvents();
        this.loadAvailablePrompts();
    }
    
    initializeElements() {
        this.elements = {
            promptSelect: document.getElementById('promptSelect'),
            promptPreview: document.getElementById('promptPreview'),
            testButton: document.getElementById('testPrompt'),
            resetButton: document.getElementById('resetPrompt')
        };
    }
    
    bindEvents() {
        this.elements.promptSelect.addEventListener('change', (e) => {
            this.setPrompt(e.target.value);
        });
        
        this.elements.testButton.addEventListener('click', () => {
            this.testCurrentPrompt();
        });
        
        this.elements.resetButton.addEventListener('click', () => {
            this.resetToDefault();
        });
    }
    
    async loadAvailablePrompts() {
        try {
            const response = await fetch('/prompt/available');
            const prompts = await response.json();
            
            // Populate dropdown
            this.elements.promptSelect.innerHTML = '';
            Object.entries(prompts).forEach(([key, description]) => {
                const option = document.createElement('option');
                option.value = key;
                option.textContent = description;
                this.elements.promptSelect.appendChild(option);
            });
            
        } catch (error) {
            console.error('Error loading prompts:', error);
        }
    }
    
    async setPrompt(promptName) {
        try {
            const response = await fetch('/prompt/set', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ prompt_name: promptName })
            });
            
            if (response.ok) {
                state.currentPrompt = promptName;
                this.updatePromptPreview();
                showSuccess(`Switched to ${promptName} prompt`);
            } else {
                throw new Error('Failed to set prompt');
            }
        } catch (error) {
            showError(`Error setting prompt: ${error.message}`);
        }
    }
    
    updatePromptPreview() {
        // This would need to fetch the actual prompt content
        // For now, show a description
        const promptDescriptions = {
            'precise': 'Precise financial analyst with strict context adherence',
            'conversational': 'Friendly assistant with conversational tone',
            'analytical': 'Detailed analyst with comprehensive insights'
        };
        
        this.elements.promptPreview.textContent = 
            promptDescriptions[state.currentPrompt] || 'Unknown prompt';
    }
    
    async testCurrentPrompt() {
        if (!state.currentResult) {
            showError('No query to test with. Please run a query first.');
            return;
        }
        
        try {
            showLoading('Testing prompt with current query...');
            
            // Re-run the same query with new prompt
            const response = await fetch('/query', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ 
                    question: state.currentResult.metadata.question 
                })
            });
            
            if (response.ok) {
                const newResult = await response.json();
                this.displayPromptComparison(state.currentResult, newResult);
            } else {
                throw new Error('Failed to test prompt');
            }
        } catch (error) {
            showError(`Error testing prompt: ${error.message}`);
        } finally {
            hideLoading();
        }
    }
    
    displayPromptComparison(originalResult, newResult) {
        // Create comparison modal or panel
        const comparisonHtml = `
            <div class="prompt-comparison">
                <h4>Prompt Comparison Results</h4>
                <div class="comparison-row">
                    <div class="comparison-column">
                        <h5>Original Prompt</h5>
                        <div class="answer-preview">${originalResult.answer.substring(0, 200)}...</div>
                    </div>
                    <div class="comparison-column">
                        <h5>New Prompt</h5>
                        <div class="answer-preview">${newResult.answer.substring(0, 200)}...</div>
                    </div>
                </div>
            </div>
        `;
        
        // Display comparison (could be a modal or new section)
        document.getElementById('promptComparison').innerHTML = comparisonHtml;
    }
    
    async resetToDefault() {
        await this.setPrompt('precise');
    }
}

// Initialize components when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.chunkInspector = new ChunkInspector();
    window.promptExperimenter = new PromptExperimenter();
});
```

### Phase 4: Enhanced Styling (1 hour)

**File**: `frontend/styles.css`

```css
/* Enhanced Chunk Inspector Styles */
.right-drawer {
    width: 400px;
    background: rgba(255, 255, 255, 0.05);
    border-left: 1px solid rgba(255, 255, 255, 0.1);
    backdrop-filter: blur(10px);
}

.inspector-controls {
    display: flex;
    gap: 0.5rem;
    margin-bottom: 1rem;
}

.inspector-controls select {
    flex: 1;
    padding: 0.5rem;
    background: rgba(255, 255, 255, 0.1);
    border: 1px solid rgba(255, 255, 255, 0.2);
    border-radius: 0.5rem;
    color: white;
}

.chunk-navigation {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 1rem;
    padding: 0.5rem;
    background: rgba(255, 255, 255, 0.05);
    border-radius: 0.5rem;
}

.chunk-content {
    max-height: 60vh;
    overflow-y: auto;
}

.chunk-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 1rem;
    padding-bottom: 0.5rem;
    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.chunk-text {
    background: rgba(255, 255, 255, 0.05);
    padding: 1rem;
    border-radius: 0.5rem;
    margin-bottom: 1rem;
    line-height: 1.6;
    font-size: 0.9rem;
}

.boundary-analysis {
    background: rgba(255, 255, 255, 0.03);
    padding: 1rem;
    border-radius: 0.5rem;
    border: 1px solid rgba(255, 255, 255, 0.1);
}

.boundary-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.5rem;
}

.boundary-value.good {
    color: #10b981;
}

.boundary-value.warning {
    color: #f59e0b;
}

/* Strategy Comparison Styles */
.comparison-view {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 1rem;
}

.strategy-panel {
    background: rgba(255, 255, 255, 0.05);
    padding: 1rem;
    border-radius: 0.5rem;
    border: 1px solid rgba(255, 255, 255, 0.1);
}

.strategy-stats {
    margin-top: 1rem;
}

.stat-item {
    display: flex;
    justify-content: space-between;
    margin-bottom: 0.5rem;
    padding: 0.25rem 0;
}

.stat-value {
    font-weight: 600;
    color: var(--accent-primary);
}

/* Prompt Experimentation Styles */
.prompt-experiment-panel {
    position: fixed;
    top: 50%;
    right: 2rem;
    transform: translateY(-50%);
    width: 300px;
    background: rgba(0, 0, 0, 0.9);
    border: 1px solid rgba(255, 255, 255, 0.2);
    border-radius: 1rem;
    padding: 1rem;
    backdrop-filter: blur(20px);
    z-index: 1000;
    display: none;
}

.prompt-experiment-panel.show {
    display: block;
}

.prompt-selector {
    margin-bottom: 1rem;
}

.prompt-selector select {
    width: 100%;
    padding: 0.5rem;
    background: rgba(255, 255, 255, 0.1);
    border: 1px solid rgba(255, 255, 255, 0.2);
    border-radius: 0.5rem;
    color: white;
}

.prompt-preview {
    background: rgba(255, 255, 255, 0.05);
    padding: 1rem;
    border-radius: 0.5rem;
    margin-bottom: 1rem;
    font-size: 0.9rem;
    line-height: 1.4;
}

.prompt-actions {
    display: flex;
    gap: 0.5rem;
}

.prompt-actions button {
    flex: 1;
    padding: 0.5rem;
    border: none;
    border-radius: 0.5rem;
    cursor: pointer;
    transition: all 0.2s ease;
}

.btn-primary {
    background: var(--accent-primary);
    color: white;
}

.btn-secondary {
    background: rgba(255, 255, 255, 0.1);
    color: white;
    border: 1px solid rgba(255, 255, 255, 0.2);
}

/* Responsive Design */
@media (max-width: 768px) {
    .right-drawer {
        width: 100%;
        position: fixed;
        top: 0;
        right: -100%;
        height: 100vh;
        z-index: 1000;
        transition: right 0.3s ease;
    }
    
    .right-drawer.open {
        right: 0;
    }
    
    .comparison-view {
        grid-template-columns: 1fr;
    }
    
    .prompt-experiment-panel {
        position: fixed;
        top: 1rem;
        right: 1rem;
        left: 1rem;
        width: auto;
        transform: none;
    }
}
```

## Success Criteria

### ✅ **Chunking Transparency**
- [ ] User can see exactly how document was split
- [ ] Chunk boundaries are clearly visible
- [ ] Metadata shows token count, page, strategy used
- [ ] Boundary analysis shows quality metrics

### ✅ **Strategy Comparison**
- [ ] Can toggle between Recursive and Fixed chunking
- [ ] Side-by-side comparison shows differences
- [ ] Statistics show chunk count, average tokens, boundary quality
- [ ] Visual indicators highlight strategy differences

### ✅ **System Prompt Experimentation**
- [ ] Can switch between different prompt styles
- [ ] Prompt preview shows current configuration
- [ ] Can test prompts with same query
- [ ] Comparison shows how prompts affect responses

### ✅ **Interactive Inspector**
- [ ] Navigate through all chunks with prev/next buttons
- [ ] Chunk counter shows current position
- [ ] Boundary analysis for each chunk
- [ ] Responsive design works on mobile

### ✅ **Enhanced UI**
- [ ] Professional styling matches Iteration 1 design
- [ ] Smooth animations and transitions
- [ ] Loading states for all operations
- [ ] Error handling with user-friendly messages

## Technical Debt to Address

1. **ChromaDB Deprecation Warning**: Update to `langchain-chroma` package
2. **Pydantic Deprecation**: Update to `ConfigDict` instead of class-based config
3. **FastAPI Deprecation**: Update to lifespan event handlers
4. **Error Handling**: Add comprehensive error handling for all new endpoints
5. **Testing**: Add unit tests for new chunking strategies

## Future Enhancements (Iteration 3+)

1. **Semantic Chunking**: Add semantic similarity-based chunking
2. **Layout-Aware Chunking**: Preserve table structure for financial documents
3. **Chunk Overlap Visualization**: Show overlapping regions between chunks
4. **Chunk Quality Metrics**: Automated scoring of chunk quality
5. **Custom Chunking Parameters**: Allow users to adjust chunk size/overlap
6. **Chunk Export**: Export chunks as separate documents
7. **Advanced Prompt Templates**: More sophisticated prompt engineering options

## Implementation Timeline

- **Day 1**: Backend enhancements (3-4 hours)
- **Day 2**: API endpoints and frontend structure (2-3 hours)
- **Day 3**: JavaScript functionality and styling (2-3 hours)
- **Day 4**: Testing, debugging, and polish (1-2 hours)

**Total Estimated Time**: 8-12 hours

---

**Author**: Arjun  
**Date**: October 26, 2025  
**Version**: 0.2.0-iteration-2-plan
