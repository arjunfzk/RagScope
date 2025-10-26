"""
Utility functions for RAGScope.

Provides helper functions for timing, logging, cost tracking, and formatting.
"""

import time
import tiktoken
from typing import Dict, Any, List
from datetime import datetime


class Timer:
    """
    Context manager for timing code execution.
    
    Usage:
        with Timer() as t:
            # code to time
        print(f"Execution took {t.elapsed_ms}ms")
    """
    
    def __init__(self):
        self.start_time = None
        self.end_time = None
        self.elapsed_ms = None
    
    def __enter__(self):
        self.start_time = time.time()
        return self
    
    def __exit__(self, *args):
        self.end_time = time.time()
        self.elapsed_ms = int((self.end_time - self.start_time) * 1000)


class CostTracker:
    """
    Track token usage and calculate costs for OpenAI API calls.
    
    Pricing as of 2024 (per 1M tokens):
    - gpt-4o: $2.50 input, $10.00 output
    - gpt-4o-mini: $0.15 input, $0.60 output
    - text-embedding-3-small: $0.02
    - text-embedding-3-large: $0.13
    """
    
    # Pricing per 1M tokens (in USD)
    PRICING = {
        "gpt-4o": {"input": 2.50, "output": 10.00},
        "gpt-4o-mini": {"input": 0.15, "output": 0.60},
        "gpt-3.5-turbo": {"input": 0.50, "output": 1.50},
        "text-embedding-3-small": {"embedding": 0.02},
        "text-embedding-3-large": {"embedding": 0.13},
    }
    
    def __init__(self):
        self.operations = []
        self.total_cost = 0.0
    
    def add_operation(
        self,
        operation_type: str,
        model: str,
        input_tokens: int = 0,
        output_tokens: int = 0,
    ):
        """
        Record an API operation and calculate its cost.
        
        Args:
            operation_type: Type of operation (e.g., "embedding", "generation")
            model: Model name used
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens
        """
        if model not in self.PRICING:
            print(f"Warning: Unknown model {model}, cost will be estimated")
            cost = 0.0
        else:
            pricing = self.PRICING[model]
            
            if "embedding" in pricing:
                # Embedding models charge per input token
                cost = (input_tokens / 1_000_000) * pricing["embedding"]
            else:
                # Generation models charge separately for input/output
                cost = (
                    (input_tokens / 1_000_000) * pricing["input"] +
                    (output_tokens / 1_000_000) * pricing["output"]
                )
        
        self.operations.append({
            "type": operation_type,
            "model": model,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "cost": cost,
            "timestamp": datetime.now().isoformat(),
        })
        
        self.total_cost += cost
    
    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of all tracked operations."""
        return {
            "operations": self.operations,
            "total_cost": round(self.total_cost, 6),
            "total_operations": len(self.operations),
        }


def count_tokens(text: str, model: str = "gpt-4o-mini") -> int:
    """
    Count the number of tokens in a text string.
    
    Args:
        text: Text to count tokens for
        model: Model name (for tokenizer selection)
    
    Returns:
        Number of tokens
    """
    try:
        encoding = tiktoken.encoding_for_model(model)
    except KeyError:
        # Default to cl100k_base for unknown models (GPT-4, GPT-3.5)
        encoding = tiktoken.get_encoding("cl100k_base")
    
    return len(encoding.encode(text))


def format_source_documents(docs: List[Any]) -> List[Dict[str, Any]]:
    """
    Format LangChain Document objects for API response.
    
    Args:
        docs: List of LangChain Document objects
    
    Returns:
        List of formatted source dictionaries
    """
    formatted = []
    for i, doc in enumerate(docs):
        formatted.append({
            "id": i + 1,
            "content": doc.page_content,
            "metadata": doc.metadata,
            "page": doc.metadata.get("page", "unknown"),
            "source": doc.metadata.get("source", "unknown"),
        })
    return formatted


def log_pipeline_step(step_name: str, details: str = ""):
    """
    Log a pipeline step with timestamp.
    
    Args:
        step_name: Name of the pipeline step
        details: Additional details about the step
    """
    timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
    message = f"[{timestamp}] {step_name}"
    if details:
        message += f" - {details}"
    print(message)

