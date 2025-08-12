"""
Directory Analytics Agent

一個基於 Google ADK 的智能目錄分析代理
"""

__version__ = "1.0.0"
__author__ = "Directory Analytics Team"
__description__ = "智能目錄分析代理，使用 LiteLLM + Ollama 進行 AI 推理"

from .directory_analytics_agent import DirectoryAnalyticsAgent, DirectoryAnalyticsConfig
from .llm_client import LiteLLMClient
from .mcp_client import MCPFileSystemClient
from .file_analyzer import FileAnalyzer
from .visualization import ChartGenerator

__all__ = [
    "DirectoryAnalyticsAgent",
    "DirectoryAnalyticsConfig", 
    "LiteLLMClient",
    "MCPFileSystemClient",
    "FileAnalyzer",
    "ChartGenerator"
]