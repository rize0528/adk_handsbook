# ADK Best Practices Guide

> Development best practices compiled from Google ADK sample library

## 📑 Table of Contents

1. [Coding Standards](./01-coding-standards.md)
2. [Performance Optimization](./02-performance.md)
3. [Security Considerations](./03-security.md)

---

## 🎯 Best Practices Overview

### Core Principles

#### 🏗️ Architecture Design Principles
- **Single Responsibility**: Each Agent focuses on a specific domain
- **Loose Coupling**: Minimize dependencies between components
- **High Cohesion**: Related functionality organized together
- **Scalability**: Support horizontal and vertical scaling

#### 🔧 Development Practices
- **Test-Driven**: Write tests before implementation
- **Incremental Development**: Build progressively from simple to complex
- **Documentation**: Complete code and API documentation
- **Version Control**: Semantic version management

#### 🛡️ Security Practices
- **Principle of Least Privilege**: Grant only necessary permissions
- **Data Protection**: Encrypt sensitive information in storage
- **Input Validation**: Strictly validate all inputs
- **Audit Logging**: Record critical operations

---

## 📊 Architecture Pattern Recommendations

### Choose Architecture by Complexity

| Complexity | Recommended Architecture | Use Cases | Examples |
|-----------|-------------------------|-----------|----------|
| **Simple** | Single Agent | Single function, linear process | RAG, Image Scoring |
| **Medium** | Multi-tool Agent | Multi-function integration, conditional branching | Customer Service |
| **Complex** | Multi-Agent System | Complex workflows, specialized division of labor | Data Science |
| **Enterprise** | Microservices Architecture | Large-scale applications, high availability | Gemini Fullstack |

### Modular Design Recommendations

```python
# Recommended project structure
my_agent/
├── core/                   # Core functionality
│   ├── __init__.py
│   ├── agent.py           # Main Agent class
│   ├── models.py          # Data models
│   └── exceptions.py      # Custom exceptions
├── tools/                 # Tool modules
│   ├── __init__.py
│   ├── base.py           # Tool base class
│   ├── search.py         # Search tools
│   └── database.py       # Database tools
├── services/              # External services
│   ├── __init__.py
│   ├── google_cloud.py   # Google Cloud services
│   └── third_party.py    # Third-party APIs
├── utils/                 # Common utilities
│   ├── __init__.py
│   ├── config.py         # Configuration management
│   ├── logging.py        # Logging utilities
│   └── validation.py     # Validation utilities
├── tests/                 # Test files
│   ├── unit/
│   ├── integration/
│   └── e2e/
├── deployment/            # Deployment related
│   ├── docker/
│   ├── kubernetes/
│   └── terraform/
├── docs/                  # Documentation
├── requirements.txt       # Dependencies
├── pyproject.toml        # Project configuration
└── README.md             # Documentation
```

---

## 🔍 Code Quality

### Coding Standards

#### Python Style Guide
```python
# Follow PEP 8 standards
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum

class AgentStatus(Enum):
    """Agent status enumeration"""
    IDLE = "idle"
    PROCESSING = "processing"
    ERROR = "error"

@dataclass
class AgentConfig:
    """Agent configuration class"""
    name: str
    model_name: str = "gemini-pro"
    temperature: float = 0.1
    max_tokens: int = 1024
    
    def __post_init__(self):
        """Post-initialization validation"""
        if not 0 <= self.temperature <= 1:
            raise ValueError("Temperature must be between 0 and 1")

class BaseAgent:
    """Agent base class"""
    
    def __init__(self, config: AgentConfig):
        self.config = config
        self.status = AgentStatus.IDLE
        self._initialize_components()
    
    def _initialize_components(self) -> None:
        """Initialize components (private method)"""
        pass
    
    def process_request(self, request: str) -> Dict[str, Any]:
        """Process request (public method)"""
        try:
            self.status = AgentStatus.PROCESSING
            result = self._handle_request(request)
            self.status = AgentStatus.IDLE
            return result
        except Exception as e:
            self.status = AgentStatus.ERROR
            raise
    
    def _handle_request(self, request: str) -> Dict[str, Any]:
        """Specific processing logic (subclass implementation)"""
        raise NotImplementedError
```

#### Docstring Standards
```python
def retrieve_documents(self, query: str, top_k: int = 5, 
                      filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    """Retrieve relevant documents
    
    Args:
        query: Retrieval query string
        top_k: Number of documents to return, defaults to 5
        filters: Optional filter conditions, format {"field": "value"}
        
    Returns:
        List of dictionaries containing document content and metadata
        
    Raises:
        ValueError: When top_k is less than 1
        ConnectionError: When vector database connection fails
        
    Example:
        >>> agent = RAGAgent()
        >>> docs = agent.retrieve_documents("machine learning", top_k=3)
        >>> len(docs)
        3
    """
    if top_k < 1:
        raise ValueError("top_k must be at least 1")
    
    # Implementation logic...
```

### Error Handling

#### Custom Exceptions
```python
# exceptions.py
class ADKError(Exception):
    """ADK base exception class"""
    pass

class ConfigurationError(ADKError):
    """Configuration error"""
    pass

class ModelError(ADKError):
    """Model-related error"""
    pass

class ToolError(ADKError):
    """Tool execution error"""
    pass

class ValidationError(ADKError):
    """Input validation error"""
    pass
```

#### Error Handling Patterns
```python
import logging
from typing import Optional
from contextlib import contextmanager

logger = logging.getLogger(__name__)

@contextmanager
def error_handler(operation: str):
    """Error handling context manager"""
    try:
        logger.info(f"Starting execution: {operation}")
        yield
        logger.info(f"Successfully completed: {operation}")
    except Exception as e:
        logger.error(f"Execution failed: {operation}, error: {str(e)}")
        raise

class RobustAgent(BaseAgent):
    """Agent with robust error handling"""
    
    def process_request(self, request: str) -> Dict[str, Any]:
        """Request processing with error handling"""
        with error_handler("Processing user request"):
            # Input validation
            self._validate_input(request)
            
            # Execute processing
            return self._safe_handle_request(request)
    
    def _validate_input(self, request: str) -> None:
        """Validate input"""
        if not request or not request.strip():
            raise ValidationError("Request cannot be empty")
        
        if len(request) > 10000:
            raise ValidationError("Request length cannot exceed 10000 characters")
    
    def _safe_handle_request(self, request: str) -> Dict[str, Any]:
        """Safe request handling"""
        try:
            return self._handle_request(request)
        except ModelError as e:
            # Special handling for model errors
            logger.warning(f"Model error, using fallback strategy: {e}")
            return self._fallback_response(request)
        except ToolError as e:
            # Special handling for tool errors
            logger.warning(f"Tool error, skipping tool: {e}")
            return self._handle_without_tools(request)
    
    def _fallback_response(self, request: str) -> Dict[str, Any]:
        """Fallback response strategy"""
        return {
            "answer": "Sorry, the system is temporarily unable to process your request. Please try again later.",
            "status": "fallback",
            "request": request
        }
```

---

## ⚡ Performance Optimization Strategies

### Basic Optimization Principles

#### 1. Caching Strategy
```python
from functools import lru_cache
import redis
import pickle
from typing import Any

class CacheManager:
    """Cache manager"""
    
    def __init__(self, redis_url: Optional[str] = None):
        if redis_url:
            self.redis_client = redis.from_url(redis_url)
        else:
            self.redis_client = None
    
    @lru_cache(maxsize=100)
    def memory_cache(self, key: str) -> Any:
        """Memory cache (suitable for small data)"""
        pass
    
    def redis_cache(self, key: str, value: Any, ttl: int = 3600) -> None:
        """Redis cache (suitable for large data or cross-process sharing)"""
        if self.redis_client:
            self.redis_client.setex(
                key, 
                ttl, 
                pickle.dumps(value)
            )
    
    def get_from_redis(self, key: str) -> Optional[Any]:
        """Get cache from Redis"""
        if self.redis_client:
            data = self.redis_client.get(key)
            if data:
                return pickle.loads(data)
        return None
```

#### 2. Batch Processing
```python
import asyncio
from typing import List, Callable

class BatchProcessor:
    """Batch processor"""
    
    def __init__(self, batch_size: int = 10, max_wait_time: float = 1.0):
        self.batch_size = batch_size
        self.max_wait_time = max_wait_time
        self.pending_requests = []
        self.processing = False
    
    async def add_request(self, request: Any, callback: Callable) -> None:
        """Add request to batch"""
        self.pending_requests.append((request, callback))
        
        if len(self.pending_requests) >= self.batch_size:
            await self._process_batch()
        elif not self.processing:
            # Set timer
            asyncio.create_task(self._delayed_process())
    
    async def _delayed_process(self) -> None:
        """Delayed processing (wait for more requests)"""
        await asyncio.sleep(self.max_wait_time)
        if self.pending_requests and not self.processing:
            await self._process_batch()
    
    async def _process_batch(self) -> None:
        """Process batch requests"""
        if not self.pending_requests or self.processing:
            return
        
        self.processing = True
        batch = self.pending_requests.copy()
        self.pending_requests.clear()
        
        try:
            # Batch processing logic
            results = await self._batch_process([req for req, _ in batch])
            
            # Callback handling
            for (_, callback), result in zip(batch, results):
                callback(result)
        finally:
            self.processing = False
```

#### 3. Connection Pool Management
```python
from google.cloud import aiplatform
import threading
from queue import Queue

class ModelPool:
    """Model connection pool"""
    
    def __init__(self, model_name: str, pool_size: int = 5):
        self.model_name = model_name
        self.pool = Queue(maxsize=pool_size)
        self.lock = threading.Lock()
        
        # Initialize connection pool
        for _ in range(pool_size):
            model = self._create_model()
            self.pool.put(model)
    
    def _create_model(self):
        """Create model instance"""
        return aiplatform.gapic.PredictionServiceClient()
    
    def get_model(self):
        """Get model instance"""
        return self.pool.get()
    
    def return_model(self, model):
        """Return model instance"""
        self.pool.put(model)
    
    def __enter__(self):
        return self.get_model()
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.return_model(self.get_model())
```

---

## 🔒 Security Best Practices

### Environment Variable Management

```python
# config.py
import os
from typing import Optional
from dataclasses import dataclass, field

@dataclass
class SecurityConfig:
    """Security configuration"""
    api_key: str = field(repr=False)  # Don't show in logs
    project_id: str
    service_account_path: Optional[str] = None
    encryption_key: Optional[str] = field(default=None, repr=False)
    
    @classmethod
    def from_env(cls) -> 'SecurityConfig':
        """Load configuration from environment variables"""
        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key:
            raise ConfigurationError("GOOGLE_API_KEY environment variable not set")
        
        project_id = os.getenv('GOOGLE_CLOUD_PROJECT')
        if not project_id:
            raise ConfigurationError("GOOGLE_CLOUD_PROJECT environment variable not set")
        
        return cls(
            api_key=api_key,
            project_id=project_id,
            service_account_path=os.getenv('GOOGLE_APPLICATION_CREDENTIALS'),
            encryption_key=os.getenv('ENCRYPTION_KEY')
        )
```

### Input Validation and Sanitization

```python
import re
from typing import Any, Dict
from html import escape

class InputValidator:
    """Input validator"""
    
    @staticmethod
    def sanitize_text(text: str) -> str:
        """Sanitize text input"""
        if not isinstance(text, str):
            raise ValidationError("Input must be a string")
        
        # Remove potentially malicious characters
        text = escape(text)  # HTML escaping
        text = re.sub(r'[<>"\']', '', text)  # Remove dangerous characters
        text = text.strip()  # Remove leading/trailing whitespace
        
        return text
    
    @staticmethod
    def validate_query(query: str) -> str:
        """Validate query string"""
        query = InputValidator.sanitize_text(query)
        
        if len(query) == 0:
            raise ValidationError("Query cannot be empty")
        
        if len(query) > 1000:
            raise ValidationError("Query length cannot exceed 1000 characters")
        
        # Check for SQL injection patterns
        sql_patterns = [
            r'\b(DROP|DELETE|UPDATE|INSERT|ALTER)\b',
            r'[;\'"]\s*(DROP|DELETE|UPDATE|INSERT|ALTER)',
            r'UNION\s+SELECT',
            r'--\s*$'
        ]
        
        for pattern in sql_patterns:
            if re.search(pattern, query, re.IGNORECASE):
                raise ValidationError("Query contains potentially malicious content")
        
        return query
    
    @staticmethod
    def validate_config(config: Dict[str, Any]) -> Dict[str, Any]:
        """Validate configuration parameters"""
        validated = {}
        
        # Validate numeric ranges
        if 'temperature' in config:
            temp = float(config['temperature'])
            if not 0 <= temp <= 1:
                raise ValidationError("temperature must be between 0-1")
            validated['temperature'] = temp
        
        if 'max_tokens' in config:
            max_tokens = int(config['max_tokens'])
            if not 1 <= max_tokens <= 8192:
                raise ValidationError("max_tokens must be between 1-8192")
            validated['max_tokens'] = max_tokens
        
        return validated
```

### Permission Management

```python
from enum import Enum
from functools import wraps
from typing import Set, Callable

class Permission(Enum):
    """Permission enumeration"""
    READ_DOCUMENTS = "read_documents"
    WRITE_DOCUMENTS = "write_documents"
    ADMIN_ACCESS = "admin_access"
    API_ACCESS = "api_access"

class User:
    """User class"""
    
    def __init__(self, user_id: str, permissions: Set[Permission]):
        self.user_id = user_id
        self.permissions = permissions
    
    def has_permission(self, permission: Permission) -> bool:
        """Check if user has specific permission"""
        return permission in self.permissions

def require_permission(permission: Permission):
    """Permission check decorator"""
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(self, user: User, *args, **kwargs):
            if not user.has_permission(permission):
                raise PermissionError(f"User {user.user_id} does not have {permission.value} permission")
            return func(self, user, *args, **kwargs)
        return wrapper
    return decorator

class SecureAgent(BaseAgent):
    """Secure Agent implementation"""
    
    @require_permission(Permission.READ_DOCUMENTS)
    def retrieve_documents(self, user: User, query: str) -> List[Dict[str, Any]]:
        """Document retrieval requiring read permission"""
        validated_query = InputValidator.validate_query(query)
        return super().retrieve_documents(validated_query)
    
    @require_permission(Permission.WRITE_DOCUMENTS)
    def add_documents(self, user: User, documents: List[Dict[str, Any]]) -> None:
        """Document addition requiring write permission"""
        # Validate document content
        for doc in documents:
            if 'content' not in doc:
                raise ValidationError("Document must contain content field")
            doc['content'] = InputValidator.sanitize_text(doc['content'])
        
        super().add_documents(documents)
```

---

## 📋 Testing Strategy

### Testing Pyramid

```python
# tests/unit/test_agent.py
import unittest
from unittest.mock import Mock, patch
from my_agent.core.agent import RAGAgent

class TestRAGAgent(unittest.TestCase):
    """RAG Agent unit tests"""
    
    def setUp(self):
        """Setup before tests"""
        self.agent = RAGAgent("test_collection")
    
    def test_input_validation(self):
        """Test input validation"""
        with self.assertRaises(ValidationError):
            self.agent.handle_request("")
        
        with self.assertRaises(ValidationError):
            self.agent.handle_request("x" * 10001)
    
    @patch('my_agent.core.agent.Model')
    def test_generate_response(self, mock_model):
        """Test response generation"""
        mock_model.generate.return_value.text = "Test response"
        
        result = self.agent.generate_response("Test query", "Test context")
        
        self.assertEqual(result, "Test response")
        mock_model.generate.assert_called_once()

# tests/integration/test_rag_workflow.py
import pytest
from my_agent.core.agent import RAGAgent

class TestRAGWorkflow:
    """RAG workflow integration tests"""
    
    @pytest.fixture
    def agent(self):
        """Create test Agent"""
        agent = RAGAgent("integration_test")
        # Add test documents
        test_docs = [
            {"content": "Machine learning is a branch of artificial intelligence", "metadata": {"topic": "AI"}}
        ]
        agent.add_documents(test_docs)
        return agent
    
    def test_end_to_end_workflow(self, agent):
        """End-to-end workflow test"""
        query = "What is machine learning?"
        result = agent.handle_request(query)
        
        assert "answer" in result
        assert "sources" in result
        assert len(result["sources"]) > 0
        assert "machine learning" in result["answer"]

# tests/e2e/test_api.py
import requests
import pytest

class TestAPIEndpoints:
    """API end-to-end tests"""
    
    @pytest.fixture
    def api_base_url(self):
        return "http://localhost:8080"
    
    def test_query_endpoint(self, api_base_url):
        """Test query endpoint"""
        response = requests.post(
            f"{api_base_url}/query",
            json={"query": "Test query"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "answer" in data
        assert "sources" in data
```

### Performance Testing

```python
# tests/performance/test_load.py
import time
import threading
from concurrent.futures import ThreadPoolExecutor
import statistics

class PerformanceTest:
    """Performance test class"""
    
    def __init__(self, agent):
        self.agent = agent
        self.results = []
    
    def single_request_test(self, query: str) -> float:
        """Single request performance test"""
        start_time = time.time()
        self.agent.handle_request(query)
        end_time = time.time()
        return end_time - start_time
    
    def concurrent_request_test(self, queries: list, max_workers: int = 10):
        """Concurrent request test"""
        response_times = []
        
        def make_request(query):
            return self.single_request_test(query)
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(make_request, query) for query in queries]
            response_times = [future.result() for future in futures]
        
        return {
            "mean_response_time": statistics.mean(response_times),
            "median_response_time": statistics.median(response_times),
            "max_response_time": max(response_times),
            "min_response_time": min(response_times),
            "total_requests": len(queries)
        }
```

---

## 📊 Monitoring and Observability

### Logging

```python
# utils/logging.py
import logging
import json
from datetime import datetime
from typing import Any, Dict

class StructuredLogger:
    """Structured logger"""
    
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
        self._setup_logger()
    
    def _setup_logger(self):
        """Setup log format"""
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
        self.logger.setLevel(logging.INFO)
    
    def log_request(self, user_id: str, query: str, response_time: float):
        """Log request"""
        log_data = {
            "event_type": "request",
            "user_id": user_id,
            "query": query[:100],  # Only log first 100 characters
            "response_time": response_time,
            "timestamp": datetime.now().isoformat()
        }
        self.logger.info(json.dumps(log_data, ensure_ascii=False))
    
    def log_error(self, error: Exception, context: Dict[str, Any]):
        """Log error"""
        log_data = {
            "event_type": "error",
            "error_type": type(error).__name__,
            "error_message": str(error),
            "context": context,
            "timestamp": datetime.now().isoformat()
        }
        self.logger.error(json.dumps(log_data, ensure_ascii=False))
```

### Performance Metrics

```python
# utils/metrics.py
import time
from functools import wraps
from typing import Dict, Any
from collections import defaultdict, deque

class MetricsCollector:
    """Performance metrics collector"""
    
    def __init__(self):
        self.request_counts = defaultdict(int)
        self.response_times = defaultdict(deque)
        self.error_counts = defaultdict(int)
    
    def record_request(self, endpoint: str, response_time: float, success: bool):
        """Record request metrics"""
        self.request_counts[endpoint] += 1
        self.response_times[endpoint].append(response_time)
        
        # Keep only recent 1000 records
        if len(self.response_times[endpoint]) > 1000:
            self.response_times[endpoint].popleft()
        
        if not success:
            self.error_counts[endpoint] += 1
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get metrics summary"""
        metrics = {}
        
        for endpoint in self.request_counts:
            response_times = list(self.response_times[endpoint])
            
            if response_times:
                metrics[endpoint] = {
                    "total_requests": self.request_counts[endpoint],
                    "error_count": self.error_counts[endpoint],
                    "error_rate": self.error_counts[endpoint] / self.request_counts[endpoint],
                    "avg_response_time": sum(response_times) / len(response_times),
                    "p95_response_time": sorted(response_times)[int(len(response_times) * 0.95)],
                    "p99_response_time": sorted(response_times)[int(len(response_times) * 0.99)]
                }
        
        return metrics

# Global metrics collector
metrics_collector = MetricsCollector()

def monitor_performance(endpoint: str):
    """Performance monitoring decorator"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            success = True
            
            try:
                result = func(*args, **kwargs)
                return result
            except Exception as e:
                success = False
                raise
            finally:
                response_time = time.time() - start_time
                metrics_collector.record_request(endpoint, response_time, success)
        
        return wrapper
    return decorator
```

---

## 🔗 Related Resources

- **[Detailed Coding Standards](./01-coding-standards.md)**
- **[Performance Optimization Guide](./02-performance.md)**
- **[Security Practices Manual](./03-security.md)**
- **[Deployment Best Practices](../05-deployment/README.md)**

---

## 💡 Summary Recommendations

1. **Start Simple**: Implement basic functionality first, then gradually optimize
2. **Prioritize Testing**: Comprehensive test coverage is the foundation of quality assurance
3. **Security First**: Consider security from the design phase
4. **Continuous Monitoring**: Production environments must have comprehensive monitoring systems
5. **Documentation**: Good documentation is key to project success

Following these best practices will help you build high-quality, maintainable ADK applications.