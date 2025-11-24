"""
Custom Exception Classes for Better Error Handling
Provides specific exception types for different error scenarios
"""


class ContextEngineeringError(Exception):
    """Base exception for all application errors"""
    pass


# Query Processing Errors
class QueryError(ContextEngineeringError):
    """Base exception for query-related errors"""
    pass


class QueryValidationError(QueryError):
    """Query validation failed (empty, too long, etc.)"""
    pass


class QueryTimeoutError(QueryError):
    """Query processing exceeded timeout"""
    pass


class QueryEmbeddingError(QueryError):
    """Failed to generate query embedding"""
    pass


# Index Errors
class IndexError(ContextEngineeringError):
    """Base exception for index-related errors"""
    pass


class IndexNotFoundError(IndexError):
    """FAISS index file not found"""
    pass


class IndexBuildError(IndexError):
    """Failed to build index"""
    pass


class IndexCorruptedError(IndexError):
    """Index file is corrupted or invalid"""
    pass


class IndexEmptyError(IndexError):
    """Index has no vectors"""
    pass


# Vector Store Errors
class VectorStoreError(ContextEngineeringError):
    """Base exception for vector store operations"""
    pass


class VectorSearchError(VectorStoreError):
    """Vector similarity search failed"""
    pass


class VectorUpsertError(VectorStoreError):
    """Failed to insert/update vectors"""
    pass


class MetadataError(VectorStoreError):
    """Metadata operation failed"""
    pass


# LLM and Synthesis Errors
class SynthesisError(ContextEngineeringError):
    """Base exception for answer synthesis"""
    pass


class LLMError(SynthesisError):
    """LLM API call failed"""
    pass


class LLMTimeoutError(LLMError):
    """LLM response exceeded timeout"""
    pass


class LLMRateLimitError(LLMError):
    """LLM API rate limit exceeded"""
    pass


class NoLLMAvailableError(SynthesisError):
    """No LLM service is available"""
    pass


# Data Ingestion Errors
class IngestionError(ContextEngineeringError):
    """Base exception for data ingestion"""
    pass


class DocumentReadError(IngestionError):
    """Failed to read document file"""
    pass


class DocumentParseError(IngestionError):
    """Failed to parse document content"""
    pass


class WebScrapingError(IngestionError):
    """Web scraping failed"""
    pass


class ArxivError(IngestionError):
    """arXiv API error"""
    pass


class ArxivTimeoutError(ArxivError):
    """arXiv search exceeded timeout"""
    pass


# Memory Errors
class MemoryError(ContextEngineeringError):
    """Base exception for memory operations"""
    pass


class MemoryStorageError(MemoryError):
    """Failed to store conversation memory"""
    pass


class MemoryRetrievalError(MemoryError):
    """Failed to retrieve conversation history"""
    pass


class ZepConnectionError(MemoryError):
    """Cannot connect to Zep server"""
    pass


# Configuration Errors
class ConfigurationError(ContextEngineeringError):
    """Configuration validation or loading failed"""
    pass


class MissingAPIKeyError(ConfigurationError):
    """Required API key not found"""
    pass


class InvalidConfigError(ConfigurationError):
    """Configuration value is invalid"""
    pass


# API Errors
class APIError(ContextEngineeringError):
    """Base exception for API-related errors"""
    pass


class APIConnectionError(APIError):
    """Cannot connect to API endpoint"""
    pass


class APIAuthenticationError(APIError):
    """API authentication failed"""
    pass


class APIRateLimitError(APIError):
    """API rate limit exceeded"""
    pass


# Agent Errors
class AgentError(ContextEngineeringError):
    """Base exception for AI agent operations"""
    pass


class FilterAgentError(AgentError):
    """Filter agent failed to process context"""
    pass


class SynthAgentError(AgentError):
    """Synthesis agent failed to generate answer"""
    pass


# Validation Errors
class ValidationError(ContextEngineeringError):
    """Data validation failed"""
    pass


class ChunkValidationError(ValidationError):
    """Document chunk validation failed"""
    pass


class SourceValidationError(ValidationError):
    """Source metadata validation failed"""
    pass


# Helper function to create error with context
def create_error(error_class, message: str, **context):
    """
    Create error with additional context
    
    Args:
        error_class: Exception class to instantiate
        message: Error message
        **context: Additional context (query, source, etc.)
    
    Returns:
        Exception instance with context
    """
    error = error_class(message)
    for key, value in context.items():
        setattr(error, key, value)
    return error


# Error handler decorator
def handle_errors(error_map: dict = None):
    """
    Decorator to handle specific errors and convert them
    
    Usage:
        @handle_errors({
            FileNotFoundError: IndexNotFoundError,
            ValueError: QueryValidationError
        })
        def my_function():
            pass
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                if error_map:
                    for source_error, target_error in error_map.items():
                        if isinstance(e, source_error):
                            raise target_error(str(e)) from e
                raise
        return wrapper
    return decorator


if __name__ == "__main__":
    # Example usage
    print("Custom Exception Classes:")
    print()
    
    exceptions = [
        (QueryError, "Query-related errors"),
        (IndexError, "Index operations"),
        (SynthesisError, "Answer generation"),
        (IngestionError, "Data loading"),
        (MemoryError, "Conversation memory"),
        (ConfigurationError, "Settings and config"),
        (APIError, "External API calls"),
        (AgentError, "AI agent operations"),
    ]
    
    for exc_class, description in exceptions:
        print(f"✓ {exc_class.__name__:25s} - {description}")
    
    print()
    print("Example:")
    try:
        raise create_error(
            QueryTimeoutError,
            "Query exceeded 120s timeout",
            query="What is machine learning?",
            timeout=120,
            elapsed=125
        )
    except QueryTimeoutError as e:
        print(f"Error: {e}")
        print(f"Query: {e.query}")
        print(f"Timeout: {e.timeout}s")
        print(f"Elapsed: {e.elapsed}s")
