# ADK 部署指南

> Agent Development Kit 生產部署完整指南

## 📑 目錄

1. [部署概覽](#-部署概覽)
2. [環境配置](#-環境配置)
3. [容器化部署](#-容器化部署)
4. [雲端部署](#-雲端部署)
5. [監控與日誌](#-監控與日誌)
6. [擴展與維護](#-擴展與維護)

---

## 🚀 部署概覽

### 部署架構層次

```mermaid
graph TB
    subgraph "用戶層 (User Layer)"
        A[Web UI]
        B[Mobile App]
        C[API Clients]
    end
    
    subgraph "負載均衡層 (Load Balancer)"
        D[Load Balancer]
        E[API Gateway]
    end
    
    subgraph "應用層 (Application Layer)"
        F[ADK Agent Service 1]
        G[ADK Agent Service 2]
        H[ADK Agent Service N]
    end
    
    subgraph "中間件層 (Middleware Layer)"
        I[Redis Cache]
        J[Message Queue]
        K[Session Store]
    end
    
    subgraph "數據層 (Data Layer)"
        L[PostgreSQL]
        M[BigQuery]
        N[Cloud Storage]
    end
    
    subgraph "基礎設施層 (Infrastructure)"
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

### 部署選項比較

| 部署方式 | 適用場景 | 優點 | 缺點 | 複雜度 |
|---------|---------|------|------|--------|
| **本地開發** | 開發測試 | 快速迭代、成本低 | 不適合生產、單點故障 | ⭐ |
| **單機部署** | 小型應用 | 簡單、成本低 | 無擴展性、單點故障 | ⭐⭐ |
| **容器部署** | 中型應用 | 可移植、易管理 | 需要容器技術 | ⭐⭐⭐ |
| **Kubernetes** | 大型應用 | 高可用、自動擴展 | 複雜度高 | ⭐⭐⭐⭐ |
| **雲端託管** | 企業級應用 | 完全託管、高可靠 | 成本較高、雲端綁定 | ⭐⭐⭐⭐⭐ |

---

## ⚙️ 環境配置

### 1. 系統需求

#### 最低硬體需求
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

#### 推薦生產環境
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

### 2. 環境變數配置

```python
# deployment/config/environment.py
import os
from typing import Dict, Any
from dataclasses import dataclass

@dataclass
class EnvironmentConfig:
    """環境配置類別"""
    
    # 基本配置
    environment: str = "development"  # development, staging, production
    debug: bool = False
    log_level: str = "INFO"
    
    # 應用配置
    app_name: str = "adk-agent-service"
    app_version: str = "1.0.0"
    port: int = 8000
    workers: int = 4
    
    # Google Cloud 配置
    project_id: str = ""
    region: str = "us-central1"
    credentials_path: str = ""
    
    # Vertex AI 配置
    vertex_ai_location: str = "us-central1"
    model_name: str = "gemini-pro"
    
    # 資料庫配置
    database_url: str = ""
    redis_url: str = ""
    
    # 安全配置
    secret_key: str = ""
    allowed_hosts: list = None
    cors_origins: list = None
    
    # 監控配置
    enable_metrics: bool = True
    metrics_port: int = 9090
    jaeger_endpoint: str = ""
    
    def __post_init__(self):
        if self.allowed_hosts is None:
            self.allowed_hosts = ["localhost", "127.0.0.1"]
        if self.cors_origins is None:
            self.cors_origins = ["http://localhost:3000"]

def load_config_from_env() -> EnvironmentConfig:
    """從環境變數載入配置"""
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

# 配置驗證
def validate_config(config: EnvironmentConfig) -> List[str]:
    """驗證配置有效性"""
    errors = []
    
    # 必要配置檢查
    if not config.project_id:
        errors.append("GOOGLE_CLOUD_PROJECT is required")
    
    if not config.secret_key and config.environment == "production":
        errors.append("SECRET_KEY is required for production")
    
    if not config.database_url and config.environment != "development":
        errors.append("DATABASE_URL is required for non-development environments")
    
    # 數值範圍檢查
    if config.port < 1024 or config.port > 65535:
        errors.append("PORT must be between 1024 and 65535")
    
    if config.workers < 1 or config.workers > 32:
        errors.append("WORKERS must be between 1 and 32")
    
    return errors
```

### 3. 配置管理

```python
# deployment/config/config_manager.py
import yaml
import json
from pathlib import Path
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_dir: Path = None):
        self.config_dir = config_dir or Path("config")
        self.config_cache: Dict[str, Any] = {}
    
    def load_config_file(self, config_name: str, config_type: str = "yaml") -> Dict[str, Any]:
        """載入配置文件"""
        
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
        """獲取部署配置"""
        
        # 載入基礎配置
        base_config = self.load_config_file("base")
        
        # 載入環境特定配置
        env_config = self.load_config_file(environment)
        
        # 合併配置（環境配置覆蓋基礎配置）
        deployment_config = self.merge_configs(base_config, env_config)
        
        return deployment_config
    
    def merge_configs(self, base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
        """合併配置字典"""
        result = base.copy()
        
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self.merge_configs(result[key], value)
            else:
                result[key] = value
        
        return result
    
    def save_config(self, config: Dict[str, Any], config_name: str, config_type: str = "yaml"):
        """儲存配置到文件"""
        
        if config_type == "yaml":
            config_file = self.config_dir / f"{config_name}.yaml"
            with open(config_file, 'w', encoding='utf-8') as f:
                yaml.dump(config, f, default_flow_style=False, allow_unicode=True, indent=2)
        
        elif config_type == "json":
            config_file = self.config_dir / f"{config_name}.json"
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
        
        # 清除快取
        if config_name in self.config_cache:
            del self.config_cache[config_name]

# 配置範本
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

## 🐳 容器化部署

### 1. Dockerfile

```dockerfile
# deployment/docker/Dockerfile
FROM python:3.11-slim

# 設置工作目錄
WORKDIR /app

# 設置環境變數
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# 安裝系統依賴
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# 升級 pip
RUN pip install --upgrade pip

# 複製需求檔案
COPY requirements.txt requirements-dev.txt ./

# 安裝 Python 依賴（分層優化）
RUN pip install --no-cache-dir -r requirements.txt

# 複製應用程式碼
COPY . .

# 創建非特權用戶
RUN useradd --create-home --shell /bin/bash adk-user && \
    chown -R adk-user:adk-user /app
USER adk-user

# 健康檢查
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# 暴露端口
EXPOSE 8000 9090

# 啟動命令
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

  # PostgreSQL 資料庫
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

  # Redis 快取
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

  # Nginx 反向代理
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

  # Prometheus 監控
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

  # Grafana 儀表板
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

### 3. 多階段建構最佳化

```dockerfile
# deployment/docker/Dockerfile.optimized
# 多階段建構 Dockerfile - 最佳化版本

# 階段 1: 建構階段
FROM python:3.11-slim as builder

WORKDIR /app

# 安裝建構依賴
RUN apt-get update && apt-get install -y \
    build-essential \
    git \
    && rm -rf /var/lib/apt/lists/*

# 複製需求檔案
COPY requirements.txt .

# 建構輪子檔案
RUN pip wheel --no-cache-dir --no-deps --wheel-dir /app/wheels -r requirements.txt

# 階段 2: 運行階段
FROM python:3.11-slim

WORKDIR /app

# 只安裝運行時依賴
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# 從建構階段複製輪子檔案
COPY --from=builder /app/wheels /wheels
COPY requirements.txt .

# 安裝 Python 依賴（使用預建構的輪子）
RUN pip install --no-cache-dir --no-index --find-links /wheels -r requirements.txt \
    && rm -rf /wheels

# 複製應用程式碼
COPY src/ ./src/
COPY config/ ./config/
COPY main.py .

# 創建非特權用戶
RUN useradd --create-home --shell /bin/bash --uid 1000 adk-user && \
    chown -R adk-user:adk-user /app
USER adk-user

# 健康檢查
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# 多層標籤
LABEL maintainer="your-team@company.com" \
      version="1.0.0" \
      description="ADK Agent Service" \
      org.opencontainers.image.source="https://github.com/your-org/adk-agent"

# 暴露端口
EXPOSE 8000

# 啟動命令
ENTRYPOINT ["python", "main.py"]
```

### 4. 容器部署腳本

```bash
#!/bin/bash
# deployment/scripts/deploy-docker.sh

set -e

# 顏色定義
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 配置變數
DOCKER_COMPOSE_FILE="deployment/docker/docker-compose.yml"
ENV_FILE=".env"
SERVICE_NAME="adk-agent"

# 輔助函數
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 檢查 Docker 和 Docker Compose
check_requirements() {
    log_info "檢查系統需求..."
    
    if ! command -v docker &> /dev/null; then
        log_error "Docker 未安裝"
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        log_error "Docker Compose 未安裝"
        exit 1
    fi
    
    log_info "系統需求檢查完成"
}

# 檢查環境變數
check_environment() {
    log_info "檢查環境變數..."
    
    if [[ ! -f "$ENV_FILE" ]]; then
        log_warn "未找到 .env 文件，創建範本..."
        cat > "$ENV_FILE" << EOF
# Google Cloud 配置
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_APPLICATION_CREDENTIALS=./credentials/service-account.json

# 資料庫配置
POSTGRES_PASSWORD=secure-password-here
REDIS_PASSWORD=secure-redis-password

# 應用配置
SECRET_KEY=your-secret-key-here
ENVIRONMENT=production
DEBUG=false

# 監控配置
GRAFANA_PASSWORD=secure-grafana-password
EOF
        log_warn "請編輯 $ENV_FILE 文件並設置正確的值"
        exit 1
    fi
    
    # 載入環境變數
    source "$ENV_FILE"
    
    # 檢查必要變數
    required_vars=("GOOGLE_CLOUD_PROJECT" "SECRET_KEY")
    for var in "${required_vars[@]}"; do
        if [[ -z "${!var}" ]]; then
            log_error "環境變數 $var 未設置"
            exit 1
        fi
    done
    
    log_info "環境變數檢查完成"
}

# 建構映像
build_images() {
    log_info "建構 Docker 映像..."
    
    docker-compose -f "$DOCKER_COMPOSE_FILE" build --no-cache
    
    if [[ $? -eq 0 ]]; then
        log_info "映像建構完成"
    else
        log_error "映像建構失敗"
        exit 1
    fi
}

# 啟動服務
start_services() {
    log_info "啟動服務..."
    
    # 啟動基礎設施服務（資料庫、快取）
    log_info "啟動基礎設施服務..."
    docker-compose -f "$DOCKER_COMPOSE_FILE" up -d postgres redis
    
    # 等待資料庫準備就緒
    log_info "等待資料庫準備就緒..."
    sleep 10
    
    # 啟動所有服務
    log_info "啟動所有服務..."
    docker-compose -f "$DOCKER_COMPOSE_FILE" up -d
    
    # 檢查服務狀態
    sleep 5
    check_service_health
}

# 檢查服務健康狀態
check_service_health() {
    log_info "檢查服務健康狀態..."
    
    # 檢查主要服務
    if curl -f http://localhost:8000/health > /dev/null 2>&1; then
        log_info "ADK Agent 服務運行正常"
    else
        log_error "ADK Agent 服務未響應"
        show_service_logs
        exit 1
    fi
    
    # 檢查監控服務
    if curl -f http://localhost:9091/api/v1/status/config > /dev/null 2>&1; then
        log_info "Prometheus 監控運行正常"
    else
        log_warn "Prometheus 監控未響應"
    fi
    
    log_info "服務健康檢查完成"
}

# 顯示服務日誌
show_service_logs() {
    log_info "顯示服務日誌..."
    docker-compose -f "$DOCKER_COMPOSE_FILE" logs --tail=50 "$SERVICE_NAME"
}

# 停止服務
stop_services() {
    log_info "停止服務..."
    docker-compose -f "$DOCKER_COMPOSE_FILE" down
    log_info "服務已停止"
}

# 清理資源
cleanup() {
    log_info "清理資源..."
    docker-compose -f "$DOCKER_COMPOSE_FILE" down -v --remove-orphans
    docker image prune -f
    log_info "清理完成"
}

# 顯示服務狀態
show_status() {
    log_info "服務狀態："
    docker-compose -f "$DOCKER_COMPOSE_FILE" ps
    
    log_info "服務 URL："
    echo "  ADK Agent API: http://localhost:8000"
    echo "  健康檢查: http://localhost:8000/health"
    echo "  API 文檔: http://localhost:8000/docs"
    echo "  Prometheus: http://localhost:9091"
    echo "  Grafana: http://localhost:3000 (admin/admin)"
}

# 主函數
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
            echo "使用方法: $0 {build|start|stop|restart|status|logs|health|cleanup}"
            echo ""
            echo "命令說明："
            echo "  build   - 建構 Docker 映像"
            echo "  start   - 啟動所有服務"
            echo "  stop    - 停止所有服務"
            echo "  restart - 重啟所有服務"
            echo "  status  - 顯示服務狀態"
            echo "  logs    - 顯示服務日誌"
            echo "  health  - 檢查服務健康狀態"
            echo "  cleanup - 清理所有資源"
            exit 1
            ;;
    esac
}

# 執行主函數
main "$@"
```

---

## ☁️ 雲端部署

### 1. Google Cloud Platform 部署

#### Cloud Run 部署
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

#### GKE 部署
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

### 2. 自動化部署腳本

```python
# deployment/scripts/deploy-gcp.py
#!/usr/bin/env python3
"""
Google Cloud Platform 自動化部署腳本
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

# 設置日誌
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class GCPDeployer:
    """GCP 部署器"""
    
    def __init__(self, project_id: str, region: str = "us-central1"):
        self.project_id = project_id
        self.region = region
        self.image_name = f"gcr.io/{project_id}/adk-agent"
        
    def run_command(self, command: List[str], check: bool = True) -> subprocess.CompletedProcess:
        """執行命令"""
        logger.info(f"執行命令: {' '.join(command)}")
        
        try:
            result = subprocess.run(
                command,
                check=check,
                capture_output=True,
                text=True
            )
            
            if result.stdout:
                logger.info(f"輸出: {result.stdout}")
            
            return result
        
        except subprocess.CalledProcessError as e:
            logger.error(f"命令執行失敗: {e}")
            logger.error(f"錯誤輸出: {e.stderr}")
            raise
    
    def check_gcloud_auth(self):
        """檢查 gcloud 認證"""
        try:
            result = self.run_command(["gcloud", "auth", "list", "--format=json"])
            accounts = json.loads(result.stdout)
            
            active_accounts = [acc for acc in accounts if acc.get("status") == "ACTIVE"]
            if not active_accounts:
                raise Exception("未找到活躍的 gcloud 帳戶")
            
            logger.info(f"已認證帳戶: {active_accounts[0]['account']}")
            
        except Exception as e:
            logger.error(f"gcloud 認證檢查失敗: {e}")
            logger.info("請執行: gcloud auth login")
            raise
    
    def set_project(self):
        """設置 GCP 專案"""
        self.run_command(["gcloud", "config", "set", "project", self.project_id])
        logger.info(f"已設置專案: {self.project_id}")
    
    def enable_apis(self):
        """啟用必要的 API"""
        apis = [
            "cloudbuild.googleapis.com",
            "run.googleapis.com",
            "container.googleapis.com",
            "containerregistry.googleapis.com",
            "sql-component.googleapis.com",
            "secretmanager.googleapis.com"
        ]
        
        for api in apis:
            logger.info(f"啟用 API: {api}")
            self.run_command([
                "gcloud", "services", "enable", api,
                "--project", self.project_id
            ])
    
    def build_and_push_image(self, dockerfile_path: str = "deployment/docker/Dockerfile"):
        """建構並推送容器映像"""
        # 建構映像
        tag = f"{self.image_name}:latest"
        build_tag = f"{self.image_name}:{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        
        logger.info(f"建構映像: {tag}")
        self.run_command([
            "docker", "build",
            "-f", dockerfile_path,
            "-t", tag,
            "-t", build_tag,
            "."
        ])
        
        # 推送映像
        logger.info(f"推送映像: {tag}")
        self.run_command(["docker", "push", tag])
        self.run_command(["docker", "push", build_tag])
        
        return tag
    
    def create_secrets(self, secrets: Dict[str, str]):
        """創建 Secret Manager 密鑰"""
        for secret_name, secret_value in secrets.items():
            logger.info(f"創建密鑰: {secret_name}")
            
            # 檢查密鑰是否存在
            try:
                self.run_command([
                    "gcloud", "secrets", "describe", secret_name,
                    "--project", self.project_id
                ])
                logger.info(f"密鑰 {secret_name} 已存在，更新版本")
                
                # 更新密鑰版本
                result = subprocess.run([
                    "gcloud", "secrets", "versions", "add", secret_name,
                    "--data-file=-",
                    "--project", self.project_id
                ], input=secret_value, text=True, capture_output=True)
                
            except subprocess.CalledProcessError:
                logger.info(f"創建新密鑰: {secret_name}")
                
                # 創建新密鑰
                self.run_command([
                    "gcloud", "secrets", "create", secret_name,
                    "--project", self.project_id
                ])
                
                # 添加密鑰值
                result = subprocess.run([
                    "gcloud", "secrets", "versions", "add", secret_name,
                    "--data-file=-",
                    "--project", self.project_id
                ], input=secret_value, text=True, capture_output=True)
    
    def deploy_to_cloud_run(self, image_tag: str, service_name: str = "adk-agent-service"):
        """部署到 Cloud Run"""
        logger.info(f"部署到 Cloud Run: {service_name}")
        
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
        
        # 獲取服務 URL
        url_result = self.run_command([
            "gcloud", "run", "services", "describe", service_name,
            "--platform", "managed",
            "--region", self.region,
            "--format", "value(status.url)",
            "--project", self.project_id
        ])
        
        service_url = url_result.stdout.strip()
        logger.info(f"服務部署完成: {service_url}")
        
        return service_url
    
    def deploy_to_gke(self, image_tag: str, cluster_name: str = "adk-cluster"):
        """部署到 GKE"""
        logger.info(f"部署到 GKE 叢集: {cluster_name}")
        
        # 獲取 GKE 憑證
        self.run_command([
            "gcloud", "container", "clusters", "get-credentials", cluster_name,
            "--region", self.region,
            "--project", self.project_id
        ])
        
        # 更新部署文件中的映像標籤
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
        
        # 應用部署
        with open("temp-deployment.yaml", 'w') as f:
            yaml.dump_all(updated_yamls, f)
        
        self.run_command(["kubectl", "apply", "-f", "temp-deployment.yaml"])
        
        # 清理臨時文件
        os.remove("temp-deployment.yaml")
        
        logger.info("GKE 部署完成")
    
    def setup_monitoring(self):
        """設置監控"""
        logger.info("設置監控...")
        
        # 這裡可以添加 Google Cloud Monitoring 的設置
        # 例如創建監控策略、警報等
        
        logger.info("監控設置完成")
    
    def run_health_check(self, service_url: str):
        """執行健康檢查"""
        import requests
        import time
        
        health_url = f"{service_url}/health"
        max_retries = 10
        retry_delay = 30
        
        for attempt in range(max_retries):
            try:
                logger.info(f"健康檢查 ({attempt + 1}/{max_retries}): {health_url}")
                response = requests.get(health_url, timeout=10)
                
                if response.status_code == 200:
                    logger.info("健康檢查通過！")
                    return True
                else:
                    logger.warning(f"健康檢查失敗: HTTP {response.status_code}")
                    
            except requests.RequestException as e:
                logger.warning(f"健康檢查錯誤: {e}")
            
            if attempt < max_retries - 1:
                logger.info(f"等待 {retry_delay} 秒後重試...")
                time.sleep(retry_delay)
        
        logger.error("健康檢查失敗！")
        return False

def main():
    parser = argparse.ArgumentParser(description="ADK Agent GCP 部署工具")
    parser.add_argument("--project-id", required=True, help="GCP 專案 ID")
    parser.add_argument("--region", default="us-central1", help="GCP 區域")
    parser.add_argument("--platform", choices=["cloudrun", "gke"], default="cloudrun", help="部署平台")
    parser.add_argument("--cluster-name", default="adk-cluster", help="GKE 叢集名稱")
    parser.add_argument("--skip-build", action="store_true", help="跳過映像建構")
    parser.add_argument("--secrets-file", help="包含密鑰的 JSON 文件路徑")
    
    args = parser.parse_args()
    
    try:
        deployer = GCPDeployer(args.project_id, args.region)
        
        # 檢查認證
        deployer.check_gcloud_auth()
        
        # 設置專案
        deployer.set_project()
        
        # 啟用 API
        deployer.enable_apis()
        
        # 創建密鑰
        if args.secrets_file:
            with open(args.secrets_file, 'r') as f:
                secrets = json.load(f)
            deployer.create_secrets(secrets)
        
        # 建構並推送映像
        if not args.skip_build:
            image_tag = deployer.build_and_push_image()
        else:
            image_tag = f"{deployer.image_name}:latest"
        
        # 部署
        if args.platform == "cloudrun":
            service_url = deployer.deploy_to_cloud_run(image_tag)
            
            # 健康檢查
            if deployer.run_health_check(service_url):
                logger.info("部署成功！")
                print(f"\n🎉 部署完成！")
                print(f"服務 URL: {service_url}")
                print(f"健康檢查: {service_url}/health")
                print(f"API 文檔: {service_url}/docs")
            else:
                logger.error("部署失敗 - 健康檢查不通過")
                sys.exit(1)
                
        elif args.platform == "gke":
            deployer.deploy_to_gke(image_tag, args.cluster_name)
            logger.info("GKE 部署完成！")
        
        # 設置監控
        deployer.setup_monitoring()
        
    except Exception as e:
        logger.error(f"部署失敗: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
```

---

## 📊 監控與日誌

### 1. 應用監控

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
    """指標收集器"""
    
    def __init__(self, port: int = 9090):
        self.port = port
        self.registry = CollectorRegistry()
        self.metrics = self._create_metrics()
        self._system_metrics_thread = None
        self._running = False
    
    def _create_metrics(self) -> Dict[str, Any]:
        """創建監控指標"""
        return {
            # 計數器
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
            
            # 直方圖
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
            
            # 計量器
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
        """啟動監控服務器"""
        try:
            start_http_server(self.port, registry=self.registry)
            logger.info(f"監控服務器啟動: http://localhost:{self.port}/metrics")
            
            # 啟動系統指標收集
            self._start_system_metrics_collection()
            
        except Exception as e:
            logger.error(f"監控服務器啟動失敗: {e}")
            raise
    
    def _start_system_metrics_collection(self):
        """啟動系統指標收集"""
        self._running = True
        self._system_metrics_thread = threading.Thread(
            target=self._collect_system_metrics,
            daemon=True
        )
        self._system_metrics_thread.start()
    
    def _collect_system_metrics(self):
        """收集系統指標"""
        while self._running:
            try:
                # CPU 使用率
                cpu_percent = psutil.cpu_percent(interval=1)
                self.metrics["cpu_usage_percent"].set(cpu_percent)
                
                # 記憶體使用量
                memory = psutil.virtual_memory()
                self.metrics["memory_usage_bytes"].set(memory.used)
                
            except Exception as e:
                logger.error(f"系統指標收集失敗: {e}")
            
            time.sleep(10)  # 每10秒收集一次
    
    def record_http_request(
        self, 
        method: str, 
        endpoint: str, 
        status_code: int,
        duration: float
    ):
        """記錄 HTTP 請求指標"""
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
        """記錄 Agent 執行指標"""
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
        """記錄工具調用指標"""
        self.metrics["tool_calls_total"].labels(
            tool_name=tool_name,
            status=status
        ).inc()
        
        self.metrics["tool_execution_duration"].labels(
            tool_name=tool_name
        ).observe(duration)
    
    def set_active_sessions(self, count: int):
        """設置活躍會話數"""
        self.metrics["active_sessions"].set(count)
    
    def stop(self):
        """停止指標收集"""
        self._running = False
        if self._system_metrics_thread:
            self._system_metrics_thread.join(timeout=5)

# 全域指標收集器實例
metrics_collector = MetricsCollector()

# 裝飾器
def track_execution_time(metric_name: str, labels: Dict[str, str] = None):
    """追蹤執行時間的裝飾器"""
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

### 2. 結構化日誌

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
    """結構化日誌格式化器"""
    
    def __init__(self, service_name: str = "adk-agent"):
        self.service_name = service_name
        super().__init__()
    
    def format(self, record: logging.LogRecord) -> str:
        """格式化日誌記錄"""
        
        # 基本日誌結構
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
        
        # 添加額外欄位
        if hasattr(record, "extra_fields"):
            log_entry.update(record.extra_fields)
        
        # 添加異常資訊
        if record.exc_info:
            log_entry["exception"] = {
                "type": record.exc_info[0].__name__,
                "message": str(record.exc_info[1]),
                "traceback": self.formatException(record.exc_info)
            }
        
        # 添加處理序和執行緒資訊
        log_entry["process"] = {
            "pid": os.getpid(),
            "thread_id": record.thread,
            "thread_name": record.threadName
        }
        
        return json.dumps(log_entry, ensure_ascii=False)

class ADKLogger:
    """ADK 專用日誌器"""
    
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
        """設置日誌配置"""
        
        # 創建根日誌器
        root_logger = logging.getLogger()
        root_logger.setLevel(self.log_level)
        
        # 清除現有處理器
        root_logger.handlers.clear()
        
        # 結構化格式化器
        formatter = StructuredFormatter(self.service_name)
        
        # 控制台處理器
        if self.enable_console:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(self.log_level)
            console_handler.setFormatter(formatter)
            root_logger.addHandler(console_handler)
        
        # 文件處理器
        if self.enable_file:
            self.log_dir.mkdir(parents=True, exist_ok=True)
            
            # 應用日誌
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
            
            # 錯誤日誌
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
        
        # Syslog 處理器（生產環境）
        if self.enable_syslog:
            try:
                syslog_handler = logging.handlers.SysLogHandler(
                    address='/dev/log'
                )
                syslog_handler.setLevel(self.log_level)
                syslog_handler.setFormatter(formatter)
                root_logger.addHandler(syslog_handler)
            except Exception as e:
                logging.warning(f"無法設置 Syslog 處理器: {e}")
    
    def get_logger(self, name: str) -> logging.Logger:
        """獲取具名日誌器"""
        return logging.getLogger(name)
    
    def log_with_context(
        self, 
        level: int, 
        message: str, 
        context: Dict[str, Any] = None,
        logger_name: str = None
    ):
        """帶上下文的日誌記錄"""
        logger = logging.getLogger(logger_name) if logger_name else logging.getLogger()
        
        # 創建日誌記錄
        record = logging.LogRecord(
            name=logger.name,
            level=level,
            pathname="",
            lineno=0,
            msg=message,
            args=(),
            exc_info=None
        )
        
        # 添加上下文資訊
        if context:
            record.extra_fields = context
        
        # 發送日誌記錄
        logger.handle(record)

# 中間件：HTTP 請求日誌
class HTTPLoggingMiddleware:
    """HTTP 請求日誌中間件"""
    
    def __init__(self, app, logger: ADKLogger):
        self.app = app
        self.logger = logger.get_logger("http")
    
    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            start_time = time.time()
            
            # 記錄請求開始
            request_context = {
                "method": scope["method"],
                "path": scope["path"],
                "query_string": scope["query_string"].decode(),
                "client": scope.get("client", ["unknown", 0]),
                "user_agent": dict(scope.get("headers", [])).get(b"user-agent", b"").decode()
            }
            
            self.logger.info("HTTP request started", extra={"context": request_context})
            
            # 包裝發送函數以捕獲響應狀態
            status_code = 500
            
            async def send_wrapper(message):
                nonlocal status_code
                if message["type"] == "http.response.start":
                    status_code = message["status"]
                await send(message)
            
            try:
                await self.app(scope, receive, send_wrapper)
                
            except Exception as e:
                # 記錄請求異常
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
                # 記錄請求完成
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

# 全域日誌器設置
def setup_logging(config: Dict[str, Any]) -> ADKLogger:
    """設置全域日誌"""
    
    return ADKLogger(
        service_name=config.get("service_name", "adk-agent"),
        log_level=config.get("log_level", "INFO"), 
        log_dir=Path(config.get("log_dir", "logs")),
        enable_console=config.get("enable_console", True),
        enable_file=config.get("enable_file", True),
        enable_syslog=config.get("enable_syslog", False)
    )
```

### 3. 健康檢查與警報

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
    """健康狀態枚舉"""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"

@dataclass
class HealthCheckResult:
    """健康檢查結果"""
    name: str
    status: HealthStatus
    message: str
    timestamp: datetime
    duration: float
    details: Dict[str, Any] = None

class HealthChecker:
    """健康檢查器"""
    
    def __init__(self):
        self.checks: Dict[str, callable] = {}
        self.last_results: Dict[str, HealthCheckResult] = {}
    
    def register_check(self, name: str, check_func: callable):
        """註冊健康檢查"""
        self.checks[name] = check_func
    
    async def run_check(self, name: str) -> HealthCheckResult:
        """執行單個健康檢查"""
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
            
            # 執行檢查
            if asyncio.iscoroutinefunction(check_func):
                result = await check_func()
            else:
                result = check_func()
            
            duration = time.time() - start_time
            
            # 解析結果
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
        """執行所有健康檢查"""
        tasks = []
        for name in self.checks:
            tasks.append(self.run_check(name))
        
        results = await asyncio.gather(*tasks)
        
        return {result.name: result for result in results}
    
    def get_overall_status(self, results: Dict[str, HealthCheckResult]) -> HealthStatus:
        """獲取整體健康狀態"""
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

# 預定義健康檢查
class StandardHealthChecks:
    """標準健康檢查"""
    
    @staticmethod
    def system_resources() -> Dict[str, Any]:
        """系統資源檢查"""
        try:
            # CPU 使用率
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # 記憶體使用率
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            
            # 磁碟使用率
            disk = psutil.disk_usage('/')
            disk_percent = (disk.used / disk.total) * 100
            
            # 判斷狀態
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
        """資料庫連接檢查"""
        try:
            # 這裡應該實作實際的資料庫連接測試
            # 例如執行簡單的 SELECT 1 查詢
            
            start_time = time.time()
            # 模擬資料庫查詢
            await asyncio.sleep(0.1)  # 模擬查詢時間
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
        """外部 API 檢查"""
        try:
            start_time = time.time()
            
            async with asyncio.timeout(timeout):
                # 這裡應該實作實際的 API 調用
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

# 全域健康檢查器
health_checker = HealthChecker()

def setup_health_checks(config: Dict[str, Any]):
    """設置健康檢查"""
    
    # 註冊標準檢查
    health_checker.register_check("system_resources", StandardHealthChecks.system_resources)
    
    # 註冊資料庫檢查
    if config.get("database_url"):
        health_checker.register_check(
            "database", 
            lambda: StandardHealthChecks.database_connection(config["database_url"])
        )
    
    # 註冊外部 API 檢查
    external_apis = config.get("external_apis", [])
    for api_config in external_apis:
        health_checker.register_check(
            f"api_{api_config['name']}",
            lambda url=api_config["url"]: StandardHealthChecks.external_api_check(url)
        )
```

這個部署指南涵蓋了從本地開發到生產環境的完整部署流程，包括容器化、雲端部署、監控和維護等各個方面，為開發者提供了構建可靠、可擴展 ADK 應用的完整指導。