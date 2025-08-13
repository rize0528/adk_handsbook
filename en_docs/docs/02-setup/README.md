# ADK Development Environment Setup Guide

> Complete Google Agent Development Kit Python development environment configuration guide

## 📑 Table of Contents

1. [System Requirements](#-system-requirements)
2. [Python Environment Setup](#-python-environment-setup)
3. [Google Cloud Configuration](#-google-cloud-configuration)
4. [ADK Installation and Configuration](#-adk-installation-and-configuration)
5. [Installation Verification](#-installation-verification)
6. [Common Troubleshooting](#-common-troubleshooting)

---

## 💻 System Requirements

### Minimum Requirements
- **Operating System**: Windows 10+, macOS 10.15+, Linux (Ubuntu 18.04+)
- **Python**: 3.9 or higher
- **Memory**: At least 8GB RAM (16GB recommended)
- **Storage**: At least 10GB available space

### Recommended Configuration
- **Python**: 3.11+
- **Memory**: 16GB+ RAM
- **Processor**: Multi-core CPU (Intel i7/AMD Ryzen 7 or above)
- **Network**: Stable internet connection (for API calls)

---

## 🐍 Python Environment Setup

### 1. Install Python

#### macOS
```bash
# Using Homebrew (recommended)
brew install python@3.11

# Or using pyenv
brew install pyenv
pyenv install 3.11.7
pyenv global 3.11.7
```

#### Ubuntu/Debian
```bash
# Update package list
sudo apt update

# Install Python 3.11
sudo apt install python3.11 python3.11-pip python3.11-venv

# Set default version
sudo update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.11 1
```

#### Windows
```powershell
# Using winget
winget install Python.Python.3.11

# Or download installer from official website
# https://www.python.org/downloads/windows/
```

### 2. Setup Virtual Environment

#### Using venv (built-in)
```bash
# Create virtual environment
python3 -m venv adk-env

# Activate virtual environment
# macOS/Linux
source adk-env/bin/activate

# Windows
adk-env\Scripts\activate

# Upgrade pip
pip install --upgrade pip
```

#### Using Poetry (recommended)
```bash
# Install Poetry
curl -sSL https://install.python-poetry.org | python3 -

# Create new project
poetry new my-adk-project
cd my-adk-project

# Activate Poetry environment
poetry shell
```

#### Using Conda
```bash
# Create Conda environment
conda create -n adk-env python=3.11
conda activate adk-env
```

---

## ☁️ Google Cloud Configuration

### 1. Create Google Cloud Project

```bash
# Install Google Cloud CLI
# macOS
brew install google-cloud-sdk

# Ubuntu/Debian
sudo apt-get install google-cloud-cli

# Windows
# Download and install: https://cloud.google.com/sdk/docs/install
```

### 2. Initialize gcloud

```bash
# Initialize configuration
gcloud init

# Login to Google Cloud
gcloud auth login

# Set default project
gcloud config set project YOUR_PROJECT_ID

# Set default region (recommended)
gcloud config set compute/zone us-central1-a
gcloud config set compute/region us-central1
```

### 3. Enable Required APIs

```bash
# Enable Vertex AI API
gcloud services enable aiplatform.googleapis.com

# Enable Compute Engine API
gcloud services enable compute.googleapis.com

# Enable Cloud Run API (if deployment needed)
gcloud services enable run.googleapis.com

# Enable BigQuery API (if data analysis needed)
gcloud services enable bigquery.googleapis.com

# Enable Cloud SQL API (if database needed)
gcloud services enable sqladmin.googleapis.com
```

### 4. Setup Authentication

#### Method 1: Application Default Credentials (recommended)
```bash
# Setup application default credentials
gcloud auth application-default login
```

#### Method 2: Service Account Key
```bash
# Create service account
gcloud iam service-accounts create adk-service-account \
    --display-name="ADK Service Account"

# Grant necessary permissions
gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
    --member="serviceAccount:adk-service-account@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/aiplatform.user"

# Create and download key
gcloud iam service-accounts keys create ~/adk-key.json \
    --iam-account=adk-service-account@YOUR_PROJECT_ID.iam.gserviceaccount.com

# Set environment variable
export GOOGLE_APPLICATION_CREDENTIALS="$HOME/adk-key.json"
```

---

## 🛠️ ADK Installation and Configuration

### 1. Install ADK Python Package

```bash
# Install latest version
pip install google-adk

# Install specific version
pip install google-adk==0.1.0

# Using Poetry
poetry add google-adk

# Install development version from GitHub
pip install git+https://github.com/google/adk-python.git
```

### 2. Install Related Dependencies

```bash
# Common dependency packages
pip install \
    google-cloud-aiplatform \
    google-cloud-bigquery \
    google-cloud-storage \
    pandas \
    numpy \
    fastapi \
    uvicorn

# Development tools
pip install \
    pytest \
    black \
    flake8 \
    mypy
```

### 3. Setup Environment Variables

Create `.env` file:

```bash
# Google Cloud configuration
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=us-central1

# Vertex AI configuration
VERTEX_AI_LOCATION=us-central1

# API key (if using)
GOOGLE_API_KEY=your-api-key

# Other configuration
LOG_LEVEL=INFO
DEBUG=false
```

Load environment variables:

```python
# In Python code
import os
from dotenv import load_dotenv

load_dotenv()

project_id = os.getenv('GOOGLE_CLOUD_PROJECT')
location = os.getenv('GOOGLE_CLOUD_LOCATION')
```

### 4. Create Basic Project Structure

```bash
# Create project directory
mkdir my-adk-project
cd my-adk-project

# Create basic structure
mkdir -p {src,tests,docs,deployment}
touch {.env.example,.gitignore,README.md,requirements.txt}

# Create basic files
cat > src/agent.py << 'EOF'
from google.adk import Agent

class MyAgent(Agent):
    def __init__(self):
        super().__init__()
    
    def handle_request(self, request):
        return "Hello from ADK!"
EOF

cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
.venv/

# IDEs
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Environment variables
.env
*.key
*.json

# Logs
logs/
*.log
EOF
```

---

## ✅ Installation Verification

### 1. Test Python Environment

```bash
# Check Python version
python --version

# Check pip version
pip --version

# List installed packages
pip list
```

### 2. Test Google Cloud Connection

```bash
# Check authentication status
gcloud auth list

# Check project configuration
gcloud config list

# Test API access
gcloud ai models list --region=us-central1
```

### 3. Test ADK Installation

```python
# test_adk.py
try:
    import google.adk
    print(f"ADK version: {google.adk.__version__}")
    print("✅ ADK imported successfully!")
except ImportError as e:
    print(f"❌ ADK import failed: {e}")

# Test basic functionality
from google.adk import Agent

class TestAgent(Agent):
    def handle_request(self, request):
        return "ADK is working!"

agent = TestAgent()
result = agent.handle_request("test")
print(f"Agent response: {result}")
```

Run the test:

```bash
python test_adk.py
```

### 4. Run Sample Program

```bash
# Clone sample repository
git clone https://github.com/google/adk-samples.git
cd adk-samples/python

# Choose a simple example
cd agents/RAG

# Install dependencies
pip install -r requirements.txt
# Or using Poetry
poetry install

# Configure environment variables
cp .env.example .env
# Edit .env file to fill in your configuration

# Run example
python -m rag.agent
```

---

## 🔧 Common Troubleshooting

### Issue 1: Python Version Mismatch

**Error Message**:
```
ERROR: This package requires Python '>=3.9.0'
```

**Solution**:
```bash
# Check current version
python --version

# Install correct version
# macOS with Homebrew
brew install python@3.11

# Ubuntu
sudo apt install python3.11

# Update virtual environment
python3.11 -m venv adk-env
```

### Issue 2: Google Cloud Authentication Failure

**Error Message**:
```
google.auth.exceptions.DefaultCredentialsError: Could not automatically determine credentials
```

**Solution**:
```bash
# Re-setup authentication
gcloud auth application-default login

# Or set service account key
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/your/key.json"

# Check environment variable
echo $GOOGLE_APPLICATION_CREDENTIALS
```

### Issue 3: API Not Enabled

**Error Message**:
```
google.api_core.exceptions.PermissionDenied: 403 Vertex AI API has not been used in project
```

**Solution**:
```bash
# Enable Vertex AI API
gcloud services enable aiplatform.googleapis.com

# Check API status
gcloud services list --enabled
```

### Issue 4: Insufficient Permissions

**Error Message**:
```
google.api_core.exceptions.PermissionDenied: 403 The caller does not have permission
```

**Solution**:
```bash
# Check current user permissions
gcloud auth list

# Add necessary roles
gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
    --member="user:your-email@gmail.com" \
    --role="roles/aiplatform.user"
```

### Issue 5: Package Installation Failure

**Error Message**:
```
ERROR: Could not install packages due to an EnvironmentError
```

**Solution**:
```bash
# Upgrade pip
pip install --upgrade pip

# Clear cache
pip cache purge

# Install from different source
pip install --no-cache-dir google-adk

# Install in virtual environment
python -m venv fresh-env
source fresh-env/bin/activate
pip install google-adk
```

---

## 🎯 Next Steps

After completing the environment setup, it's recommended to follow this learning sequence:

1. **[ADK Fundamentals](../01-fundamentals/README.md)** - Understand ADK core concepts
2. **[Simple Agent Examples](../06-examples/01-simple-agents/README.md)** - Start with simple examples
3. **[Architecture Design Patterns](../03-architecture/README.md)** - Learn different design patterns
4. **[Tools and Integration](../04-tools/README.md)** - Master external service integration

---

## 🔗 Related Resources

- **[ADK Official Installation Guide](https://google.github.io/adk-docs/get-started/installation/)**
- **[Google Cloud SDK Installation](https://cloud.google.com/sdk/docs/install)**
- **[Python Virtual Environment Guide](https://docs.python.org/3/tutorial/venv.html)**
- **[Poetry Usage Guide](https://python-poetry.org/docs/)**

---

## 💡 Tips

- Recommend using Poetry to manage dependencies and avoid version conflicts
- Regularly update ADK and related packages to get the latest features
- Use `.env` files to manage sensitive information, don't commit to version control
- Create separate virtual environments for different projects