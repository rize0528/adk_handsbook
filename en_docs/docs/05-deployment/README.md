# ADK Deployment Guide

> Complete production deployment guide for Agent Development Kit

## 📑 Table of Contents

1. [Deployment Overview](#-deployment-overview)
2. [Environment Configuration](#-environment-configuration)
3. [Containerized Deployment](#-containerized-deployment)
4. [Cloud Deployment](#-cloud-deployment)
5. [Monitoring and Logging](#-monitoring-and-logging)
6. [Scaling and Maintenance](#-scaling-and-maintenance)

---

## 🚀 Deployment Overview

### Deployment Architecture Layers

```mermaid
graph TB
    subgraph "User Layer"
        A[Web UI]
        B[Mobile App]
        C[API Clients]
    end
    
    subgraph "Load Balancer Layer"
        D[Load Balancer]
        E[API Gateway]
    end
    
    subgraph "Application Layer"
        F[ADK Agent Service 1]
        G[ADK Agent Service 2]
        H[ADK Agent Service N]
    end
    
    subgraph "Middleware Layer"
        I[Redis Cache]
        J[Message Queue]
        K[Session Store]
    end
    
    subgraph "Data Layer"
        L[PostgreSQL]
        M[BigQuery]
        N[Cloud Storage]
    end
    
    subgraph "Infrastructure Layer"
        O[Kubernetes]
        P[Google Cloud Platform]
        Q[Vertex AI]
    end
    
    A --> D
    B --> D
    C --> E
    D --> F
    D --> G
    D --> H
    E --> F
    E --> G
    E --> H
    
    F --> I
    G --> J
    H --> K
    
    F --> L
    G --> M
    H --> N
    
    I --> O
    J --> P
    K --> Q
```

### Deployment Options Comparison

| Deployment Method | Use Case | Advantages | Disadvantages | Complexity |
|------------------|----------|------------|---------------|------------|
| **Local Development** | Development Testing | Fast iteration, low cost | Not suitable for production, single point of failure | ⭐ |
| **Single Server** | Small applications | Simple, low cost | No scalability, single point of failure | ⭐⭐ |
| **Container Deployment** | Medium applications | Portable, easy to manage | Requires container technology | ⭐⭐⭐ |
| **Kubernetes** | Large applications | High availability, auto-scaling | High complexity | ⭐⭐⭐⭐ |
| **Cloud Hosting** | Enterprise applications | Fully managed, high reliability | Higher cost, cloud vendor lock-in | ⭐⭐⭐⭐⭐ |

---

## ⚙️ Environment Configuration

### 1. System Requirements

#### Minimum Hardware Requirements
```yaml
# deployment/requirements/minimum.yaml
hardware:
  cpu:
    cores: 2
    architecture: "x86_64 or arm64"
  memory:
    ram: "4GB"
    swap: "2GB"  
  storage:
    disk_space: "20GB"
    type: "SSD preferred"
  network:
    bandwidth: "100Mbps"
    latency: "<100ms to Google Cloud"

software:
  os:
    - "Ubuntu 20.04 LTS or later"
    - "CentOS 8 or later"  
    - "macOS 11.0 or later"
    - "Windows 10/11 with WSL2"
  python:
    version: ">=3.9"
    packages: ["pip", "venv"]
  dependencies:
    - "Docker 20.10+"
    - "Git 2.25+"
    - "curl"
```

#### Recommended Production Environment
```yaml
# deployment/requirements/production.yaml
hardware:
  cpu:
    cores: 8
    architecture: "x86_64"
  memory:
    ram: "16GB"
    swap: "4GB"
  storage:
    disk_space: "100GB"
    type: "NVMe SSD"
  network:
    bandwidth: "1Gbps"
    latency: "<50ms to Google Cloud"

software:
  os: "Ubuntu 22.04 LTS"
  python:
    version: "3.11"
  container_runtime: "Docker 24.0+"
  orchestration: "Kubernetes 1.27+"
```

### 2. Environment Variables Configuration

```python
# deployment/config/environment.py
import os
from typing import Dict, Any
from dataclasses import dataclass

@dataclass
class EnvironmentConfig:
    """Environment configuration class"""
    
    # Basic configuration
    environment: str = "development"  # development, staging, production
    debug: bool = False
    log_level: str = "INFO"
    
    # Application configuration
    app_name: str = "adk-agent-service"
    app_version: str = "1.0.0"
    port: int = 8000
    workers: int = 4
    
    # Google Cloud configuration
    project_id: str = ""
    region: str = "us-central1"
    credentials_path: str = ""
    
    # Vertex AI configuration
    vertex_ai_location: str = "us-central1"
    model_name: str = "gemini-pro"
    
    # Database configuration
    database_url: str = ""
    redis_url: str = ""
    
    # Security configuration
    secret_key: str = ""
    allowed_hosts: list = None
    cors_origins: list = None
    
    # Monitoring configuration
    enable_metrics: bool = True
    metrics_port: int = 9090
    jaeger_endpoint: str = ""
    
    def __post_init__(self):
        if self.allowed_hosts is None:
            self.allowed_hosts = ["localhost", "127.0.0.1"]
        if self.cors_origins is None:
            self.cors_origins = ["http://localhost:3000"]

def load_config_from_env() -> EnvironmentConfig:
    """Load configuration from environment variables"""
    return EnvironmentConfig(
        environment=os.getenv("ENVIRONMENT", "development"),
        debug=os.getenv("DEBUG", "false").lower() == "true",
        log_level=os.getenv("LOG_LEVEL", "INFO"),
        
        app_name=os.getenv("APP_NAME", "adk-agent-service"),
        app_version=os.getenv("APP_VERSION", "1.0.0"),
        port=int(os.getenv("PORT", "8000")),
        workers=int(os.getenv("WORKERS", "4")),
        
        project_id=os.getenv("GOOGLE_CLOUD_PROJECT", ""),
        region=os.getenv("GOOGLE_CLOUD_REGION", "us-central1"),
        credentials_path=os.getenv("GOOGLE_APPLICATION_CREDENTIALS", ""),
        
        vertex_ai_location=os.getenv("VERTEX_AI_LOCATION", "us-central1"),
        model_name=os.getenv("MODEL_NAME", "gemini-pro"),
        
        database_url=os.getenv("DATABASE_URL", ""),
        redis_url=os.getenv("REDIS_URL", ""),
        
        secret_key=os.getenv("SECRET_KEY", ""),
        allowed_hosts=os.getenv("ALLOWED_HOSTS", "localhost,127.0.0.1").split(","),
        cors_origins=os.getenv("CORS_ORIGINS", "http://localhost:3000").split(","),
        
        enable_metrics=os.getenv("ENABLE_METRICS", "true").lower() == "true",
        metrics_port=int(os.getenv("METRICS_PORT", "9090")),
        jaeger_endpoint=os.getenv("JAEGER_ENDPOINT", "")
    )

# Configuration validation
def validate_config(config: EnvironmentConfig) -> List[str]:
    """Validate configuration validity"""
    errors = []
    
    # Required configuration checks
    if not config.project_id:
        errors.append("GOOGLE_CLOUD_PROJECT is required")
    
    if not config.secret_key and config.environment == "production":
        errors.append("SECRET_KEY is required for production")
    
    if not config.database_url and config.environment != "development":
        errors.append("DATABASE_URL is required for non-development environments")
    
    # Value range checks
    if config.port < 1024 or config.port > 65535:
        errors.append("PORT must be between 1024 and 65535")
    
    if config.workers < 1 or config.workers > 32:
        errors.append("WORKERS must be between 1 and 32")
    
    return errors
```

### 3. Configuration Management

```python
# deployment/config/config_manager.py
import yaml
import json
from pathlib import Path
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class ConfigManager:
    """Configuration manager"""
    
    def __init__(self, config_dir: Path = None):
        self.config_dir = config_dir or Path("config")
        self.config_cache: Dict[str, Any] = {}
    
    def load_config_file(self, config_name: str, config_type: str = "yaml") -> Dict[str, Any]:
        """Load configuration file"""
        
        if config_name in self.config_cache:
            return self.config_cache[config_name]
        
        if config_type == "yaml":
            config_file = self.config_dir / f"{config_name}.yaml"
            if config_file.exists():
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = yaml.safe_load(f)
            else:
                logger.warning(f"Config file {config_file} not found")
                config = {}
        
        elif config_type == "json":
            config_file = self.config_dir / f"{config_name}.json"
            if config_file.exists():
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
            else:
                logger.warning(f"Config file {config_file} not found")
                config = {}
        
        else:
            raise ValueError(f"Unsupported config type: {config_type}")
        
        self.config_cache[config_name] = config
        return config
    
    def get_deployment_config(self, environment: str) -> Dict[str, Any]:
        """Get deployment configuration"""
        
        # Load base configuration
        base_config = self.load_config_file("base")
        
        # Load environment-specific configuration
        env_config = self.load_config_file(environment)
        
        # Merge configurations (environment config overrides base config)
        deployment_config = self.merge_configs(base_config, env_config)
        
        return deployment_config
    
    def merge_configs(self, base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
        """Merge configuration dictionaries"""
        result = base.copy()
        
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self.merge_configs(result[key], value)
            else:
                result[key] = value
        
        return result
    
    def save_config(self, config: Dict[str, Any], config_name: str, config_type: str = "yaml"):
        """Save configuration to file"""
        
        if config_type == "yaml":
            config_file = self.config_dir / f"{config_name}.yaml"
            with open(config_file, 'w', encoding='utf-8') as f:
                yaml.dump(config, f, default_flow_style=False, allow_unicode=True, indent=2)
        
        elif config_type == "json":
            config_file = self.config_dir / f"{config_name}.json"
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
        
        # Clear cache
        if config_name in self.config_cache:
            del self.config_cache[config_name]

# Configuration templates
BASE_CONFIG_TEMPLATE = {
    "application": {
        "name": "adk-agent-service",
        "version": "1.0.0",
        "description": "ADK Agent Service"
    },
    "server": {
        "host": "0.0.0.0",
        "port": 8000,
        "workers": 4,
        "timeout": 30
    },
    "logging": {
        "level": "INFO",
        "format": "json",
        "handlers": ["console", "file"]
    },
    "security": {
        "cors": {
            "allow_origins": ["*"],
            "allow_methods": ["GET", "POST", "PUT", "DELETE"],
            "allow_headers": ["*"]
        },
        "rate_limiting": {
            "enabled": True,
            "requests_per_minute": 60
        }
    }
}

PRODUCTION_CONFIG_TEMPLATE = {
    "server": {
        "workers": 8,
        "timeout": 60
    },
    "logging": {
        "level": "WARNING",
        "handlers": ["file", "syslog"]
    },
    "security": {
        "cors": {
            "allow_origins": ["https://yourdomain.com"]
        },
        "rate_limiting": {
            "requests_per_minute": 100
        }
    },
    "database": {
        "connection_pool": {
            "min_connections": 5,
            "max_connections": 20
        }
    },
    "cache": {
        "ttl": 300,
        "max_memory": "256MB"
    }
}
```

---

## 🐳 Containerized Deployment

### 1. Dockerfile

```dockerfile
# deployment/docker/Dockerfile
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Set environment variables
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Upgrade pip
RUN pip install --upgrade pip

# Copy requirements files
COPY requirements.txt requirements-dev.txt ./

# Install Python dependencies (layered optimization)
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-privileged user
RUN useradd --create-home --shell /bin/bash adk-user && \
    chown -R adk-user:adk-user /app
USER adk-user

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Expose ports
EXPOSE 8000 9090

# Start command
CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 2. Docker Compose

```yaml
# deployment/docker/docker-compose.yml
version: '3.8'

services:
  # ADK Agent Service
  adk-agent:
    build:
      context: ../..
      dockerfile: deployment/docker/Dockerfile
    container_name: adk-agent-service
    ports:
      - "8000:8000"
      - "9090:9090"
    environment:
      - ENVIRONMENT=development
      - DEBUG=false
      - DATABASE_URL=postgresql://adk_user:adk_pass@postgres:5432/adk_db
      - REDIS_URL=redis://redis:6379/0
      - GOOGLE_CLOUD_PROJECT=${GOOGLE_CLOUD_PROJECT}
      - GOOGLE_APPLICATION_CREDENTIALS=/app/credentials/service-account.json
    volumes:
      - ./credentials:/app/credentials:ro
      - ./logs:/app/logs
      - ./config:/app/config:ro
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    restart: unless-stopped
    networks:
      - adk-network

  # PostgreSQL Database
  postgres:
    image: postgres:15-alpine
    container_name: adk-postgres
    environment:
      POSTGRES_DB: adk_db
      POSTGRES_USER: adk_user
      POSTGRES_PASSWORD: adk_pass
      POSTGRES_INITDB_ARGS: "--encoding=UTF8 --locale=C"
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./init-db.sql:/docker-entrypoint-initdb.d/init-db.sql:ro
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U adk_user -d adk_db"]
      interval: 10s
      timeout: 5s
      retries: 5
    restart: unless-stopped
    networks:
      - adk-network

  # Redis Cache
  redis:
    image: redis:7-alpine
    container_name: adk-redis
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
      - ./redis.conf:/usr/local/etc/redis/redis.conf:ro
    command: redis-server /usr/local/etc/redis/redis.conf
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5
    restart: unless-stopped
    networks:
      - adk-network

  # Nginx Reverse Proxy
  nginx:
    image: nginx:alpine
    container_name: adk-nginx
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro
      - nginx_logs:/var/log/nginx
    depends_on:
      - adk-agent
    restart: unless-stopped
    networks:
      - adk-network

  # Prometheus Monitoring
  prometheus:
    image: prom/prometheus:latest
    container_name: adk-prometheus
    ports:
      - "9091:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml:ro
      - prometheus_data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
      - '--web.console.libraries=/etc/prometheus/console_libraries'
      - '--web.console.templates=/etc/prometheus/consoles'
      - '--storage.tsdb.retention.time=200h'
      - '--web.enable-lifecycle'
    restart: unless-stopped
    networks:
      - adk-network

  # Grafana Dashboard
  grafana:
    image: grafana/grafana:latest
    container_name: adk-grafana
    ports:
      - "3000:3000"
    environment:
      GF_SECURITY_ADMIN_USER: admin
      GF_SECURITY_ADMIN_PASSWORD: ${GRAFANA_PASSWORD:-admin}
      GF_USERS_ALLOW_SIGN_UP: false
    volumes:
      - grafana_data:/var/lib/grafana
      - ./grafana/provisioning:/etc/grafana/provisioning:ro
      - ./grafana/dashboards:/var/lib/grafana/dashboards:ro
    depends_on:
      - prometheus
    restart: unless-stopped
    networks:
      - adk-network

volumes:
  postgres_data:
  redis_data:
  prometheus_data:
  grafana_data:
  nginx_logs:

networks:
  adk-network:
    driver: bridge
```

### 3. Multi-stage Build Optimization

```dockerfile
# deployment/docker/Dockerfile.optimized
# Multi-stage build Dockerfile - Optimized version

# Stage 1: Build stage
FROM python:3.11-slim as builder

WORKDIR /app

# Install build dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements file
COPY requirements.txt .

# Build wheel files
RUN pip wheel --no-cache-dir --no-deps --wheel-dir /app/wheels -r requirements.txt

# Stage 2: Runtime stage
FROM python:3.11-slim

WORKDIR /app

# Install only runtime dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Copy wheel files from build stage
COPY --from=builder /app/wheels /wheels
COPY requirements.txt .

# Install Python dependencies (using pre-built wheels)
RUN pip install --no-cache-dir --no-index --find-links /wheels -r requirements.txt \
    && rm -rf /wheels

# Copy application code
COPY src/ ./src/
COPY config/ ./config/
COPY main.py .

# Create non-privileged user
RUN useradd --create-home --shell /bin/bash --uid 1000 adk-user && \
    chown -R adk-user:adk-user /app
USER adk-user

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Multi-layer labels
LABEL maintainer="your-team@company.com" \
      version="1.0.0" \
      description="ADK Agent Service" \
      org.opencontainers.image.source="https://github.com/your-org/adk-agent"

# Expose port
EXPOSE 8000

# Start command
ENTRYPOINT ["python", "main.py"]
```

### 4. Container Deployment Script

```bash
#!/bin/bash
# deployment/scripts/deploy-docker.sh

set -e

# Color definitions
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration variables
DOCKER_COMPOSE_FILE="deployment/docker/docker-compose.yml"
ENV_FILE=".env"
SERVICE_NAME="adk-agent"

# Helper functions
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check Docker and Docker Compose
check_requirements() {
    log_info "Checking system requirements..."
    
    if ! command -v docker &> /dev/null; then
        log_error "Docker is not installed"
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        log_error "Docker Compose is not installed"
        exit 1
    fi
    
    log_info "System requirements check completed"
}

# Check environment variables
check_environment() {
    log_info "Checking environment variables..."
    
    if [[ ! -f "$ENV_FILE" ]]; then
        log_warn ".env file not found, creating template..."
        cat > "$ENV_FILE" << EOF
# Google Cloud configuration
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_APPLICATION_CREDENTIALS=./credentials/service-account.json

# Database configuration
POSTGRES_PASSWORD=secure-password-here
REDIS_PASSWORD=secure-redis-password

# Application configuration
SECRET_KEY=your-secret-key-here
ENVIRONMENT=production
DEBUG=false

# Monitoring configuration
GRAFANA_PASSWORD=secure-grafana-password
EOF
        log_warn "Please edit $ENV_FILE file and set correct values"
        exit 1
    fi
    
    # Load environment variables
    source "$ENV_FILE"
    
    # Check required variables
    required_vars=("GOOGLE_CLOUD_PROJECT" "SECRET_KEY")
    for var in "${required_vars[@]}"; do
        if [[ -z "${!var}" ]]; then
            log_error "Environment variable $var is not set"
            exit 1
        fi
    done
    
    log_info "Environment variables check completed"
}

# Build images
build_images() {
    log_info "Building Docker images..."
    
    docker-compose -f "$DOCKER_COMPOSE_FILE" build --no-cache
    
    if [[ $? -eq 0 ]]; then
        log_info "Image build completed"
    else
        log_error "Image build failed"
        exit 1
    fi
}

# Start services
start_services() {
    log_info "Starting services..."
    
    # Start infrastructure services (database, cache)
    log_info "Starting infrastructure services..."
    docker-compose -f "$DOCKER_COMPOSE_FILE" up -d postgres redis
    
    # Wait for database to be ready
    log_info "Waiting for database to be ready..."
    sleep 10
    
    # Start all services
    log_info "Starting all services..."
    docker-compose -f "$DOCKER_COMPOSE_FILE" up -d
    
    # Check service status
    sleep 5
    check_service_health
}

# Check service health status
check_service_health() {
    log_info "Checking service health status..."
    
    # Check main service
    if curl -f http://localhost:8000/health > /dev/null 2>&1; then
        log_info "ADK Agent service is running normally"
    else
        log_error "ADK Agent service is not responding"
        show_service_logs
        exit 1
    fi
    
    # Check monitoring service
    if curl -f http://localhost:9091/api/v1/status/config > /dev/null 2>&1; then
        log_info "Prometheus monitoring is running normally"
    else
        log_warn "Prometheus monitoring is not responding"
    fi
    
    log_info "Service health check completed"
}

# Show service logs
show_service_logs() {
    log_info "Showing service logs..."
    docker-compose -f "$DOCKER_COMPOSE_FILE" logs --tail=50 "$SERVICE_NAME"
}

# Stop services
stop_services() {
    log_info "Stopping services..."
    docker-compose -f "$DOCKER_COMPOSE_FILE" down
    log_info "Services stopped"
}

# Cleanup resources
cleanup() {
    log_info "Cleaning up resources..."
    docker-compose -f "$DOCKER_COMPOSE_FILE" down -v --remove-orphans
    docker image prune -f
    log_info "Cleanup completed"
}

# Show service status
show_status() {
    log_info "Service status:"
    docker-compose -f "$DOCKER_COMPOSE_FILE" ps
    
    log_info "Service URLs:"
    echo "  ADK Agent API: http://localhost:8000"
    echo "  Health check: http://localhost:8000/health"
    echo "  API docs: http://localhost:8000/docs"
    echo "  Prometheus: http://localhost:9091"
    echo "  Grafana: http://localhost:3000 (admin/admin)"
}

# Main function
main() {
    case "$1" in
        "build")
            check_requirements
            check_environment
            build_images
            ;;
        "start"|"up")
            check_requirements
            check_environment
            build_images
            start_services
            show_status
            ;;
        "stop"|"down")
            stop_services
            ;;
        "restart")
            stop_services
            sleep 2
            start_services
            show_status
            ;;
        "status")
            show_status
            ;;
        "logs")
            show_service_logs
            ;;
        "health")
            check_service_health
            ;;
        "cleanup")
            cleanup
            ;;
        *)
            echo "Usage: $0 {build|start|stop|restart|status|logs|health|cleanup}"
            echo ""
            echo "Command descriptions:"
            echo "  build   - Build Docker images"
            echo "  start   - Start all services"
            echo "  stop    - Stop all services"
            echo "  restart - Restart all services"
            echo "  status  - Show service status"
            echo "  logs    - Show service logs"
            echo "  health  - Check service health status"
            echo "  cleanup - Clean up all resources"
            exit 1
            ;;
    esac
}

# Execute main function
main "$@"
```

---

## ☁️ Cloud Deployment

### 1. Google Cloud Platform Deployment

#### Cloud Run Deployment
```yaml
# deployment/gcp/cloudrun.yaml
apiVersion: serving.knative.dev/v1
kind: Service
metadata:
  name: adk-agent-service
  namespace: default
  annotations:
    run.googleapis.com/ingress: all
    run.googleapis.com/execution-environment: gen2
spec:
  template:
    metadata:
      annotations:
        autoscaling.knative.dev/maxScale: "100"
        autoscaling.knative.dev/minScale: "1"
        run.googleapis.com/cpu-throttling: "false"
        run.googleapis.com/execution-environment: gen2
    spec:
      containerConcurrency: 80
      timeoutSeconds: 300
      containers:
      - image: gcr.io/PROJECT_ID/adk-agent:latest
        ports:
        - containerPort: 8000
        env:
        - name: ENVIRONMENT
          value: "production"
        - name: GOOGLE_CLOUD_PROJECT
          value: "PROJECT_ID"
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: database-secret
              key: url
        - name: SECRET_KEY
          valueFrom:
            secretKeyRef:
              name: app-secret
              key: secret-key
        resources:
          limits:
            cpu: "2"
            memory: "4Gi"
          requests:
            cpu: "1"
            memory: "2Gi"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /ready
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
```

#### GKE Deployment
```yaml
# deployment/gcp/gke-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: adk-agent-deployment
  labels:
    app: adk-agent
spec:
  replicas: 3
  selector:
    matchLabels:
      app: adk-agent
  template:
    metadata:
      labels:
        app: adk-agent
    spec:
      containers:
      - name: adk-agent
        image: gcr.io/PROJECT_ID/adk-agent:latest
        ports:
        - containerPort: 8000
        env:
        - name: ENVIRONMENT
          value: "production"
        - name: GOOGLE_CLOUD_PROJECT
          value: "PROJECT_ID"
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: database-secret
              key: url
        resources:
          requests:
            memory: "1Gi"
            cpu: "500m"
          limits:
            memory: "2Gi"
            cpu: "1"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /ready
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5

---
apiVersion: v1
kind: Service
metadata:
  name: adk-agent-service
spec:
  selector:
    app: adk-agent
  ports:
    - protocol: TCP
      port: 80
      targetPort: 8000
  type: ClusterIP

---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: adk-agent-ingress
  annotations:
    kubernetes.io/ingress.global-static-ip-name: "adk-agent-ip"
    networking.gke.io/managed-certificates: "adk-agent-cert"
    kubernetes.io/ingress.class: "gce"
spec:
  rules:
  - host: api.yourdomain.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: adk-agent-service
            port:
              number: 80

---
apiVersion: networking.gke.io/v1
kind: ManagedCertificate
metadata:
  name: adk-agent-cert
spec:
  domains:
  - api.yourdomain.com
```

### 2. Automated Deployment Script

```python
# deployment/scripts/deploy-gcp.py
#!/usr/bin/env python3
"""
Google Cloud Platform automated deployment script
"""

import os
import subprocess
import sys
import yaml
import json
from typing import Dict, Any, List
import argparse
import logging
from datetime import datetime

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class GCPDeployer:
    """GCP deployer"""
    
    def __init__(self, project_id: str, region: str = "us-central1"):
        self.project_id = project_id
        self.region = region
        self.image_name = f"gcr.io/{project_id}/adk-agent"
        
    def run_command(self, command: List[str], check: bool = True) -> subprocess.CompletedProcess:
        """Execute command"""
        logger.info(f"Executing command: {' '.join(command)}")
        
        try:
            result = subprocess.run(
                command,
                check=check,
                capture_output=True,
                text=True
            )
            
            if result.stdout:
                logger.info(f"Output: {result.stdout}")
            
            return result
        
        except subprocess.CalledProcessError as e:
            logger.error(f"Command execution failed: {e}")
            logger.error(f"Error output: {e.stderr}")
            raise
    
    def check_gcloud_auth(self):
        """Check gcloud authentication"""
        try:
            result = self.run_command(["gcloud", "auth", "list", "--format=json"])
            accounts = json.loads(result.stdout)
            
            active_accounts = [acc for acc in accounts if acc.get("status") == "ACTIVE"]
            if not active_accounts:
                raise Exception("No active gcloud accounts found")
            
            logger.info(f"Authenticated account: {active_accounts[0]['account']}")
            
        except Exception as e:
            logger.error(f"gcloud authentication check failed: {e}")
            logger.info("Please run: gcloud auth login")
            raise
    
    def set_project(self):
        """Set GCP project"""
        self.run_command(["gcloud", "config", "set", "project", self.project_id])
        logger.info(f"Project set: {self.project_id}")
    
    def enable_apis(self):
        """Enable required APIs"""
        apis = [
            "cloudbuild.googleapis.com",
            "run.googleapis.com",
            "container.googleapis.com",
            "containerregistry.googleapis.com",
            "sql-component.googleapis.com",
            "secretmanager.googleapis.com"
        ]
        
        for api in apis:
            logger.info(f"Enabling API: {api}")
            self.run_command([
                "gcloud", "services", "enable", api,
                "--project", self.project_id
            ])
    
    def build_and_push_image(self, dockerfile_path: str = "deployment/docker/Dockerfile"):
        """Build and push container image"""
        # Build image
        tag = f"{self.image_name}:latest"
        build_tag = f"{self.image_name}:{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        
        logger.info(f"Building image: {tag}")
        self.run_command([
            "docker", "build",
            "-f", dockerfile_path,
            "-t", tag,
            "-t", build_tag,
            "."
        ])
        
        # Push image
        logger.info(f"Pushing image: {tag}")
        self.run_command(["docker", "push", tag])
        self.run_command(["docker", "push", build_tag])
        
        return tag
    
    def create_secrets(self, secrets: Dict[str, str]):
        """Create Secret Manager secrets"""
        for secret_name, secret_value in secrets.items():
            logger.info(f"Creating secret: {secret_name}")
            
            # Check if secret exists
            try:
                self.run_command([
                    "gcloud", "secrets", "describe", secret_name,
                    "--project", self.project_id
                ])
                logger.info(f"Secret {secret_name} already exists, updating version")
                
                # Update secret version
                result = subprocess.run([
                    "gcloud", "secrets", "versions", "add", secret_name,
                    "--data-file=-",
                    "--project", self.project_id
                ], input=secret_value, text=True, capture_output=True)
                
            except subprocess.CalledProcessError:
                logger.info(f"Creating new secret: {secret_name}")
                
                # Create new secret
                self.run_command([
                    "gcloud", "secrets", "create", secret_name,
                    "--project", self.project_id
                ])
                
                # Add secret value
                result = subprocess.run([
                    "gcloud", "secrets", "versions", "add", secret_name,
                    "--data-file=-",
                    "--project", self.project_id
                ], input=secret_value, text=True, capture_output=True)
    
    def deploy_to_cloud_run(self, image_tag: str, service_name: str = "adk-agent-service"):
        """Deploy to Cloud Run"""
        logger.info(f"Deploying to Cloud Run: {service_name}")
        
        deploy_command = [
            "gcloud", "run", "deploy", service_name,
            "--image", image_tag,
            "--platform", "managed",
            "--region", self.region,
            "--allow-unauthenticated",
            "--memory", "2Gi",
            "--cpu", "2",
            "--max-instances", "100",
            "--min-instances", "1",
            "--port", "8000",
            "--set-env-vars", f"GOOGLE_CLOUD_PROJECT={self.project_id}",
            "--set-secrets", "DATABASE_URL=database-secret:latest",
            "--set-secrets", "SECRET_KEY=app-secret:latest",
            "--project", self.project_id
        ]
        
        result = self.run_command(deploy_command)
        
        # Get service URL
        url_result = self.run_command([
            "gcloud", "run", "services", "describe", service_name,
            "--platform", "managed",
            "--region", self.region,
            "--format", "value(status.url)",
            "--project", self.project_id
        ])
        
        service_url = url_result.stdout.strip()
        logger.info(f"Service deployment completed: {service_url}")
        
        return service_url
    
    def deploy_to_gke(self, image_tag: str, cluster_name: str = "adk-cluster"):
        """Deploy to GKE"""
        logger.info(f"Deploying to GKE cluster: {cluster_name}")
        
        # Get GKE credentials
        self.run_command([
            "gcloud", "container", "clusters", "get-credentials", cluster_name,
            "--region", self.region,
            "--project", self.project_id
        ])
        
        # Update deployment file with image tag
        deployment_file = "deployment/gcp/gke-deployment.yaml"
        with open(deployment_file, 'r') as f:
            deployment_yaml = yaml.safe_load_all(f)
        
        updated_yamls = []
        for doc in deployment_yaml:
            if doc.get("kind") == "Deployment":
                doc["spec"]["template"]["spec"]["containers"][0]["image"] = image_tag
                doc["spec"]["template"]["spec"]["containers"][0]["env"].append({
                    "name": "GOOGLE_CLOUD_PROJECT",
                    "value": self.project_id
                })
            updated_yamls.append(doc)
        
        # Apply deployment
        with open("temp-deployment.yaml", 'w') as f:
            yaml.dump_all(updated_yamls, f)
        
        self.run_command(["kubectl", "apply", "-f", "temp-deployment.yaml"])
        
        # Clean up temporary file
        os.remove("temp-deployment.yaml")
        
        logger.info("GKE deployment completed")
    
    def setup_monitoring(self):
        """Setup monitoring"""
        logger.info("Setting up monitoring...")
        
        # Here you can add Google Cloud Monitoring setup
        # For example, creating monitoring policies, alerts, etc.
        
        logger.info("Monitoring setup completed")
    
    def run_health_check(self, service_url: str):
        """Run health check"""
        import requests
        import time
        
        health_url = f"{service_url}/health"
        max_retries = 10
        retry_delay = 30
        
        for attempt in range(max_retries):
            try:
                logger.info(f"Health check ({attempt + 1}/{max_retries}): {health_url}")
                response = requests.get(health_url, timeout=10)
                
                if response.status_code == 200:
                    logger.info("Health check passed!")
                    return True
                else:
                    logger.warning(f"Health check failed: HTTP {response.status_code}")
                    
            except requests.RequestException as e:
                logger.warning(f"Health check error: {e}")
            
            if attempt < max_retries - 1:
                logger.info(f"Waiting {retry_delay} seconds before retry...")
                time.sleep(retry_delay)
        
        logger.error("Health check failed!")
        return False

def main():
    parser = argparse.ArgumentParser(description="ADK Agent GCP deployment tool")
    parser.add_argument("--project-id", required=True, help="GCP project ID")
    parser.add_argument("--region", default="us-central1", help="GCP region")
    parser.add_argument("--platform", choices=["cloudrun", "gke"], default="cloudrun", help="Deployment platform")
    parser.add_argument("--cluster-name", default="adk-cluster", help="GKE cluster name")
    parser.add_argument("--skip-build", action="store_true", help="Skip image build")
    parser.add_argument("--secrets-file", help="JSON file path containing secrets")
    
    args = parser.parse_args()
    
    try:
        deployer = GCPDeployer(args.project_id, args.region)
        
        # Check authentication
        deployer.check_gcloud_auth()
        
        # Set project
        deployer.set_project()
        
        # Enable APIs
        deployer.enable_apis()
        
        # Create secrets
        if args.secrets_file:
            with open(args.secrets_file, 'r') as f:
                secrets = json.load(f)
            deployer.create_secrets(secrets)
        
        # Build and push image
        if not args.skip_build:
            image_tag = deployer.build_and_push_image()
        else:
            image_tag = f"{deployer.image_name}:latest"
        
        # Deploy
        if args.platform == "cloudrun":
            service_url = deployer.deploy_to_cloud_run(image_tag)
            
            # Health check
            if deployer.run_health_check(service_url):
                logger.info("Deployment successful!")
                print(f"\n🎉 Deployment completed!")
                print(f"Service URL: {service_url}")
                print(f"Health check: {service_url}/health")
                print(f"API docs: {service_url}/docs")
            else:
                logger.error("Deployment failed - health check did not pass")
                sys.exit(1)
                
        elif args.platform == "gke":
            deployer.deploy_to_gke(image_tag, args.cluster_name)
            logger.info("GKE deployment completed!")
        
        # Setup monitoring
        deployer.setup_monitoring()
        
    except Exception as e:
        logger.error(f"Deployment failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
```

---

## 📊 Monitoring and Logging

### 1. Application Monitoring

```python
# monitoring/metrics.py
from prometheus_client import Counter, Histogram, Gauge, start_http_server
from prometheus_client.core import CollectorRegistry
from typing import Dict, Any
import time
import logging
import psutil
import threading

logger = logging.getLogger(__name__)

class MetricsCollector:
    """Metrics collector"""
    
    def __init__(self, port: int = 9090):
        self.port = port
        self.registry = CollectorRegistry()
        self.metrics = self._create_metrics()
        self._system_metrics_thread = None
        self._running = False
    
    def _create_metrics(self) -> Dict[str, Any]:
        """Create monitoring metrics"""
        return {
            # Counters
            "http_requests_total": Counter(
                "adk_http_requests_total",
                "Total HTTP requests",
                ["method", "endpoint", "status_code"],
                registry=self.registry
            ),
            "agent_executions_total": Counter(
                "adk_agent_executions_total", 
                "Total agent executions",
                ["agent_name", "status"],
                registry=self.registry
            ),
            "tool_calls_total": Counter(
                "adk_tool_calls_total",
                "Total tool calls", 
                ["tool_name", "status"],
                registry=self.registry
            ),
            
            # Histograms
            "http_request_duration": Histogram(
                "adk_http_request_duration_seconds",
                "HTTP request duration",
                ["method", "endpoint"],
                registry=self.registry
            ),
            "agent_execution_duration": Histogram(
                "adk_agent_execution_duration_seconds",
                "Agent execution duration",
                ["agent_name"],
                registry=self.registry  
            ),
            "tool_execution_duration": Histogram(
                "adk_tool_execution_duration_seconds",
                "Tool execution duration",
                ["tool_name"],
                registry=self.registry
            ),
            
            # Gauges
            "active_sessions": Gauge(
                "adk_active_sessions",
                "Number of active sessions",
                registry=self.registry
            ),
            "memory_usage_bytes": Gauge(
                "adk_memory_usage_bytes", 
                "Memory usage in bytes",
                registry=self.registry
            ),
            "cpu_usage_percent": Gauge(
                "adk_cpu_usage_percent",
                "CPU usage percentage", 
                registry=self.registry
            )
        }
    
    def start_server(self):
        """Start monitoring server"""
        try:
            start_http_server(self.port, registry=self.registry)
            logger.info(f"Monitoring server started: http://localhost:{self.port}/metrics")
            
            # Start system metrics collection
            self._start_system_metrics_collection()
            
        except Exception as e:
            logger.error(f"Monitoring server startup failed: {e}")
            raise
    
    def _start_system_metrics_collection(self):
        """Start system metrics collection"""
        self._running = True
        self._system_metrics_thread = threading.Thread(
            target=self._collect_system_metrics,
            daemon=True
        )
        self._system_metrics_thread.start()
    
    def _collect_system_metrics(self):
        """Collect system metrics"""
        while self._running:
            try:
                # CPU usage
                cpu_percent = psutil.cpu_percent(interval=1)
                self.metrics["cpu_usage_percent"].set(cpu_percent)
                
                # Memory usage
                memory = psutil.virtual_memory()
                self.metrics["memory_usage_bytes"].set(memory.used)
                
            except Exception as e:
                logger.error(f"System metrics collection failed: {e}")
            
            time.sleep(10)  # Collect every 10 seconds
    
    def record_http_request(
        self, 
        method: str, 
        endpoint: str, 
        status_code: int,
        duration: float
    ):
        """Record HTTP request metrics"""
        self.metrics["http_requests_total"].labels(
            method=method,
            endpoint=endpoint, 
            status_code=status_code
        ).inc()
        
        self.metrics["http_request_duration"].labels(
            method=method,
            endpoint=endpoint
        ).observe(duration)
    
    def record_agent_execution(
        self,
        agent_name: str,
        status: str,  # success, failure, timeout
        duration: float
    ):
        """Record agent execution metrics"""
        self.metrics["agent_executions_total"].labels(
            agent_name=agent_name,
            status=status
        ).inc()
        
        self.metrics["agent_execution_duration"].labels(
            agent_name=agent_name
        ).observe(duration)
    
    def record_tool_call(
        self,
        tool_name: str, 
        status: str,
        duration: float
    ):
        """Record tool call metrics"""
        self.metrics["tool_calls_total"].labels(
            tool_name=tool_name,
            status=status
        ).inc()
        
        self.metrics["tool_execution_duration"].labels(
            tool_name=tool_name
        ).observe(duration)
    
    def set_active_sessions(self, count: int):
        """Set active session count"""
        self.metrics["active_sessions"].set(count)
    
    def stop(self):
        """Stop metrics collection"""
        self._running = False
        if self._system_metrics_thread:
            self._system_metrics_thread.join(timeout=5)

# Global metrics collector instance
metrics_collector = MetricsCollector()

# Decorator
def track_execution_time(metric_name: str, labels: Dict[str, str] = None):
    """Decorator to track execution time"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                status = "success"
                return result
            except Exception as e:
                status = "failure"
                raise
            finally:
                duration = time.time() - start_time
                
                if metric_name == "agent_execution":
                    agent_name = labels.get("agent_name", "unknown") if labels else "unknown"
                    metrics_collector.record_agent_execution(agent_name, status, duration)
                elif metric_name == "tool_call":
                    tool_name = labels.get("tool_name", "unknown") if labels else "unknown" 
                    metrics_collector.record_tool_call(tool_name, status, duration)
        
        return wrapper
    return decorator
```

### 2. Structured Logging

```python
# monitoring/logging_config.py
import logging
import logging.handlers
import json
import os
import sys
from datetime import datetime
from typing import Dict, Any, Optional
from pathlib import Path

class StructuredFormatter(logging.Formatter):
    """Structured log formatter"""
    
    def __init__(self, service_name: str = "adk-agent"):
        self.service_name = service_name
        super().__init__()
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record"""
        
        # Basic log structure
        log_entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "service": self.service_name,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        }
        
        # Add extra fields
        if hasattr(record, "extra_fields"):
            log_entry.update(record.extra_fields)
        
        # Add exception information
        if record.exc_info:
            log_entry["exception"] = {
                "type": record.exc_info[0].__name__,
                "message": str(record.exc_info[1]),
                "traceback": self.formatException(record.exc_info)
            }
        
        # Add process and thread information
        log_entry["process"] = {
            "pid": os.getpid(),
            "thread_id": record.thread,
            "thread_name": record.threadName
        }
        
        return json.dumps(log_entry, ensure_ascii=False)

class ADKLogger:
    """ADK specific logger"""
    
    def __init__(
        self,
        service_name: str = "adk-agent",
        log_level: str = "INFO",
        log_dir: Path = Path("logs"),
        enable_console: bool = True,
        enable_file: bool = True,
        enable_syslog: bool = False
    ):
        self.service_name = service_name
        self.log_level = getattr(logging, log_level.upper())
        self.log_dir = log_dir
        self.enable_console = enable_console
        self.enable_file = enable_file
        self.enable_syslog = enable_syslog
        
        self._setup_logging()
    
    def _setup_logging(self):
        """Setup logging configuration"""
        
        # Create root logger
        root_logger = logging.getLogger()
        root_logger.setLevel(self.log_level)
        
        # Clear existing handlers
        root_logger.handlers.clear()
        
        # Structured formatter
        formatter = StructuredFormatter(self.service_name)
        
        # Console handler
        if self.enable_console:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(self.log_level)
            console_handler.setFormatter(formatter)
            root_logger.addHandler(console_handler)
        
        # File handler
        if self.enable_file:
            self.log_dir.mkdir(parents=True, exist_ok=True)
            
            # Application log
            app_log_file = self.log_dir / "app.log"
            app_handler = logging.handlers.RotatingFileHandler(
                app_log_file,
                maxBytes=100*1024*1024,  # 100MB
                backupCount=5,
                encoding='utf-8'
            )
            app_handler.setLevel(self.log_level)
            app_handler.setFormatter(formatter)
            root_logger.addHandler(app_handler)
            
            # Error log
            error_log_file = self.log_dir / "error.log"
            error_handler = logging.handlers.RotatingFileHandler(
                error_log_file,
                maxBytes=50*1024*1024,  # 50MB
                backupCount=10,
                encoding='utf-8'
            )
            error_handler.setLevel(logging.ERROR)
            error_handler.setFormatter(formatter)
            root_logger.addHandler(error_handler)
        
        # Syslog handler (production environment)
        if self.enable_syslog:
            try:
                syslog_handler = logging.handlers.SysLogHandler(
                    address='/dev/log'
                )
                syslog_handler.setLevel(self.log_level)
                syslog_handler.setFormatter(formatter)
                root_logger.addHandler(syslog_handler)
            except Exception as e:
                logging.warning(f"Could not setup Syslog handler: {e}")
    
    def get_logger(self, name: str) -> logging.Logger:
        """Get named logger"""
        return logging.getLogger(name)
    
    def log_with_context(
        self, 
        level: int, 
        message: str, 
        context: Dict[str, Any] = None,
        logger_name: str = None
    ):
        """Log with context"""
        logger = logging.getLogger(logger_name) if logger_name else logging.getLogger()
        
        # Create log record
        record = logging.LogRecord(
            name=logger.name,
            level=level,
            pathname="",
            lineno=0,
            msg=message,
            args=(),
            exc_info=None
        )
        
        # Add context information
        if context:
            record.extra_fields = context
        
        # Send log record
        logger.handle(record)

# Middleware: HTTP request logging
class HTTPLoggingMiddleware:
    """HTTP request logging middleware"""
    
    def __init__(self, app, logger: ADKLogger):
        self.app = app
        self.logger = logger.get_logger("http")
    
    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            start_time = time.time()
            
            # Log request start
            request_context = {
                "method": scope["method"],
                "path": scope["path"],
                "query_string": scope["query_string"].decode(),
                "client": scope.get("client", ["unknown", 0]),
                "user_agent": dict(scope.get("headers", [])).get(b"user-agent", b"").decode()
            }
            
            self.logger.info("HTTP request started", extra={"context": request_context})
            
            # Wrap send function to capture response status
            status_code = 500
            
            async def send_wrapper(message):
                nonlocal status_code
                if message["type"] == "http.response.start":
                    status_code = message["status"]
                await send(message)
            
            try:
                await self.app(scope, receive, send_wrapper)
                
            except Exception as e:
                # Log request exception
                duration = time.time() - start_time
                error_context = {
                    **request_context,
                    "status_code": status_code,
                    "duration": duration,
                    "error": str(e)
                }
                
                self.logger.error("HTTP request failed", extra={"context": error_context}, exc_info=True)
                raise
            
            finally:
                # Log request completion
                duration = time.time() - start_time
                response_context = {
                    **request_context,
                    "status_code": status_code,
                    "duration": duration
                }
                
                log_level = logging.ERROR if status_code >= 500 else logging.WARNING if status_code >= 400 else logging.INFO
                self.logger.log(log_level, "HTTP request completed", extra={"context": response_context})
        
        else:
            await self.app(scope, receive, send)

# Global logger setup
def setup_logging(config: Dict[str, Any]) -> ADKLogger:
    """Setup global logging"""
    
    return ADKLogger(
        service_name=config.get("service_name", "adk-agent"),
        log_level=config.get("log_level", "INFO"), 
        log_dir=Path(config.get("log_dir", "logs")),
        enable_console=config.get("enable_console", True),
        enable_file=config.get("enable_file", True),
        enable_syslog=config.get("enable_syslog", False)
    )
```

### 3. Health Checks and Alerts

```python
# monitoring/health_check.py
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
from enum import Enum
import asyncio
import logging
import requests
import psutil
import time

logger = logging.getLogger(__name__)

class HealthStatus(Enum):
    """Health status enumeration"""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"

@dataclass
class HealthCheckResult:
    """Health check result"""
    name: str
    status: HealthStatus
    message: str
    timestamp: datetime
    duration: float
    details: Dict[str, Any] = None

class HealthChecker:
    """Health checker"""
    
    def __init__(self):
        self.checks: Dict[str, callable] = {}
        self.last_results: Dict[str, HealthCheckResult] = {}
    
    def register_check(self, name: str, check_func: callable):
        """Register health check"""
        self.checks[name] = check_func
    
    async def run_check(self, name: str) -> HealthCheckResult:
        """Run single health check"""
        start_time = time.time()
        
        try:
            check_func = self.checks.get(name)
            if not check_func:
                return HealthCheckResult(
                    name=name,
                    status=HealthStatus.UNKNOWN,
                    message="Check function not found",
                    timestamp=datetime.now(),
                    duration=0
                )
            
            # Execute check
            if asyncio.iscoroutinefunction(check_func):
                result = await check_func()
            else:
                result = check_func()
            
            duration = time.time() - start_time
            
            # Parse result
            if isinstance(result, bool):
                status = HealthStatus.HEALTHY if result else HealthStatus.UNHEALTHY
                message = "OK" if result else "Check failed"
                details = None
            elif isinstance(result, dict):
                status = HealthStatus(result.get("status", "unknown"))
                message = result.get("message", "")
                details = result.get("details")
            else:
                status = HealthStatus.UNKNOWN
                message = str(result)
                details = None
            
            check_result = HealthCheckResult(
                name=name,
                status=status,
                message=message,
                timestamp=datetime.now(),
                duration=duration,
                details=details
            )
            
            self.last_results[name] = check_result
            return check_result
            
        except Exception as e:
            duration = time.time() - start_time
            
            error_result = HealthCheckResult(
                name=name,
                status=HealthStatus.UNHEALTHY,
                message=f"Check error: {str(e)}",
                timestamp=datetime.now(),
                duration=duration,
                details={"error": str(e)}
            )
            
            self.last_results[name] = error_result
            return error_result
    
    async def run_all_checks(self) -> Dict[str, HealthCheckResult]:
        """Run all health checks"""
        tasks = []
        for name in self.checks:
            tasks.append(self.run_check(name))
        
        results = await asyncio.gather(*tasks)
        
        return {result.name: result for result in results}
    
    def get_overall_status(self, results: Dict[str, HealthCheckResult]) -> HealthStatus:
        """Get overall health status"""
        if not results:
            return HealthStatus.UNKNOWN
        
        statuses = [result.status for result in results.values()]
        
        if any(status == HealthStatus.UNHEALTHY for status in statuses):
            return HealthStatus.UNHEALTHY
        elif any(status == HealthStatus.DEGRADED for status in statuses):
            return HealthStatus.DEGRADED
        elif any(status == HealthStatus.UNKNOWN for status in statuses):
            return HealthStatus.UNKNOWN
        else:
            return HealthStatus.HEALTHY

# Predefined health checks
class StandardHealthChecks:
    """Standard health checks"""
    
    @staticmethod
    def system_resources() -> Dict[str, Any]:
        """System resource check"""
        try:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # Memory usage
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            
            # Disk usage
            disk = psutil.disk_usage('/')
            disk_percent = (disk.used / disk.total) * 100
            
            # Determine status
            if cpu_percent > 90 or memory_percent > 90 or disk_percent > 90:
                status = "unhealthy"
                message = "High resource usage"
            elif cpu_percent > 70 or memory_percent > 70 or disk_percent > 70:
                status = "degraded" 
                message = "Moderate resource usage"
            else:
                status = "healthy"
                message = "Resource usage normal"
            
            return {
                "status": status,
                "message": message,
                "details": {
                    "cpu_percent": cpu_percent,
                    "memory_percent": memory_percent,
                    "disk_percent": disk_percent
                }
            }
            
        except Exception as e:
            return {
                "status": "unhealthy",
                "message": f"Failed to check system resources: {e}"
            }
    
    @staticmethod
    async def database_connection(database_url: str) -> Dict[str, Any]:
        """Database connection check"""
        try:
            # Here you should implement actual database connection test
            # For example, execute a simple SELECT 1 query
            
            start_time = time.time()
            # Simulate database query
            await asyncio.sleep(0.1)  # Simulate query time
            query_time = time.time() - start_time
            
            if query_time > 5.0:
                return {
                    "status": "unhealthy",
                    "message": "Database query timeout",
                    "details": {"query_time": query_time}
                }
            elif query_time > 1.0:
                return {
                    "status": "degraded",
                    "message": "Slow database response",
                    "details": {"query_time": query_time}
                }
            else:
                return {
                    "status": "healthy",
                    "message": "Database connection OK",
                    "details": {"query_time": query_time}
                }
                
        except Exception as e:
            return {
                "status": "unhealthy",
                "message": f"Database connection failed: {e}"
            }
    
    @staticmethod
    async def external_api_check(api_url: str, timeout: int = 10) -> Dict[str, Any]:
        """External API check"""
        try:
            start_time = time.time()
            
            async with asyncio.timeout(timeout):
                # Here you should implement actual API call
                response = requests.get(api_url, timeout=timeout)
                
            response_time = time.time() - start_time
            
            if response.status_code == 200:
                if response_time > 5.0:
                    status = "degraded"
                    message = "Slow API response"
                else:
                    status = "healthy"
                    message = "API responding normally"
            else:
                status = "unhealthy" 
                message = f"API returned {response.status_code}"
            
            return {
                "status": status,
                "message": message,
                "details": {
                    "status_code": response.status_code,
                    "response_time": response_time
                }
            }
            
        except asyncio.TimeoutError:
            return {
                "status": "unhealthy",
                "message": "API request timeout"
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "message": f"API check failed: {e}"
            }

# Global health checker
health_checker = HealthChecker()

def setup_health_checks(config: Dict[str, Any]):
    """Setup health checks"""
    
    # Register standard checks
    health_checker.register_check("system_resources", StandardHealthChecks.system_resources)
    
    # Register database check
    if config.get("database_url"):
        health_checker.register_check(
            "database", 
            lambda: StandardHealthChecks.database_connection(config["database_url"])
        )
    
    # Register external API check
    external_apis = config.get("external_apis", [])
    for api_config in external_apis:
        health_checker.register_check(
            f"api_{api_config['name']}",
            lambda url=api_config["url"]: StandardHealthChecks.external_api_check(url)
        )
```

This deployment guide covers the complete deployment process from local development to production environments, including containerization, cloud deployment, monitoring, and maintenance aspects, providing developers with comprehensive guidance for building reliable and scalable ADK applications.