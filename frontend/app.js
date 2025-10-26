/**
 * RAGScope Frontend JavaScript - Iteration 1
 * 
 * Handles all frontend interactions, API calls, and glass box visualizations.
 */

// ===== State Management =====
const state = {
    isInitialized: false,
    isQuerying: false,
    currentResult: null,
};

// ===== DOM Elements =====
const elements = {
    statusIndicator: document.getElementById('statusIndicator'),
    queryInput: document.getElementById('queryInput'),
    queryButton: document.getElementById('queryButton'),
    pipelineTracker: document.getElementById('pipelineTracker'),
    welcomeMessage: document.getElementById('welcomeMessage'),
    resultsContainer: document.getElementById('resultsContainer'),
    answerSection: document.getElementById('answerSection'),
    answerContent: document.getElementById('answerContent'),
    answerMetadata: document.getElementById('answerMetadata'),
    sourcesSection: document.getElementById('sourcesSection'),
    sourcesGrid: document.getElementById('sourcesGrid'),
    sourceCount: document.getElementById('sourceCount'),
    metricsSection: document.getElementById('metricsSection'),
    metricLatency: document.getElementById('metricLatency'),
    metricTokens: document.getElementById('metricTokens'),
    metricCost: document.getElementById('metricCost'),
    metricChunks: document.getElementById('metricChunks'),
    latencyBreakdown: document.getElementById('latencyBreakdown'),
    rightDrawer: document.getElementById('rightDrawer'),
    drawerContent: document.getElementById('drawerContent'),
    drawerToggle: document.getElementById('drawerToggle'),
};

// ===== API Functions =====

/**
 * Check system health and readiness
 */
async function checkHealth() {
    try {
        const response = await fetch('/health');
        const data = await response.json();
        
        updateStatusIndicator(data.status, data.message);
        state.isInitialized = data.ready;
        
        if (data.ready) {
            elements.queryInput.disabled = false;
            elements.queryButton.disabled = false;
        }
        
        return data.ready;
    } catch (error) {
        console.error('Health check failed:', error);
        updateStatusIndicator('error', 'Failed to connect to backend');
        return false;
    }
}

/**
 * Submit a query to the RAG pipeline
 */
async function submitQuery(question) {
    if (state.isQuerying) return;
    
    state.isQuerying = true;
    updateUIForQuerying();
    
    try {
        const response = await fetch('/query', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ question }),
        });
        
        if (!response.ok) {
            throw new Error(`Query failed: ${response.statusText}`);
        }
        
        const result = await response.json();
        state.currentResult = result;
        
        displayResults(result);
        
    } catch (error) {
        console.error('Query failed:', error);
        showError(error.message);
    } finally {
        state.isQuerying = false;
        resetPipelineTracker();
    }
}

// ===== UI Update Functions =====

/**
 * Update the status indicator in the header
 */
function updateStatusIndicator(status, message) {
    const dot = elements.statusIndicator.querySelector('.status-dot');
    const text = elements.statusIndicator.querySelector('.status-text');
    
    // Remove all status classes
    dot.classList.remove('status-loading', 'status-ready', 'status-error');
    
    // Add appropriate class
    if (status === 'healthy' || status === 'ready') {
        dot.classList.add('status-ready');
    } else if (status === 'error') {
        dot.classList.add('status-error');
    } else {
        dot.classList.add('status-loading');
    }
    
    text.textContent = message;
}

/**
 * Update UI to show querying state
 */
function updateUIForQuerying() {
    // Disable input
    elements.queryInput.disabled = true;
    elements.queryButton.disabled = true;
    elements.queryButton.querySelector('.button-text').textContent = 'Processing...';
    
    // Hide welcome message
    elements.welcomeMessage.style.display = 'none';
    
    // Show and animate pipeline tracker
    elements.pipelineTracker.style.display = 'flex';
    animatePipeline();
    
    // Hide previous results
    elements.answerSection.style.display = 'none';
    elements.sourcesSection.style.display = 'none';
    elements.metricsSection.style.display = 'none';
}

/**
 * Animate pipeline stages sequentially
 */
function animatePipeline() {
    const steps = ['embedding', 'retrieval', 'generation'];
    let currentStep = 0;
    
    const interval = setInterval(() => {
        if (currentStep < steps.length && state.isQuerying) {
            const stepElement = document.querySelector(`[data-step="${steps[currentStep]}"]`);
            stepElement.classList.add('active');
            
            // Mark previous steps as completed
            if (currentStep > 0) {
                const prevStep = document.querySelector(`[data-step="${steps[currentStep - 1]}"]`);
                prevStep.classList.remove('active');
                prevStep.classList.add('completed');
                prevStep.querySelector('.step-status').textContent = '✓';
            }
            
            currentStep++;
        } else {
            clearInterval(interval);
            
            if (!state.isQuerying) {
                // Mark last step as completed
                const lastStep = document.querySelector(`[data-step="${steps[steps.length - 1]}"]`);
                if (lastStep) {
                    lastStep.classList.remove('active');
                    lastStep.classList.add('completed');
                    lastStep.querySelector('.step-status').textContent = '✓';
                }
            }
        }
    }, 800);
}

/**
 * Reset pipeline tracker
 */
function resetPipelineTracker() {
    // Re-enable input
    elements.queryInput.disabled = false;
    elements.queryButton.disabled = false;
    elements.queryButton.querySelector('.button-text').textContent = 'Ask';
    
    // Reset pipeline steps
    const steps = document.querySelectorAll('.pipeline-step');
    steps.forEach(step => {
        step.classList.remove('active', 'completed');
        step.querySelector('.step-status').textContent = '⏳';
    });
}

/**
 * Display query results
 */
function displayResults(result) {
    // Display answer
    displayAnswer(result.answer, result.metadata);
    
    // Display sources
    displaySources(result.sources, result.retrieval_scores);
    
    // Display metrics
    displayMetrics(result.metadata);
    
    // Update drawer with retrieved chunks
    updateDrawer(result.sources, result.retrieval_scores);
    
    // Show result sections
    elements.answerSection.style.display = 'block';
    elements.sourcesSection.style.display = 'block';
    elements.metricsSection.style.display = 'block';
}

/**
 * Display the generated answer
 */
function displayAnswer(answer, metadata) {
    elements.answerContent.textContent = answer;
    
    // Add metadata chips
    elements.answerMetadata.innerHTML = `
        <span class="chip">⚡ ${metadata.timings_ms.total}ms</span>
        <span class="chip">🎯 ${metadata.chunk_count} sources</span>
        <span class="chip">💰 $${metadata.cost.total_cost.toFixed(4)}</span>
    `;
}

/**
 * Display retrieved sources
 */
function displaySources(sources, scores) {
    elements.sourceCount.textContent = `${sources.length} chunks retrieved`;
    
    elements.sourcesGrid.innerHTML = sources.map((source, index) => {
        const score = scores[index]?.similarity_score || 0;
        const scorePercent = (score * 100).toFixed(1);
        
        return `
            <div class="source-card" data-source-id="${source.id}">
                <div class="source-header">
                    <div class="source-number">${source.id}</div>
                    <div class="source-score">${scorePercent}%</div>
                </div>
                <div class="source-content">${escapeHtml(source.content)}</div>
                <div class="source-meta">
                    <span>📄 Page ${source.page}</span>
                </div>
            </div>
        `;
    }).join('');
}

/**
 * Display pipeline metrics
 */
function displayMetrics(metadata) {
    // Update metric cards
    elements.metricLatency.textContent = `${metadata.timings_ms.total}ms`;
    elements.metricTokens.textContent = metadata.tokens.total.toLocaleString();
    elements.metricCost.textContent = `$${metadata.cost.total_cost.toFixed(4)}`;
    elements.metricChunks.textContent = metadata.chunk_count;
    
    // Display latency breakdown
    displayLatencyBreakdown(metadata.timings_ms);
}

/**
 * Display latency breakdown chart
 */
function displayLatencyBreakdown(timings) {
    const stages = [
        { name: 'Query Embedding', key: 'embedding' },
        { name: 'Retrieval', key: 'retrieval' },
        { name: 'Generation', key: 'generation' },
    ];
    
    const totalTime = timings.total;
    
    const html = `
        <h4>Latency Breakdown</h4>
        ${stages.map(stage => {
            const time = timings[stage.key] || 0;
            const percentage = (time / totalTime * 100).toFixed(1);
            
            return `
                <div class="latency-bar">
                    <div class="latency-label">
                        <span class="latency-label-text">${stage.name}</span>
                        <span class="latency-label-value">${time}ms (${percentage}%)</span>
                    </div>
                    <div class="latency-bar-container">
                        <div class="latency-bar-fill" style="width: ${percentage}%"></div>
                    </div>
                </div>
            `;
        }).join('')}
    `;
    
    elements.latencyBreakdown.innerHTML = html;
}

/**
 * Update right drawer with chunk inspector
 */
function updateDrawer(sources, scores) {
    elements.drawerContent.innerHTML = sources.map((source, index) => {
        const score = scores[index]?.similarity_score || 0;
        const scorePercent = (score * 100).toFixed(1);
        
        return `
            <div class="drawer-chunk">
                <div class="drawer-chunk-header">
                    <span class="drawer-chunk-number">Chunk #${source.id}</span>
                    <span class="drawer-chunk-score">${scorePercent}% match</span>
                </div>
                <div class="drawer-chunk-content">${escapeHtml(source.content)}</div>
                <div class="drawer-chunk-meta">
                    📄 Page ${source.page}
                </div>
            </div>
        `;
    }).join('');
}

/**
 * Show error message
 */
function showError(message) {
    elements.answerSection.style.display = 'block';
    elements.answerContent.innerHTML = `
        <div style="color: var(--accent-error); padding: var(--spacing-lg); background: rgba(239, 68, 68, 0.1); border-radius: var(--radius-md);">
            <strong>Error:</strong> ${escapeHtml(message)}
        </div>
    `;
}

// ===== Event Listeners =====

/**
 * Handle query button click
 */
elements.queryButton.addEventListener('click', () => {
    const question = elements.queryInput.value.trim();
    if (question) {
        submitQuery(question);
    }
});

/**
 * Handle Enter key in query input
 */
elements.queryInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        const question = elements.queryInput.value.trim();
        if (question) {
            submitQuery(question);
        }
    }
});

/**
 * Handle sample question clicks
 */
document.querySelectorAll('.sample-question-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        const question = btn.getAttribute('data-question');
        elements.queryInput.value = question;
        submitQuery(question);
    });
});

/**
 * Handle drawer toggle (for future collapsing functionality)
 */
elements.drawerToggle.addEventListener('click', () => {
    // Future: implement drawer collapse
    console.log('Drawer toggle clicked');
});

// ===== Utility Functions =====

/**
 * Escape HTML to prevent XSS
 */
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

/**
 * Format number with commas
 */
function formatNumber(num) {
    return num.toLocaleString();
}

// ===== Initialization =====

/**
 * Initialize the application
 */
async function init() {
    console.log('Initializing RAGScope...');
    
    // Disable UI until ready
    elements.queryInput.disabled = true;
    elements.queryButton.disabled = true;
    
    // Check health every 2 seconds until ready
    const healthCheckInterval = setInterval(async () => {
        const isReady = await checkHealth();
        
        if (isReady) {
            clearInterval(healthCheckInterval);
            console.log('RAGScope ready!');
        }
    }, 2000);
    
    // Initial health check
    await checkHealth();
}

// Start the application
init();
