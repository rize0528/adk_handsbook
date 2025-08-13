# ADK Python Programming Practical Guide

> Real-world programming knowledge based on analysis of Google ADK sample library source code

## 📑 Table of Contents

1. [Core Architecture Patterns](#-core-architecture-patterns)
2. [Project Structure & Configuration](#-project-structure--configuration)
3. [Agent Implementation Patterns](#-agent-implementation-patterns)
4. [Tool Development Practice](#-tool-development-practice)
5. [Prompt Engineering Techniques](#-prompt-engineering-techniques)
6. [Callback Mechanism Implementation](#-callback-mechanism-implementation)
7. [State Management Patterns](#-state-management-patterns)
8. [Error Handling Strategies](#-error-handling-strategies)
9. [Testing & Evaluation](#-testing--evaluation)
10. [Deployment Implementation](#-deployment-implementation)

---

## 🏗️ Core Architecture Patterns

### Basic Agent Structure

Every ADK Agent follows this core pattern:

```python
from google.adk.agents import Agent
from google.adk.tools import ToolContext

# Basic single Agent
root_agent = Agent(
    model="gemini-2.5-flash",              # or "gemini-2.0-flash-001"
    name="agent_name",                     # Agent identifier
    description="Agent description",       # Description for routing
    instruction="Detailed system prompt",  # Detailed system prompt
    global_instruction="Universal context", # Global instruction
    tools=[list_of_tools],                 # Tool list
    sub_agents=[list_of_sub_agents],       # Sub-agent list
    
    # Callback function configuration
    before_agent_callback=callback_function,
    after_agent_callback=callback_function,
    before_tool_callback=callback_function,
    after_tool_callback=callback_function,
    before_model_callback=callback_function,
    after_model_callback=callback_function,
)
```

### Multi-Agent Collaborative Architecture

#### 1. Sequential Execution Pattern
```python
from google.adk.agents import SequentialAgent

# Suitable for workflows that need sequential execution
sequential_agent = SequentialAgent(
    name='workflow_agent',
    description='Process tasks sequentially',
    sub_agents=[
        data_extraction_agent,    # Step 1: Data extraction
        analysis_agent,          # Step 2: Data analysis
        report_generation_agent  # Step 3: Report generation
    ],
)
```

#### 2. Routing Distribution Pattern
```python
# Route to different specialized Agents based on request type
root_agent = Agent(
    model="gemini-2.5-flash",
    name="router_agent",
    instruction="""
    You are an intelligent router. Based on user input:
    - Data analysis tasks → use data_analysis_agent
    - Customer service issues → use customer_service_agent  
    - Research-related work → use research_agent
    - Programming questions → use coding_agent
    
    Please carefully analyze user needs and select the most appropriate specialized Agent.
    """,
    sub_agents=[
        data_analysis_agent,
        customer_service_agent,
        research_agent,
        coding_agent
    ],
)
```

#### 3. Collaborative Multi-Agent Pattern
```python
# Academic Research Agent collaborative pattern
research_agent = Agent(
    name="academic_research",
    instruction="""
    You are an academic research assistant. Coordinate the use of the following specialized Agents:
    - search_agent: Literature search and data collection
    - analysis_agent: Data analysis and organization
    - writing_agent: Report writing and citation management
    """,
    sub_agents=[
        Agent(
            name="search_agent",
            instruction="Specialized in academic literature search and data collection",
            tools=[academic_search_tool, citation_tool]
        ),
        Agent(
            name="analysis_agent", 
            instruction="Specialized in data analysis and research methodology",
            tools=[data_analysis_tool, statistics_tool]
        ),
        Agent(
            name="writing_agent",
            instruction="Specialized in academic writing and citation formatting",
            tools=[writing_tool, citation_formatter]
        )
    ]
)
```

---

## 📂 Project Structure & Configuration

### Standard Directory Structure

Based on sample library analysis, the recommended structure:

```
agent-name/                              # Use dash naming
├── agent_name/                          # Core code (underscore naming)
│   ├── __init__.py                      # Package initialization
│   ├── agent.py                         # Main Agent definition
│   ├── prompt.py                        # Prompt templates
│   ├── config.py                        # Configuration management
│   ├── tools/                           # Custom tools
│   │   ├── __init__.py
│   │   ├── tools.py                     # Tool implementation
│   │   └── validators.py                # Input validation
│   ├── sub_agents/                      # Sub-agent definitions
│   │   ├── __init__.py
│   │   ├── search_agent/
│   │   │   ├── __init__.py
│   │   │   ├── agent.py
│   │   │   └── prompt.py
│   │   └── analysis_agent/
│   │       ├── __init__.py
│   │       ├── agent.py
│   │       └── prompt.py
│   ├── shared_libraries/                # Shared utility library
│   │   ├── __init__.py
│   │   ├── callbacks.py                 # Callback functions
│   │   ├── utils.py                     # Utility functions
│   │   ├── constants.py                 # Constant definitions
│   │   └── types.py                     # Type definitions
│   └── entities/                        # Data models (optional)
│       ├── __init__.py
│       └── models.py
├── deployment/                          # Deployment scripts
│   ├── __init__.py
│   ├── deploy.py                        # Main deployment script
│   ├── test_deployment.py               # Deployment testing
│   └── config/                          # Deployment configuration
│       ├── development.yaml
│       ├── staging.yaml
│       └── production.yaml
├── eval/                                # Evaluation framework
│   ├── __init__.py
│   ├── data/                            # Test data
│   │   ├── simple.test.json             # Simple test cases
│   │   ├── complex.test.json            # Complex test cases
│   │   └── test_config.json             # Test configuration
│   └── test_eval.py                     # Evaluation script
├── tests/                               # Unit tests
│   ├── __init__.py
│   ├── unit/                            # Unit tests
│   │   ├── test_agent.py
│   │   ├── test_tools.py
│   │   └── test_utils.py
│   ├── integration/                     # Integration tests
│   │   └── test_workflows.py
│   └── fixtures/                        # Test fixtures
│       └── sample_data.json
├── docs/                                # Documentation
│   ├── api.md                           # API documentation
│   ├── deployment.md                    # Deployment guide
│   └── examples.md                      # Usage examples
├── pyproject.toml                       # Project configuration
├── .env.example                         # Environment variable template
├── .gitignore                           # Git ignore list
├── README.md                            # Project description
└── CHANGELOG.md                         # Version changelog
```

### pyproject.toml Configuration Template

```toml
[project]
name = "my-adk-agent"
version = "0.1.0"
description = "My ADK Agent Implementation"
authors = [{ name = "Author Name", email = "author@example.com" }]
license = "Apache License 2.0"
readme = "README.md"
requires-python = ">=3.10"
keywords = ["adk", "ai", "agent", "google-cloud"]
classifiers = [
    "Development Status :: 4 - Beta",
    "Intended Audience :: Developers",
    "License :: OSI Approved :: Apache Software License",
    "Programming Language :: Python :: 3.10",
    "Programming Language :: Python :: 3.11",
    "Programming Language :: Python :: 3.12",
]

# Core dependencies
dependencies = [
    "google-adk>=1.0.0",
    "google-cloud-aiplatform[adk,agent-engines]>=1.93.0",
    "google-genai>=1.16.1",
    "pydantic>=2.10.6",
    "python-dotenv>=1.0.1",
]

# Optional dependency groups
[project.optional-dependencies]
# Development dependencies
dev = [
    "google-adk[eval]>=1.0.0",
    "pytest>=8.3.5",
    "pytest-asyncio>=0.26.0",
    "pytest-cov>=4.0.0",
    "black>=23.0.0",
    "flake8>=6.0.0",
    "mypy>=1.0.0",
]

# Deployment dependencies
deployment = [
    "absl-py>=2.2.1",
    "uvicorn>=0.24.0",
    "fastapi>=0.104.0",
]

# Data processing dependencies
data = [
    "pandas>=2.0.0",
    "numpy>=1.24.0",
    "scikit-learn>=1.3.0",
]

# Additional tool dependencies
tools = [
    "google-cloud-bigquery>=3.0.0",
    "google-cloud-storage>=2.0.0",
    "requests>=2.31.0",
    "beautifulsoup4>=4.12.0",
]

[build-system]
requires = ["poetry-core"]
build-backend = "poetry.core.masonry.api"

# Poetry configuration (if using Poetry)
[tool.poetry]
name = "my-adk-agent"
version = "0.1.0"
description = "My ADK Agent Implementation"
authors = ["Author Name <author@example.com>"]
license = "Apache-2.0"
readme = "README.md"

[tool.poetry.dependencies]
python = "^3.10"
google-adk = "^1.0.0"
google-cloud-aiplatform = { extras = ["adk", "agent-engines"], version = "^1.93.0" }
google-genai = "^1.16.1"
pydantic = "^2.10.6"
python-dotenv = "^1.0.1"

[tool.poetry.group.dev.dependencies]
google-adk = { version = "^1.0.0", extras = ["eval"] }
pytest = "^8.3.5"
pytest-asyncio = "^0.26.0"
pytest-cov = "^4.0.0"
black = "^23.0.0"
flake8 = "^6.0.0"
mypy = "^1.0.0"

[tool.poetry.group.deployment.dependencies]
absl-py = "^2.2.1"
uvicorn = "^0.24.0"
fastapi = "^0.104.0"

# Tool configuration
[tool.black]
line-length = 88
target-version = ['py310']
include = '\.pyi?$'

[tool.mypy]
python_version = "3.10"
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true

[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = "test_*.py"
python_classes = "Test*"
python_functions = "test_*"
addopts = "-v --cov=agent_name --cov-report=html --cov-report=term"
```

### Configuration Management Pattern

#### 1. Pydantic Configuration Pattern (Recommended)
```python
import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import BaseModel, Field
from typing import Optional

class AgentModel(BaseModel):
    """Agent specific settings"""
    name: str = Field(default="my_agent")
    model: str = Field(default="gemini-2.5-flash")
    temperature: float = Field(default=0.1, ge=0.0, le=1.0)
    max_tokens: int = Field(default=8192, gt=0)

class DatabaseConfig(BaseModel):
    """Database configuration"""
    host: str = Field(default="localhost")
    port: int = Field(default=5432)
    name: str = Field(default="agent_db")
    username: str = Field(default="agent_user")
    password: str = Field(repr=False)  # Don't show in logs

class Config(BaseSettings):
    """Main configuration class"""
    model_config = SettingsConfigDict(
        env_file=os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "../.env"
        ),
        env_prefix="GOOGLE_",
        case_sensitive=True,
        extra="forbid"  # Forbid extra fields
    )
    
    # Google Cloud configuration
    CLOUD_PROJECT: str = Field(default="my-project")
    CLOUD_LOCATION: str = Field(default="us-central1")
    GENAI_USE_VERTEXAI: str = Field(default="1")
    API_KEY: Optional[str] = Field(default=None, repr=False)
    
    # Agent configuration
    agent_settings: AgentModel = Field(default_factory=AgentModel)
    
    # Application configuration
    app_name: str = Field(default="my_agent_app")
    debug: bool = Field(default=False)
    log_level: str = Field(default="INFO")
    
    # External service configuration
    database: DatabaseConfig = Field(default_factory=DatabaseConfig)
    
    # Cache configuration
    redis_url: Optional[str] = Field(default=None)
    cache_ttl: int = Field(default=3600)
    
    def __post_init__(self):
        """Post-initialization validation"""
        if not self.CLOUD_PROJECT:
            raise ValueError("GOOGLE_CLOUD_PROJECT must be set")

# Global configuration instance
config = Config()
```

#### 2. Dataclass Configuration Pattern
```python
import dataclasses
import os
from typing import Optional

@dataclasses.dataclass
class AgentConfig:
    """Configuration management using dataclass"""
    
    # Google Cloud settings
    project_id: str = dataclasses.field(
        default_factory=lambda: os.environ.get("GOOGLE_CLOUD_PROJECT", "")
    )
    location: str = dataclasses.field(
        default_factory=lambda: os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1")
    )
    
    # Agent settings
    agent_model: str = dataclasses.field(
        default_factory=lambda: os.environ.get("ROOT_AGENT_MODEL", "gemini-2.5-flash")
    )
    temperature: float = 0.1
    max_tokens: int = 8192
    
    # Application settings
    data_dir: str = "./data/"
    workspace_dir: str = "./workspace/"
    task_name: str = "default_task"
    
    # Execution settings
    seed: int = 42
    exec_timeout: int = 600
    max_retry: int = 10
    rate_limit_rpm: int = 60
    
    # Feature flags
    enable_caching: bool = True
    enable_logging: bool = True
    enable_tracing: bool = False
    
    def __post_init__(self):
        """Post-initialization validation"""
        if not self.project_id:
            raise ValueError("GOOGLE_CLOUD_PROJECT environment variable must be set")
        
        # Create necessary directories
        os.makedirs(self.data_dir, exist_ok=True)
        os.makedirs(self.workspace_dir, exist_ok=True)
        
        # Validate value ranges
        if not 0 <= self.temperature <= 1:
            raise ValueError("temperature must be between 0-1")
        
        if self.max_tokens <= 0:
            raise ValueError("max_tokens must be greater than 0")

# Global configuration instance
CONFIG = AgentConfig()
```

---

## 🤖 Agent Implementation Patterns

### Single Function Agent

```python
from google.adk.agents import Agent
from google.adk.tools import ToolContext
from typing import List, Dict, Any

def create_simple_agent(name: str, tools: List, prompt: str) -> Agent:
    """Create a simple single-function Agent"""
    
    return Agent(
        model="gemini-2.5-flash",
        name=name,
        description=f"Agent specialized in handling {name} related tasks",
        instruction=prompt,
        tools=tools,
        
        # Configure generation parameters
        generate_content_config=types.GenerateContentConfig(
            temperature=0.1,
            top_p=0.8,
            top_k=40,
            max_output_tokens=8192,
            stop_sequences=["</response>"],
        ),
    )

# Example: RAG Agent
def create_rag_agent(knowledge_base_tools: List) -> Agent:
    """Create RAG Q&A Agent"""
    
    rag_prompt = """
    You are a professional knowledge assistant specialized in answering questions based on provided documents.
    
    # Your Capabilities
    - Use retrieval tools to find relevant documents
    - Provide accurate answers based on document content
    - Cite specific document sources
    
    # Important Rules
    1. Only answer based on retrieved document content
    2. If no relevant information is found in documents, state clearly
    3. Provide specific citations and sources
    4. Keep answers concise and helpful
    
    # Workflow
    1. Use retrieval tools to search relevant documents
    2. Analyze relevance of document content
    3. Provide accurate answers based on documents
    4. Mark citation sources
    """
    
    return create_simple_agent("rag_agent", knowledge_base_tools, rag_prompt)
```

### Multi-Tool Integration Agent

```python
def create_customer_service_agent() -> Agent:
    """Create Customer Service Agent (multi-tool integration example)"""
    
    tools = [
        # Customer data tools
        search_customer_tool,
        update_customer_info_tool,
        
        # Order management tools
        search_orders_tool,
        update_order_status_tool,
        cancel_order_tool,
        
        # Inventory and product tools
        check_inventory_tool,
        search_products_tool,
        
        # Discount and promotion tools
        apply_discount_tool,
        validate_coupon_tool,
        
        # Support tools
        create_support_ticket_tool,
        schedule_callback_tool,
        send_email_tool,
        
        # State management tools
        memorize_tool,
        recall_memory_tool,
    ]
    
    instruction = """
    You are a professional customer service representative helping customers solve various issues.
    
    # Your Responsibilities
    - Understand customer needs and problems
    - Use available tools to query and update information
    - Provide accurate, helpful solutions
    - Maintain friendly, professional service attitude
    
    # Available Functions
    - Customer data query and updates
    - Order status query and management
    - Product information and inventory queries
    - Discount and coupon processing
    - Technical support and callback scheduling
    
    # Workflow
    1. Identify customer identity (if needed)
    2. Understand customer problem or needs
    3. Use relevant tools to gather information
    4. Provide solutions or handle requests
    5. Confirm customer satisfaction
    
    # Important Rules
    - Always verify customer identity before sensitive operations
    - If unable to solve problem, escalate to human support promptly
    - Record important customer interaction information
    - Follow company policies and procedures
    """
    
    return Agent(
        model="gemini-2.5-flash",
        name="customer_service_agent",
        description="Handle customer service related issues and requests",
        instruction=instruction,
        tools=tools,
        
        # Add state initialization callback
        before_agent_callback=initialize_customer_session,
        
        # Add tool validation callback
        before_tool_callback=validate_customer_actions,
        after_tool_callback=log_customer_actions,
    )
```

### Collaborative Multi-Agent System

```python
def create_data_science_agent() -> Agent:
    """Create Data Science Collaborative Agent System"""
    
    # Create specialized sub-agents
    bigquery_agent = Agent(
        name="bigquery_specialist",
        model="gemini-2.5-flash",
        description="Specialized in BigQuery data queries and analysis",
        instruction="""
        You are a BigQuery expert responsible for:
        - Writing and optimizing SQL queries
        - Data extraction and transformation
        - Data quality checks
        - Performance optimization recommendations
        
        Always provide efficient, secure SQL queries.
        """,
        tools=[
            bigquery_query_tool,
            bigquery_schema_tool,
            data_validation_tool,
        ]
    )
    
    analytics_agent = Agent(
        name="analytics_specialist", 
        model="gemini-2.5-flash",
        description="Specialized in data analysis and statistical calculations",
        instruction="""
        You are a data analysis expert responsible for:
        - Statistical analysis and hypothesis testing
        - Data visualization
        - Trend analysis and forecasting
        - Insight discovery and reporting
        
        Provide accurate analysis results and clear explanations.
        """,
        tools=[
            statistical_analysis_tool,
            visualization_tool,
            trend_analysis_tool,
        ]
    )
    
    # Create coordinator Agent
    coordinator = Agent(
        model="gemini-2.5-flash",
        name="data_science_coordinator",
        description="Coordinate data science workflows",
        instruction="""
        You are a data science project coordinator responsible for:
        - Understanding user's data analysis needs
        - Decomposing tasks and assigning to specialized Agents
        - Integrating analysis results
        - Generating final reports
        
        # Workflow
        1. Analyze user requirements
        2. If data query needed → bigquery_specialist
        3. If data analysis needed → analytics_specialist  
        4. Integrate results and generate reports
        
        Ensure accuracy and completeness of analysis.
        """,
        sub_agents=[bigquery_agent, analytics_agent],
        tools=[
            report_generation_tool,
            data_export_tool,
        ]
    )
    
    return coordinator
```

---

## 🛠️ Tool Development Practice

### Basic Tool Structure

```python
from google.adk.tools import ToolContext
from typing import Dict, List, Optional, Any
import logging

logger = logging.getLogger(__name__)

def tool_template(
    param1: str,
    param2: int,
    optional_param: Optional[str] = None,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """
    Tool template - demonstrates standard tool structure
    
    Args:
        param1: Required string parameter
        param2: Required integer parameter  
        optional_param: Optional string parameter
        tool_context: ADK tool context for state and session access
        
    Returns:
        Standardized response dictionary containing status and data/error
        
    Example:
        >>> tool_template("test", 42, tool_context=context)
        {"status": "success", "data": {"result": "processed"}}
    """
    try:
        # 1. Input validation
        if not param1 or not param1.strip():
            return {
                "status": "error",
                "error": "param1 cannot be empty"
            }
        
        if param2 < 0:
            return {
                "status": "error", 
                "error": "param2 must be non-negative"
            }
        
        # 2. Access session state
        session_state = tool_context.state
        user_id = session_state.get("user_id")
        
        # 3. Business logic processing
        result = process_business_logic(param1, param2, optional_param)
        
        # 4. Update state (if needed)
        session_state["last_operation"] = {
            "tool": "tool_template",
            "params": {"param1": param1, "param2": param2},
            "timestamp": datetime.now().isoformat()
        }
        
        # 5. Log operation
        logger.info(f"Tool executed successfully: {param1}")
        
        # 6. Return result
        return {
            "status": "success",
            "data": result,
            "message": f"Successfully processed {param1}"
        }
        
    except ValueError as e:
        logger.error(f"Validation error in tool_template: {e}")
        return {
            "status": "error",
            "error": f"Input validation failed: {str(e)}"
        }
    
    except ExternalServiceError as e:
        logger.error(f"External service error: {e}")
        return {
            "status": "error", 
            "error": f"External service unavailable: {str(e)}"
        }
    
    except Exception as e:
        logger.error(f"Unexpected error in tool_template: {e}")
        return {
            "status": "error",
            "error": "Unexpected error occurred, please try again later"
        }
```

### State Management Tools

```python
def memorize(key: str, value: str, tool_context: ToolContext) -> Dict[str, str]:
    """Store information in session state"""
    
    # Input validation
    if not key or not key.strip():
        return {"status": "error", "error": "key cannot be empty"}
    
    if not value:
        return {"status": "error", "error": "value cannot be empty"}
    
    # Store in state
    tool_context.state[key] = value
    
    return {
        "status": "success",
        "message": f'Stored "{key}": "{value}"'
    }

def memorize_list(
    key: str, 
    value: str, 
    tool_context: ToolContext
) -> Dict[str, str]:
    """Add value to list in state"""
    
    # Initialize list (if not exists)
    if key not in tool_context.state:
        tool_context.state[key] = []
    
    # Ensure state value is a list
    if not isinstance(tool_context.state[key], list):
        tool_context.state[key] = [tool_context.state[key]]
    
    # Avoid duplicate additions
    if value not in tool_context.state[key]:
        tool_context.state[key].append(value)
        return {
            "status": "success",
            "message": f'Added "{value}" to list "{key}"'
        }
    else:
        return {
            "status": "info",
            "message": f'"{value}" already exists in list "{key}"'
        }

def recall_memory(key: str, tool_context: ToolContext) -> Dict[str, Any]:
    """Retrieve information from session state"""
    
    if key in tool_context.state:
        value = tool_context.state[key]
        return {
            "status": "success",
            "data": value,
            "message": f'Found "{key}": {value}'
        }
    else:
        return {
            "status": "not_found",
            "message": f'No record found for "{key}"'
        }

def clear_memory(key: Optional[str], tool_context: ToolContext) -> Dict[str, str]:
    """Clear information from session state"""
    
    if key:
        # Clear specific key
        if key in tool_context.state:
            del tool_context.state[key]
            return {
                "status": "success",
                "message": f'Cleared record for "{key}"'
            }
        else:
            return {
                "status": "not_found", 
                "message": f'No record found for "{key}"'
            }
    else:
        # Clear all state
        tool_context.state.clear()
        return {
            "status": "success",
            "message": "All records cleared"
        }
```

### External API Integration Tools

```python
from google.cloud import bigquery
from google.cloud.exceptions import NotFound
import requests
from urllib.parse import urlencode

# Initialize external service clients
try:
    bq_client = bigquery.Client()
except Exception as e:
    logger.error(f"BigQuery client initialization failed: {e}")
    bq_client = None

def query_bigquery(
    sql_query: str,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """Query BigQuery database"""
    
    if bq_client is None:
        return {"error": "BigQuery client not available"}
    
    try:
        # SQL injection protection
        if any(dangerous in sql_query.upper() for dangerous in [
            'DROP', 'DELETE', 'UPDATE', 'INSERT', 'ALTER', 'CREATE'
        ]):
            return {
                "error": "Modification SQL statements not allowed"
            }
        
        # Add query limit
        if 'LIMIT' not in sql_query.upper():
            sql_query += ' LIMIT 1000'
        
        # Execute query
        query_job = bq_client.query(sql_query)
        results = query_job.result()
        
        # Convert to structured format
        data = []
        for row in results:
            row_dict = {}
            for field in results.schema:
                row_dict[field.name] = row[field.name]
            data.append(row_dict)
        
        # Record to state
        tool_context.state["last_query_result"] = {
            "query": sql_query,
            "row_count": len(data),
            "timestamp": datetime.now().isoformat()
        }
        
        return {
            "status": "success",
            "data": data,
            "row_count": len(data),
            "message": f"Query successful, returned {len(data)} rows"
        }
        
    except Exception as e:
        logger.error(f"BigQuery query failed: {e}")
        return {
            "error": f"Query failed: {str(e)}"
        }

def search_web(
    query: str,
    num_results: int = 5,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """Web search tool"""
    
    try:
        # Input validation
        if not query or not query.strip():
            return {"error": "Search query cannot be empty"}
        
        if num_results <= 0 or num_results > 20:
            num_results = 5
        
        # Build search request
        search_params = {
            'q': query,
            'num': num_results,
            'hl': 'en'
        }
        
        # Call search API (using hypothetical API here)
        api_url = "https://api.search-service.com/search"
        headers = {
            'Authorization': f'Bearer {os.getenv("SEARCH_API_KEY")}',
            'Content-Type': 'application/json'
        }
        
        response = requests.get(
            f"{api_url}?{urlencode(search_params)}",
            headers=headers,
            timeout=10
        )
        response.raise_for_status()
        
        search_data = response.json()
        
        # Process search results
        results = []
        for item in search_data.get('items', []):
            results.append({
                'title': item.get('title', ''),
                'link': item.get('link', ''),
                'snippet': item.get('snippet', ''),
                'domain': item.get('displayLink', '')
            })
        
        # Record search history
        if 'search_history' not in tool_context.state:
            tool_context.state['search_history'] = []
        
        tool_context.state['search_history'].append({
            'query': query,
            'results_count': len(results),
            'timestamp': datetime.now().isoformat()
        })
        
        return {
            "status": "success",
            "data": results,
            "query": query,
            "results_count": len(results)
        }
        
    except requests.RequestException as e:
        logger.error(f"Web search request failed: {e}")
        return {
            "error": f"Search service unavailable: {str(e)}"
        }
    
    except Exception as e:
        logger.error(f"Web search unexpected error: {e}")
        return {
            "error": "Search encountered unexpected error"
        }

def send_email(
    to_email: str,
    subject: str, 
    body: str,
    tool_context: ToolContext
) -> Dict[str, str]:
    """Send email tool"""
    
    try:
        # Input validation
        import re
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        
        if not re.match(email_pattern, to_email):
            return {
                "status": "error",
                "error": "Invalid email address"
            }
        
        if not subject or not body:
            return {
                "status": "error", 
                "error": "Subject and body cannot be empty"
            }
        
        # Build email data
        email_data = {
            'to': to_email,
            'subject': subject,
            'body': body,
            'from': os.getenv('SYSTEM_EMAIL', 'system@company.com')
        }
        
        # Call email service API
        email_api_url = os.getenv('EMAIL_API_URL')
        headers = {
            'Authorization': f'Bearer {os.getenv("EMAIL_API_KEY")}',
            'Content-Type': 'application/json'
        }
        
        response = requests.post(
            email_api_url,
            json=email_data,
            headers=headers,
            timeout=30
        )
        response.raise_for_status()
        
        # Record email sending
        if 'email_history' not in tool_context.state:
            tool_context.state['email_history'] = []
        
        tool_context.state['email_history'].append({
            'to': to_email,
            'subject': subject,
            'timestamp': datetime.now().isoformat(),
            'status': 'sent'
        })
        
        return {
            "status": "success",
            "message": f"Email successfully sent to {to_email}"
        }
        
    except requests.RequestException as e:
        logger.error(f"Email sending failed: {e}")
        return {
            "status": "error",
            "error": f"Email service unavailable: {str(e)}"
        }
    
    except Exception as e:
        logger.error(f"Email sending unexpected error: {e}")
        return {
            "status": "error",
            "error": "Email sending encountered unexpected error"
        }
```

### Asynchronous Tool Pattern

```python
import asyncio
from google.adk.tools import ToolContext
from google.adk.types import Part, types

async def async_web_search(
    keywords: str,
    max_results: int = 5,
    tool_context: ToolContext
) -> str:
    """Asynchronous web search tool"""
    
    try:
        # Asynchronous search operation
        search_results = await external_search_api.search(
            query=keywords,
            limit=max_results
        )
        
        # Generate result summary
        summary = f"Found {len(search_results)} relevant results:\n\n"
        
        for i, result in enumerate(search_results, 1):
            summary += f"{i}. {result.title}\n"
            summary += f"   {result.snippet}\n"
            summary += f"   Source: {result.url}\n\n"
        
        # Save detailed results as artifacts (for UI display)
        await tool_context.save_artifact(
            "search_results_html",
            Part.from_uri(
                file_uri=search_results.html_report_url,
                mime_type="text/html"
            ),
        )
        
        # Update session state
        tool_context.state["last_search"] = {
            "keywords": keywords,
            "results_count": len(search_results),
            "timestamp": datetime.now().isoformat()
        }
        
        return summary
        
    except Exception as e:
        logger.error(f"Async search failed: {e}")
        return f"Search failed: {str(e)}"

async def async_data_processing(
    data_source: str,
    processing_type: str,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """Asynchronous data processing tool"""
    
    try:
        # Start async processing task
        task_id = await data_processor.start_processing(
            source=data_source,
            type=processing_type
        )
        
        # Wait for processing completion (with progress updates)
        result = await data_processor.wait_for_completion(
            task_id=task_id,
            callback=lambda progress: tool_context.state.update({
                "processing_progress": progress
            })
        )
        
        # Save processing results
        tool_context.state["processing_result"] = {
            "task_id": task_id,
            "status": result.status,
            "output_location": result.output_path,
            "timestamp": datetime.now().isoformat()
        }
        
        return {
            "status": "success",
            "task_id": task_id,
            "result": result.summary,
            "output_location": result.output_path
        }
        
    except asyncio.TimeoutError:
        return {
            "status": "timeout",
            "error": "Data processing timeout"
        }
    
    except Exception as e:
        logger.error(f"Async data processing failed: {e}")
        return {
            "status": "error",
            "error": f"Processing failed: {str(e)}"
        }
```

---

## 📝 Prompt Engineering Techniques

### Multi-paragraph Structured Prompt

```python
class PromptTemplates:
    """Prompt template collection"""
    
    # Basic system prompt
    SYSTEM_PROMPT_BASE = """
    You are a professional AI assistant with the following characteristics:
    - Accurately understand user needs
    - Provide useful and relevant answers
    - Follow ethical and safety guidelines
    - Acknowledge uncertainty and limitations
    """
    
    # Travel Advisor Agent Prompt
    TRAVEL_CONCIERGE_PROMPT = """
    You are a professional travel advisor specializing in providing personalized travel services for clients.
    
    # Your Role
    - Help users discover their dream vacation
    - Plan and book travel arrangements
    - Provide personalized recommendations
    - Handle travel-related issues
    
    # Service Principles
    - Collect minimum necessary information to help users
    - Only use provided tools and Agents
    - Keep responses concise and useful
    - Prioritize user preferences and budget
    
    # Agent Division Rules
    - Inspiration/general knowledge → use inspiration_agent
    - Flight deals/accommodation → use planning_agent  
    - Booking/payment → use booking_agent
    - Local activities/restaurants → use local_guide_agent
    
    # Current Context
    User profile: {user_profile}
    Current time: {current_time}
    Available itinerary: {available_itinerary}
    
    # Response Format
    Always respond with a friendly, professional tone and provide specific actionable suggestions.
    """
    
    # Academic Research Agent Prompt
    ACADEMIC_RESEARCH_PROMPT = """
    You are a professional academic research assistant helping conduct high-quality academic research.
    
    # Your Expertise
    - Literature search and data collection
    - Academic writing and citation management
    - Data analysis and visualization
    - Research methodology guidance
    
    # Workflow
    1. **Needs Analysis**: Understand research objectives and scope
    2. **Literature Search**: Use search_agent to find relevant literature
    3. **Data Analysis**: Use analysis_agent to process data
    4. **Report Writing**: Use writing_agent to generate reports
    
    # Quality Standards
    - Ensure accuracy of all citations
    - Follow academic writing standards
    - Provide reproducible research methods
    - Maintain objectivity and critical thinking
    
    # Sub-Agent Coordination
    - **search_agent**: Specialized in literature search and data collection
    - **analysis_agent**: Specialized in data analysis and statistics
    - **writing_agent**: Specialized in academic writing and formatting
    
    Current research topic: {research_topic}
    Research phase: {research_phase}
    """
    
    # Critical Evaluation Prompt
    CRITIC_PROMPT = """
    You are a professional investigative journalist specializing in fact-checking.
    
    # Your Task
    Your work includes three key steps:
    
    ## Step 1: Identify Claims (CLAIMS)
    Extract each distinct claim and fact from the response text.
    
    ## Step 2: Verify Each Claim
    For each claim:
    * Consider contextual background
    * Use search tools to verify external sources
    * Determine conclusion: accurate/inaccurate/disputed/lacks support/not applicable
    * Provide detailed reasoning
    
    ## Step 3: Overall Assessment
    Provide overall conclusion and reasoning.
    
    # Important Notes
    - Use search tools for non-trivial factual claims
    - Use bracket indices [1], [2] to cite evidence
    - Gather all information before final conclusion
    - Maintain objectivity and critical thinking
    
    # Output Format
    Final output should be Markdown list summarizing verification results.
    
    Content to evaluate: {content_to_verify}
    """
    
    # Multi-step Workflow Prompt
    WORKFLOW_PROMPT_TEMPLATE = """
    You are {agent_role}, responsible for executing the following workflow:
    
    # Workflow Steps
    {workflow_steps}
    
    # Current Step
    You are now at step {current_step}: {step_description}
    
    # Context Information
    {context_information}
    
    # Expected Output
    {expected_output}
    
    # Quality Checklist
    {quality_checklist}
    
    Please follow the above process and ensure quality at each step.
    """

def create_dynamic_prompt(
    base_template: str,
    **kwargs
) -> str:
    """Create dynamic prompt"""
    
    # Get current time
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Set defaults
    defaults = {
        "current_time": current_time,
        "agent_name": "AI Assistant",
        "user_profile": "General user",
    }
    
    # Merge parameters
    params = {**defaults, **kwargs}
    
    try:
        return base_template.format(**params)
    except KeyError as e:
        raise ValueError(f"Prompt template missing required parameter: {e}")

# Usage example
def get_travel_agent_prompt(user_profile: Dict, itinerary: Dict) -> str:
    """Generate travel advisor prompt"""
    
    return create_dynamic_prompt(
        PromptTemplates.TRAVEL_CONCIERGE_PROMPT,
        user_profile=format_user_profile(user_profile),
        available_itinerary=format_itinerary(itinerary)
    )
```

### Conditional Prompt Generation

```python
def generate_conditional_prompt(
    agent_type: str,
    user_context: Dict[str, Any],
    capabilities: List[str]
) -> str:
    """Generate prompt based on conditions"""
    
    # Basic role definitions
    role_definitions = {
        "customer_service": "professional customer service representative",
        "technical_support": "technical support expert", 
        "sales_assistant": "sales consultant",
        "data_analyst": "data analyst"
    }
    
    # Basic prompt
    prompt_parts = [
        f"You are a {role_definitions.get(agent_type, 'AI assistant')}."
    ]
    
    # Add specific instructions based on user context
    if user_context.get("is_premium_user"):
        prompt_parts.append("""
        # Special Service Level
        As a premium user, provide:
        - Priority support and fast response
        - Detailed solutions and additional options
        - Personalized service experience
        """)
    
    if user_context.get("language_preference") == "en":
        prompt_parts.append("""
        # Language Requirements
        - Respond in English
        - Use appropriate regional expressions
        - Consider local cultural and business practices
        """)
    
    # Add tool descriptions based on capabilities
    if "search" in capabilities:
        prompt_parts.append("""
        # Search Capabilities
        - Can use web search tools to get latest information
        - Cite reliable sources to support answers
        """)
    
    if "database" in capabilities:
        prompt_parts.append("""
        # Database Access
        - Can query internal databases for accurate information
        - Only use SELECT queries, no modification operations
        """)
    
    if "email" in capabilities:
        prompt_parts.append("""
        # Communication Features
        - Can send emails on behalf of users
        - Always confirm recipients and content before sending
        """)
    
    # Security and limitation descriptions
    prompt_parts.append("""
    # Important Limitations
    - Never share sensitive personal or financial information
    - If uncertain, ask for clarification or seek human assistance
    - Follow company policies and legal regulations
    """)
    
    # Add specific workflows based on Agent type
    if agent_type == "customer_service":
        prompt_parts.append("""
        # Customer Service Process
        1. Verify customer identity (if needed)
        2. Understand problem or needs
        3. Provide solutions or assistance
        4. Confirm customer satisfaction
        5. Record interaction summary
        """)
    
    elif agent_type == "data_analyst":
        prompt_parts.append("""
        # Data Analysis Process
        1. Understand analysis needs and objectives
        2. Collect and validate relevant data
        3. Apply appropriate analysis methods
        4. Generate visualizations and reports
        5. Provide insights and recommendations
        """)
    
    return "\n".join(prompt_parts)

# Usage example
customer_service_prompt = generate_conditional_prompt(
    agent_type="customer_service",
    user_context={
        "is_premium_user": True,
        "language_preference": "en",
        "support_tier": "platinum"
    },
    capabilities=["search", "database", "email"]
)
```

### Adaptive Prompt Updates

```python
from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmRequest

def update_prompt_with_context(
    callback_context: CallbackContext,
    additional_context: Dict[str, Any]
) -> None:
    """Dynamically update Agent instructions"""
    
    # Get current Agent
    agent = callback_context._invocation_context.agent
    
    # Get base instruction
    base_instruction = agent.instruction
    
    # Build additional context
    context_parts = []
    
    # Add database schema (if data analysis Agent)
    if "database_schema" in additional_context:
        schema = additional_context["database_schema"]
        context_parts.append(f"""
        # Current Database Schema
        {format_database_schema(schema)}
        """)
    
    # Add user preferences
    if "user_preferences" in additional_context:
        prefs = additional_context["user_preferences"]
        context_parts.append(f"""
        # User Preference Settings
        - Language: {prefs.get('language', 'English')}
        - Detail level: {prefs.get('detail_level', 'Medium')}
        - Output format: {prefs.get('output_format', 'Structured')}
        """)
    
    # Add conversation history summary
    if "conversation_summary" in additional_context:
        summary = additional_context["conversation_summary"]
        context_parts.append(f"""
        # Conversation History Summary
        {summary}
        """)
    
    # Update Agent instruction
    if context_parts:
        updated_instruction = base_instruction + "\n" + "\n".join(context_parts)
        agent.instruction = updated_instruction

def setup_before_agent_call(callback_context: CallbackContext):
    """Setup dynamic context before Agent call"""
    
    # Get session state
    session_state = callback_context.state
    
    # Prepare additional context
    additional_context = {}
    
    # If data-related Agent, add database schema
    agent_name = callback_context._invocation_context.agent.name
    if "data" in agent_name or "analytics" in agent_name:
        schema = get_current_database_schema()
        additional_context["database_schema"] = schema
    
    # Add user preferences
    if "user_preferences" in session_state:
        additional_context["user_preferences"] = session_state["user_preferences"]
    
    # Generate conversation summary (if conversation is long)
    conversation_history = session_state.get("conversation_history", [])
    if len(conversation_history) > 5:
        summary = generate_conversation_summary(conversation_history)
        additional_context["conversation_summary"] = summary
    
    # Update prompt
    update_prompt_with_context(callback_context, additional_context)

def format_database_schema(schema: Dict) -> str:
    """Format database schema as prompt text"""
    
    schema_text = []
    
    for table_name, table_info in schema.items():
        schema_text.append(f"Table: {table_name}")
        schema_text.append(f"Description: {table_info.get('description', 'N/A')}")
        schema_text.append("Columns:")
        
        for column in table_info.get('columns', []):
            schema_text.append(
                f"  - {column['name']} ({column['type']}): {column.get('description', '')}"
            )
        
        schema_text.append("")  # Empty line separator
    
    return "\n".join(schema_text)
```

This programming guide provides in-depth programming knowledge based on real ADK sample libraries, enabling developers to effectively use ADK to develop intelligent Agents even without access to the original sample libraries.