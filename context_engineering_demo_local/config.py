"""
Configuration Management using Pydantic Settings
Centralized configuration with validation and type safety
"""

from pydantic_settings import BaseSettings
from pydantic import Field, validator
from typing import Optional, Literal
import os


class AppSettings(BaseSettings):
    """Application configuration with environment variable support"""
    
    # API Settings
    api_host: str = Field(default="localhost", description="API host address")
    api_port: int = Field(default=8000, description="API port number")
    streamlit_port: int = Field(default=8501, description="Streamlit UI port")
    
    # FAISS Vector Store
    faiss_index_dir: str = Field(default="./faiss_db", description="FAISS index directory")
    embed_model: str = Field(
        default="sentence-transformers/all-MiniLM-L6-v2",
        description="Sentence transformer model name"
    )
    
    # Search Configuration
    default_top_k: int = Field(default=6, ge=1, le=20, description="Default number of results")
    max_top_k: int = Field(default=12, ge=1, le=50, description="Maximum allowed results")
    similarity_threshold: float = Field(default=0.75, ge=0.0, le=1.0, description="Minimum similarity score")
    
    # Timeouts (seconds)
    query_timeout: int = Field(default=120, ge=10, le=300, description="Query processing timeout")
    index_timeout: int = Field(default=180, ge=30, le=600, description="Index building timeout")
    arxiv_search_timeout: int = Field(default=30, ge=10, le=120, description="arXiv API timeout")
    web_scrape_timeout: int = Field(default=20, ge=5, le=60, description="Web scraping timeout")
    
    # LLM Configuration
    disable_llm_synthesis: bool = Field(default=False, description="Use text-based synthesis only")
    ollama_base_url: str = Field(default="http://localhost:11434", description="Ollama API URL")
    ollama_model: str = Field(default="llama3.2", description="Ollama model name")
    openai_api_key: Optional[str] = Field(default=None, description="OpenAI API key")
    
    # Web Fallback
    enable_web_fallback: bool = Field(default=True, description="Enable web scraping fallback")
    firecrawl_api_key: Optional[str] = Field(default=None, description="Firecrawl API key")
    scrapingbee_api_key: Optional[str] = Field(default=None, description="ScrapingBee API key")
    
    # arXiv Configuration
    arxiv_max_results: int = Field(default=5, ge=1, le=20, description="Max arXiv papers to fetch")
    arxiv_auto_index_ttl: int = Field(default=7, ge=1, le=30, description="Days to keep auto-indexed arXiv papers")
    
    # Memory Configuration
    memory_backend: Literal["jsonl", "zep"] = Field(default="jsonl", description="Memory storage backend")
    zep_api_url: Optional[str] = Field(default=None, description="Zep API URL")
    zep_api_key: Optional[str] = Field(default=None, description="Zep API key")
    
    # Logging
    log_level: str = Field(default="INFO", description="Logging level")
    log_file: str = Field(default="app.log", description="Log file path")
    
    # Data Directories
    docs_dir: str = Field(default="data/docs", description="Documents directory")
    stubs_dir: str = Field(default="data/stubs", description="Stub data directory")
    
    # Feature Flags
    enable_realtime_arxiv: bool = Field(default=True, description="Enable real-time arXiv search")
    enable_query_cache: bool = Field(default=True, description="Enable query result caching")
    enable_analytics: bool = Field(default=True, description="Enable analytics tracking")
    
    @validator("api_port", "streamlit_port")
    def validate_port(cls, v):
        if not (1024 <= v <= 65535):
            raise ValueError("Port must be between 1024 and 65535")
        return v
    
    @validator("log_level")
    def validate_log_level(cls, v):
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in valid_levels:
            raise ValueError(f"Log level must be one of {valid_levels}")
        return v.upper()
    
    @property
    def api_url(self) -> str:
        """Construct full API URL"""
        return f"http://{self.api_host}:{self.api_port}"
    
    @property
    def streamlit_url(self) -> str:
        """Construct full Streamlit URL"""
        return f"http://{self.api_host}:{self.streamlit_port}"
    
    def has_openai(self) -> bool:
        """Check if OpenAI is configured"""
        return bool(self.openai_api_key and self.openai_api_key.startswith("sk-"))
    
    def has_ollama(self) -> bool:
        """Check if Ollama URL is set"""
        return bool(self.ollama_base_url)
    
    def has_firecrawl(self) -> bool:
        """Check if Firecrawl is configured"""
        return bool(self.firecrawl_api_key)
    
    def has_zep(self) -> bool:
        """Check if Zep memory is configured"""
        return bool(self.zep_api_url and self.zep_api_key)
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = AppSettings()


def get_settings() -> AppSettings:
    """Get application settings singleton"""
    return settings


def reload_settings():
    """Reload settings from environment"""
    global settings
    settings = AppSettings()
    return settings


if __name__ == "__main__":
    # Print current configuration
    print("=" * 60)
    print("  APPLICATION CONFIGURATION")
    print("=" * 60)
    print()
    
    s = get_settings()
    
    print(f"🌐 API Configuration:")
    print(f"   URL: {s.api_url}")
    print(f"   Streamlit: {s.streamlit_url}")
    print()
    
    print(f"🔍 Search Settings:")
    print(f"   Default Results: {s.default_top_k}")
    print(f"   Max Results: {s.max_top_k}")
    print(f"   Similarity Threshold: {s.similarity_threshold}")
    print()
    
    print(f"⏱️  Timeouts:")
    print(f"   Query: {s.query_timeout}s")
    print(f"   Index: {s.index_timeout}s")
    print(f"   arXiv: {s.arxiv_search_timeout}s")
    print()
    
    print(f"🤖 LLM Configuration:")
    print(f"   OpenAI: {'✅ Configured' if s.has_openai() else '❌ Not configured'}")
    print(f"   Ollama: {'✅ Configured' if s.has_ollama() else '❌ Not configured'}")
    print(f"   Text Synthesis: ✅ Always available")
    print()
    
    print(f"🌐 Web Scraping:")
    print(f"   Enabled: {'✅ Yes' if s.enable_web_fallback else '❌ No'}")
    print(f"   Firecrawl: {'✅ Configured' if s.has_firecrawl() else '❌ Not configured'}")
    print()
    
    print(f"💾 Memory Backend: {s.memory_backend.upper()}")
    print(f"   Zep: {'✅ Configured' if s.has_zep() else '❌ Using JSONL'}")
    print()
    
    print(f"📊 Feature Flags:")
    print(f"   Real-time arXiv: {'✅' if s.enable_realtime_arxiv else '❌'}")
    print(f"   Query Cache: {'✅' if s.enable_query_cache else '❌'}")
    print(f"   Analytics: {'✅' if s.enable_analytics else '❌'}")
    print()
    
    print("=" * 60)
