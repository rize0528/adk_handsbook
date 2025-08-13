# Simple Agent Examples Detailed Guide

> A single-function Agent implementation guide for ADK beginners

## 📑 Table of Contents

1. [Example Overview](#-example-overview)
2. [Learning Objectives](#-learning-objectives)
3. [Common Characteristics](#-common-characteristics)
4. [Implementation Guide](#-implementation-guide)

---

## 🎯 Example Overview

| Agent | Main Function | Complexity | Learning Focus |
|-------|---------------|------------|---------------|
| **[RAG](./rag.md)** | Document Q&A System | ⭐⭐ | Basic Agent Architecture |
| **[Image Scoring](./image-scoring.md)** | Image Quality Assessment | ⭐⭐ | Multimedia Processing |
| **[Auto Insurance](./auto-insurance.md)** | Insurance Claims Assistant | ⭐⭐⭐ | Tool Integration |

---

## 🎓 Learning Objectives

Through these simple examples, you will learn:

### Core Concepts
- ✅ ADK Agent basic architecture
- ✅ Tool definition and usage
- ✅ Prompt design
- ✅ Environment configuration and deployment

### Technical Skills
- ✅ Python ADK package usage
- ✅ Google Cloud service integration
- ✅ API calls and error handling
- ✅ Basic testing and evaluation

### Implementation Capabilities
- ✅ Building Agents from scratch
- ✅ Custom tool development
- ✅ Configuration file management
- ✅ Local testing and deployment

---

## 🔧 Common Characteristics

### Architecture Pattern
All simple Agents adopt the following basic architecture:

```python
from google.adk import Agent

class SimpleAgent(Agent):
    def __init__(self):
        super().__init__()
        self.model = self.setup_model()
        self.tools = self.register_tools()
        self.prompts = self.load_prompts()
    
    def setup_model(self):
        # Configure LLM model
        pass
    
    def register_tools(self):
        # Register tool functions
        pass
    
    def load_prompts(self):
        # Load prompt templates
        pass
    
    def handle_request(self, request):
        # Handle user requests
        pass
```

### Project Structure
```
simple-agent/
├── agent.py          # Main Agent class
├── tools.py           # Tool function definitions (optional)
├── prompts.py         # Prompt templates
├── config.py          # Configuration settings
├── requirements.txt   # Dependencies
├── .env.example      # Environment variable example
├── README.md         # Documentation
└── tests/            # Test files
    ├── test_agent.py
    └── test_tools.py
```

### Core Components

#### 1. Agent Main Class
```python
class MyAgent(Agent):
    """Main Agent class responsible for coordinating all components"""
    
    def __init__(self):
        super().__init__()
        self.initialize_components()
    
    def initialize_components(self):
        """Initialize all components"""
        self.model = self.create_model()
        self.tools = self.setup_tools()
        self.memory = self.setup_memory()
```

#### 2. Tool System
```python
from google.adk import Tool

@Tool
def example_tool(param: str) -> str:
    """Example tool function
    
    Args:
        param: Input parameter
        
    Returns:
        Processing result
    """
    # Tool logic implementation
    return result
```

#### 3. Prompt Management
```python
class Prompts:
    SYSTEM_PROMPT = """
    You are a professional assistant specialized in helping users handle specific tasks.
    Please analyze user requests and use available tools to provide accurate responses.
    """
    
    USER_PROMPT_TEMPLATE = """
    User request: {user_input}
    
    Please analyze the request and use appropriate tools to process it.
    """
```

#### 4. Configuration Management
```python
import os
from dataclasses import dataclass

@dataclass
class Config:
    project_id: str = os.getenv('GOOGLE_CLOUD_PROJECT')
    location: str = os.getenv('GOOGLE_CLOUD_LOCATION', 'us-central1')
    model_name: str = os.getenv('MODEL_NAME', 'gemini-pro')
    temperature: float = float(os.getenv('TEMPERATURE', '0.1'))
```

---

## 🛠️ Implementation Guide

### Step 1: Environment Setup

```bash
# 1. Create project directory
mkdir my-simple-agent
cd my-simple-agent

# 2. Set up virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

# 3. Install basic dependencies
pip install google-adk python-dotenv
```

### Step 2: Basic Configuration

Create `.env` file:
```bash
# Google Cloud configuration
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=us-central1

# Model configuration
MODEL_NAME=gemini-pro
TEMPERATURE=0.1

# Other configuration
DEBUG=true
LOG_LEVEL=INFO
```

### Step 3: Implement Agent

Create `agent.py`:
```python
import os
from typing import Dict, Any
from google.adk import Agent, Tool
from dotenv import load_dotenv

load_dotenv()

class MySimpleAgent(Agent):
    def __init__(self):
        super().__init__()
        self.setup_configuration()
        self.register_tools()
    
    def setup_configuration(self):
        """Set up basic configuration"""
        self.project_id = os.getenv('GOOGLE_CLOUD_PROJECT')
        self.location = os.getenv('GOOGLE_CLOUD_LOCATION', 'us-central1')
        self.model_name = os.getenv('MODEL_NAME', 'gemini-pro')
    
    def register_tools(self):
        """Register tools"""
        @Tool
        def hello_world(name: str = "World") -> str:
            """Simple greeting tool
            
            Args:
                name: Name to greet
                
            Returns:
                Greeting message
            """
            return f"Hello, {name}!"
        
        self.tools = [hello_world]
    
    def handle_request(self, request: str) -> str:
        """Handle user requests"""
        # Basic request processing logic
        response = self.model.generate(
            prompt=f"User request: {request}",
            tools=self.tools
        )
        return response

# Create Agent instance
agent = MySimpleAgent()

if __name__ == "__main__":
    # Simple test
    result = agent.handle_request("Say hello to ADK")
    print(result)
```

### Step 4: Add Tests

Create `tests/test_agent.py`:
```python
import unittest
from unittest.mock import patch, MagicMock
from agent import MySimpleAgent

class TestMySimpleAgent(unittest.TestCase):
    def setUp(self):
        """Setup before tests"""
        self.agent = MySimpleAgent()
    
    def test_agent_initialization(self):
        """Test Agent initialization"""
        self.assertIsNotNone(self.agent.project_id)
        self.assertIsNotNone(self.agent.tools)
    
    @patch('agent.MySimpleAgent.model')
    def test_handle_request(self, mock_model):
        """Test request handling"""
        # Mock model response
        mock_model.generate.return_value = "Hello, ADK!"
        
        result = self.agent.handle_request("Say hello")
        
        self.assertEqual(result, "Hello, ADK!")
        mock_model.generate.assert_called_once()

if __name__ == '__main__':
    unittest.main()
```

### Step 5: Run and Test

```bash
# Run Agent
python agent.py

# Run tests
python -m pytest tests/ -v

# Or use unittest
python -m unittest tests.test_agent -v
```

---

## 📚 Detailed Example Descriptions

### 🔍 [RAG Agent](./rag.md)
- **Use Cases**: Document Q&A, knowledge base retrieval
- **Core Technologies**: Vector retrieval, text embedding
- **Learning Focus**: ADK basic concepts, RAG implementation

### 🖼️ [Image Scoring Agent](./image-scoring.md)
- **Use Cases**: Content moderation, quality assessment
- **Core Technologies**: Computer vision, multimedia processing
- **Learning Focus**: Multimodal Agents, image tools

### 🚗 [Auto Insurance Agent](./auto-insurance.md)
- **Use Cases**: Insurance claims, customer service
- **Core Technologies**: Business process automation, data integration
- **Learning Focus**: Complex tool integration, business logic

---

## 🎯 Next Steps Recommendations

After completing simple Agent learning, it's recommended to:

1. **Deep Understanding**: Read [ADK Architecture Patterns](../../03-architecture/README.md)
2. **Advanced Challenges**: Try [Medium Complexity Agents](../02-complex-agents/README.md)
3. **Best Practices**: Learn [Coding Standards](../../07-best-practices/01-coding-standards.md)
4. **Practical Application**: Customize Agents based on your own needs

---

## 🔗 Related Resources

- **[ADK Fundamental Concepts](../../01-fundamentals/README.md)**
- **[Development Environment Setup](../../02-setup/README.md)**
- **[Tools & Integration](../../04-tools/README.md)**
- **[Troubleshooting Guide](../../08-troubleshooting/README.md)**

---

## 💡 Learning Tips

1. **Start with RAG**: RAG Agent is the best introductory example
2. **Gradually increase complexity**: Learn only one new concept at a time
3. **Experiment more**: Modify example code and observe result changes
4. **Read documentation**: Thoroughly read official documentation for each component
5. **Take notes**: Record key points and questions during the learning process