# ADK Frequently Asked Questions & Solutions

> Frequently asked questions compiled based on Google ADK sample code repository

## 📑 Table of Contents

1. [Installation & Environment Issues](#-installation--environment-issues)
2. [Configuration & Authentication Issues](#-configuration--authentication-issues)
3. [Model & API Issues](#-model--api-issues)
4. [Tools & Integration Issues](#%EF%B8%8F-tools--integration-issues)
5. [Performance & Resource Issues](#-performance--resource-issues)
6. [Deployment & Runtime Issues](#-deployment--runtime-issues)

---

## 🔧 Installation & Environment Issues

### Q: How to resolve dependency conflicts when installing google-adk?

**Problem Symptoms**:
```bash
ERROR: pip's dependency resolver does not currently consider all the packages that are installed
```

**Solutions**:

1. **Use Virtual Environment** (Recommended):
```bash
# Create a fresh virtual environment
python -m venv fresh-adk-env
source fresh-adk-env/bin/activate  # Linux/macOS
# fresh-adk-env\Scripts\activate   # Windows

# Upgrade pip
pip install --upgrade pip

# Install ADK
pip install google-adk
```

2. **Use Poetry**:
```bash
poetry init
poetry add google-adk
poetry install
```

3. **Force Reinstall**:
```bash
pip install --force-reinstall --no-deps google-adk
pip install -r requirements.txt
```

### Q: How to resolve Python version incompatibility?

**Problem Symptoms**:
```bash
ERROR: This package requires Python '>=3.9.0'
```

**Solutions**:

1. **Check Current Version**:
```bash
python --version
python3 --version
```

2. **Install Correct Version**:
```bash
# macOS with Homebrew
brew install python@3.11

# Ubuntu/Debian
sudo apt install python3.11 python3.11-venv

# Windows (using winget)
winget install Python.Python.3.11
```

3. **Use pyenv for Version Management**:
```bash
# Install pyenv
curl https://pyenv.run | bash

# Install and set Python 3.11
pyenv install 3.11.7
pyenv global 3.11.7
```

### Q: How to resolve installation failures on M1/M2 Mac?

**Problem Symptoms**:
```bash
Building wheel for some-package failed
```

**Solutions**:

1. **Ensure Using Correct Python**:
```bash
# Check if it's ARM64 version
python -c "import platform; print(platform.machine())"
# Should display 'arm64'
```

2. **Install Development Tools**:
```bash
xcode-select --install
brew install cmake
```

3. **Use Conda** (if other methods fail):
```bash
conda create -n adk-env python=3.11
conda activate adk-env
pip install google-adk
```

---

## 🔐 Configuration & Authentication Issues

### Q: How to resolve Google Cloud authentication failures?

**Problem Symptoms**:
```python
google.auth.exceptions.DefaultCredentialsError: Could not automatically determine credentials
```

**Solutions**:

1. **Check Authentication Status**:
```bash
gcloud auth list
gcloud config list
```

2. **Reset Authentication**:
```bash
# User authentication
gcloud auth login
gcloud auth application-default login

# Set project
gcloud config set project YOUR_PROJECT_ID
```

3. **Use Service Account Key**:
```bash
# Create service account
gcloud iam service-accounts create adk-service-account

# Download key
gcloud iam service-accounts keys create ~/adk-key.json \
    --iam-account=adk-service-account@YOUR_PROJECT_ID.iam.gserviceaccount.com

# Set environment variable
export GOOGLE_APPLICATION_CREDENTIALS="$HOME/adk-key.json"
```

### Q: How to resolve environment variable configuration issues?

**Problem Symptoms**:
```python
KeyError: 'GOOGLE_CLOUD_PROJECT'
```

**Solutions**:

1. **Check Environment Variables**:
```bash
echo $GOOGLE_CLOUD_PROJECT
env | grep GOOGLE
```

2. **Use .env File**:
```python
# Create .env file
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=us-central1
GOOGLE_API_KEY=your-api-key

# Load in Python
from dotenv import load_dotenv
load_dotenv()
```

3. **Set in Code**:
```python
import os
os.environ['GOOGLE_CLOUD_PROJECT'] = 'your-project-id'
```

### Q: How to resolve invalid API key issues?

**Problem Symptoms**:
```python
google.api_core.exceptions.PermissionDenied: 403 API key not valid
```

**Solutions**:

1. **Check API Key**:
- Ensure you've created a valid API key in Google Cloud Console
- Check if the key has Vertex AI API permissions

2. **Regenerate API Key**:
```bash
# In Google Cloud Console
# 1. Go to "APIs & Services" > "Credentials"
# 2. Click "Create Credentials" > "API key"
# 3. Set API restrictions (recommended)
```

3. **Use gcloud to Get Access Token**:
```bash
gcloud auth print-access-token
```

---

## 🤖 Model & API Issues

### Q: How to resolve model call timeouts?

**Problem Symptoms**:
```python
google.api_core.exceptions.DeadlineExceeded: 504 Deadline exceeded
```

**Solutions**:

1. **Increase Timeout Duration**:
```python
from google.cloud import aiplatform

# Set timeout
client = aiplatform.gapic.PredictionServiceClient(
    client_options={"api_endpoint": "us-central1-aiplatform.googleapis.com"}
)

# Set timeout when calling
response = client.predict(
    endpoint=endpoint_name,
    instances=instances,
    timeout=60.0  # 60 second timeout
)
```

2. **Implement Retry Mechanism**:
```python
import time
from google.api_core.exceptions import DeadlineExceeded

def retry_with_backoff(func, max_retries=3, base_delay=1.0):
    for attempt in range(max_retries):
        try:
            return func()
        except DeadlineExceeded:
            if attempt == max_retries - 1:
                raise
            delay = base_delay * (2 ** attempt)
            time.sleep(delay)
```

3. **Optimize Request Size**:
```python
# Reduce input length
def truncate_input(text, max_length=4000):
    if len(text) > max_length:
        return text[:max_length] + "..."
    return text
```

### Q: How to resolve quota exceeded issues?

**Problem Symptoms**:
```python
google.api_core.exceptions.ResourceExhausted: 429 Quota exceeded
```

**Solutions**:

1. **Check Quota Usage**:
```bash
# View in Google Cloud Console
# "IAM & Admin" > "Quotas"
```

2. **Implement Rate Limiting**:
```python
import time
from threading import Semaphore

class RateLimiter:
    def __init__(self, max_calls_per_minute=60):
        self.max_calls = max_calls_per_minute
        self.calls = []
        self.semaphore = Semaphore(max_calls_per_minute)
    
    def wait_if_needed(self):
        with self.semaphore:
            now = time.time()
            # Remove call records from over a minute ago
            self.calls = [call_time for call_time in self.calls if now - call_time < 60]
            
            if len(self.calls) >= self.max_calls:
                wait_time = 60 - (now - self.calls[0])
                if wait_time > 0:
                    time.sleep(wait_time)
            
            self.calls.append(now)
```

3. **Request Quota Increase**:
- Apply for quota increase in Google Cloud Console
- Provide use case description

### Q: How to resolve incorrect model response format issues?

**Problem Symptoms**:
```python
AttributeError: 'str' object has no attribute 'text'
```

**Solutions**:

1. **Check Response Format**:
```python
def safe_extract_text(response):
    """Safely extract text response"""
    if hasattr(response, 'text'):
        return response.text
    elif hasattr(response, 'content'):
        return response.content
    elif isinstance(response, str):
        return response
    elif isinstance(response, dict):
        return response.get('text', str(response))
    else:
        return str(response)
```

2. **Use Type Checking**:
```python
from typing import Union, Any

def handle_model_response(response: Any) -> str:
    """Handle different types of model responses"""
    if isinstance(response, str):
        return response
    
    # Handle Vertex AI response
    if hasattr(response, 'candidates'):
        if response.candidates:
            return response.candidates[0].content.parts[0].text
    
    # Handle other formats
    if hasattr(response, 'text'):
        return response.text
    
    return str(response)
```

---

## 🛠️ Tools & Integration Issues

### Q: How to resolve vector database connection failures?

**Problem Symptoms**:
```python
ConnectionError: Failed to connect to Chroma database
```

**Solutions**:

1. **Check Database Path**:
```python
import os
from pathlib import Path

# Ensure path exists
db_path = Path(os.getenv('CHROMA_DB_PATH', './chroma_db'))
db_path.mkdir(parents=True, exist_ok=True)

# Use absolute path
import chromadb
client = chromadb.PersistentClient(path=str(db_path.absolute()))
```

2. **Reset Database**:
```python
# Delete existing database (Warning: will lose data)
import shutil
if db_path.exists():
    shutil.rmtree(db_path)

# Recreate
client = chromadb.PersistentClient(path=str(db_path))
```

3. **Use In-Memory Database** (for testing):
```python
# For testing and development
client = chromadb.Client()
```

### Q: How to resolve document loading encoding errors?

**Problem Symptoms**:
```python
UnicodeDecodeError: 'utf-8' codec can't decode byte
```

**Solutions**:

1. **Auto-Detect Encoding**:
```python
import chardet

def detect_encoding(file_path):
    with open(file_path, 'rb') as f:
        raw_data = f.read()
        result = chardet.detect(raw_data)
        return result['encoding']

def load_text_file(file_path):
    encoding = detect_encoding(file_path)
    with open(file_path, 'r', encoding=encoding) as f:
        return f.read()
```

2. **Try Multiple Encodings**:
```python
def load_with_fallback_encoding(file_path):
    encodings = ['utf-8', 'gbk', 'utf-16', 'iso-8859-1', 'cp1252']
    
    for encoding in encodings:
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
    
    raise ValueError(f"Unable to read file {file_path}")
```

### Q: How to resolve BigQuery connection failures?

**Problem Symptoms**:
```python
google.cloud.exceptions.NotFound: 404 Dataset not found
```

**Solutions**:

1. **Check Dataset Existence**:
```python
from google.cloud import bigquery

def check_dataset_exists(project_id, dataset_id):
    client = bigquery.Client(project=project_id)
    
    try:
        dataset = client.get_dataset(dataset_id)
        print(f"Dataset {dataset_id} exists")
        return True
    except Exception as e:
        print(f"Dataset {dataset_id} does not exist: {e}")
        return False
```

2. **Create Dataset**:
```python
def create_dataset_if_not_exists(project_id, dataset_id, location='US'):
    client = bigquery.Client(project=project_id)
    
    dataset_ref = bigquery.DatasetReference(project_id, dataset_id)
    
    try:
        client.get_dataset(dataset_ref)
        print(f"Dataset {dataset_id} already exists")
    except Exception:
        dataset = bigquery.Dataset(dataset_ref)
        dataset.location = location
        dataset = client.create_dataset(dataset)
        print(f"Created dataset {dataset_id}")
```

3. **Check Permissions**:
```bash
# Grant necessary permissions
gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
    --member="user:your-email@gmail.com" \
    --role="roles/bigquery.dataEditor"
```

---

## ⚡ Performance & Resource Issues

### Q: How to resolve high memory usage?

**Problem Symptoms**:
```python
MemoryError: Unable to allocate array
```

**Solutions**:

1. **Batch Process Large Documents**:
```python
def process_documents_in_batches(documents, batch_size=100):
    """Batch process documents to reduce memory usage"""
    for i in range(0, len(documents), batch_size):
        batch = documents[i:i + batch_size]
        yield batch

# Usage
for batch in process_documents_in_batches(large_document_list):
    process_batch(batch)
    # Force garbage collection
    import gc
    gc.collect()
```

2. **Use Generators**:
```python
def document_generator(file_paths):
    """Document generator, load on demand"""
    for file_path in file_paths:
        with open(file_path, 'r') as f:
            yield f.read()

# Instead of loading all documents at once
for document in document_generator(file_list):
    process_document(document)
```

3. **Limit Vector Database Cache**:
```python
# Set smaller cache size
import chromadb
client = chromadb.PersistentClient(
    path="./chroma_db",
    settings=chromadb.config.Settings(
        chroma_db_impl="duckdb+parquet",
        persist_directory="./chroma_db"
    )
)
```

### Q: How to resolve slow processing speeds?

**Problem Symptoms**:
- Single query takes too long
- Low batch processing efficiency

**Solutions**:

1. **Parallel Processing**:
```python
import asyncio
from concurrent.futures import ThreadPoolExecutor

async def parallel_process(items, process_func, max_workers=5):
    """Process items in parallel"""
    loop = asyncio.get_event_loop()
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        tasks = [
            loop.run_in_executor(executor, process_func, item)
            for item in items
        ]
        results = await asyncio.gather(*tasks)
    
    return results

# Usage
async def main():
    results = await parallel_process(queries, agent.handle_request)
```

2. **Cache Frequent Queries**:
```python
from functools import lru_cache
import hashlib

class CachedAgent:
    def __init__(self):
        self.cache = {}
    
    def get_cache_key(self, query):
        return hashlib.md5(query.encode()).hexdigest()
    
    def handle_request(self, query):
        cache_key = self.get_cache_key(query)
        
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        result = self._process_request(query)
        self.cache[cache_key] = result
        return result
```

3. **Optimize Vector Retrieval**:
```python
# Adjust retrieval parameters
collection.query(
    query_texts=[query],
    n_results=5,  # Reduce retrieval count
    include=["documents", "distances"]  # Only include needed fields
)
```

---

## 🚀 Deployment & Runtime Issues

### Q: How to resolve Docker build failures?

**Problem Symptoms**:
```bash
ERROR: failed to solve: process "/bin/sh -c pip install requirements.txt" did not complete successfully
```

**Solutions**:

1. **Improve Dockerfile**:
```dockerfile
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Set environment variables
ENV PYTHONPATH=/app

# Expose port
EXPOSE 8080

# Start command
CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
```

2. **Use Multi-Stage Build**:
```dockerfile
# Build stage
FROM python:3.11 as builder

WORKDIR /app
COPY requirements.txt .
RUN pip wheel --no-cache-dir --no-deps --wheel-dir /app/wheels -r requirements.txt

# Runtime stage
FROM python:3.11-slim

WORKDIR /app
COPY --from=builder /app/wheels /wheels
COPY requirements.txt .

RUN pip install --no-cache /wheels/*
```

### Q: How to resolve Cloud Run deployment failures?

**Problem Symptoms**:
```bash
ERROR: The user-provided container failed to start and listen on the port defined by the PORT environment variable
```

**Solutions**:

1. **Correctly Set Port**:
```python
import os
from fastapi import FastAPI
import uvicorn

app = FastAPI()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run(app, host="0.0.0.0", port=port)
```

2. **Add Health Check**:
```python
@app.get("/health")
async def health_check():
    return {"status": "healthy"}
```

3. **Configure Cloud Run Service**:
```bash
gcloud run deploy my-adk-agent \
    --source . \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated \
    --set-env-vars GOOGLE_CLOUD_PROJECT=your-project-id \
    --memory 2Gi \
    --cpu 2 \
    --timeout 300
```

### Q: How to resolve service immediate exit after startup?

**Problem Symptoms**:
```bash
Container terminated. Error: Main container terminated before health checks passed
```

**Solutions**:

1. **Check Logs**:
```bash
# Local Docker
docker logs container_name

# Cloud Run
gcloud logging read "resource.type=cloud_run_revision" --limit 50
```

2. **Add Startup Checks**:
```python
import sys
import traceback

def main():
    try:
        # Check environment variables
        required_vars = ['GOOGLE_CLOUD_PROJECT', 'GOOGLE_API_KEY']
        missing_vars = [var for var in required_vars if not os.getenv(var)]
        
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {missing_vars}")
        
        # Initialize Agent
        agent = MyAgent()
        
        # Start service
        start_server()
        
    except Exception as e:
        print(f"Startup failed: {e}")
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
```

3. **Graceful Shutdown**:
```python
import signal
import sys

def signal_handler(sig, frame):
    print('Shutting down service...')
    # Cleanup resources
    cleanup_resources()
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)
```

---

## 🔧 Troubleshooting Workflow

### Systematic Diagnostic Steps

1. **Collect Information**:
```bash
# Check system info
python --version
pip list | grep google
gcloud --version

# Check environment variables
env | grep GOOGLE
```

2. **Check Logs**:
```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Enable verbose logging
os.environ['GOOGLE_SDK_DEBUG'] = '1'
```

3. **Minimal Testing**:
```python
# Create simplest test case
def minimal_test():
    try:
        from google.adk import Agent
        agent = Agent()
        print("✅ ADK basic functionality works")
    except Exception as e:
        print(f"❌ ADK basic functionality failed: {e}")

minimal_test()
```

4. **Progressive Elimination**:
- Remove all custom code
- Use default configuration
- Add features one by one until problem is found

### Help Resources

- **[GitHub Issues](https://github.com/google/adk-samples/issues)**
- **[Stack Overflow](https://stackoverflow.com/questions/tagged/google-adk)**
- **[Google Cloud Support](https://cloud.google.com/support/)**
- **[ADK Official Documentation](https://google.github.io/adk-docs/)**

---

## 💡 Best Practices for Problem Prevention

1. **Use Version Locking**:
```bash
# requirements.txt
google-adk==0.1.0
google-cloud-aiplatform==1.36.0
```

2. **Environment Isolation**:
```bash
# Create separate environment for each project
python -m venv project-specific-env
```

3. **Configuration Validation**:
```python
def validate_configuration():
    """Validate configuration before startup"""
    required_vars = [
        'GOOGLE_CLOUD_PROJECT',
        'GOOGLE_CLOUD_LOCATION'
    ]
    
    for var in required_vars:
        if not os.getenv(var):
            raise ConfigurationError(f"Missing environment variable: {var}")
```

4. **Health Checks**:
```python
async def health_check():
    """System health check"""
    checks = {
        "database": check_database_connection(),
        "model": check_model_availability(),
        "apis": check_external_apis()
    }
    
    return {"healthy": all(checks.values()), "details": checks}
```

Following these troubleshooting guidelines and best practices can effectively reduce problem occurrence and quickly resolve encountered difficulties.