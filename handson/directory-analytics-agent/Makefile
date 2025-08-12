# Directory Analytics Agent - Makefile
# 簡化常用操作的 Makefile

.PHONY: help install test run clean setup-ollama health interactive analyze format lint check-deps

# 默認目標
help:
	@echo "Directory Analytics Agent - 可用命令:"
	@echo ""
	@echo "📦 安裝和設置:"
	@echo "  install        - 安裝所有依賴"
	@echo "  setup-ollama   - 設置 Ollama 和模型"
	@echo "  setup-env      - 設置環境變量"
	@echo ""
	@echo "🧪 測試和檢查:"
	@echo "  test           - 運行安裝測試"
	@echo "  health         - 檢查服務健康狀態"
	@echo "  check-deps     - 檢查依賴包"
	@echo ""
	@echo "🚀 運行程序:"
	@echo "  run            - 進入交互模式"
	@echo "  interactive    - 進入交互模式"
	@echo "  analyze DIR=.  - 分析指定目錄"
	@echo ""
	@echo "🔧 開發工具:"
	@echo "  format         - 格式化代碼"
	@echo "  lint           - 代碼檢查"
	@echo "  clean          - 清理臨時文件"
	@echo ""
	@echo "💡 使用示例:"
	@echo "  make install"
	@echo "  make test"
	@echo "  make analyze DIR=/Users/username/Documents"

# 安裝依賴
install:
	@echo "📦 安裝 Python 依賴..."
	pip install -r requirements.txt
	@echo "✅ 依賴安裝完成"

# 設置 Ollama
setup-ollama:
	@echo "🤖 設置 Ollama..."
	@echo "檢查 Ollama 是否已安裝..."
	@which ollama || (echo "❌ Ollama 未安裝，請先安裝 Ollama: https://ollama.ai/" && exit 1)
	@echo "下載 gpt-oss:20b 模型..."
	ollama pull gpt-oss:20b
	@echo "✅ Ollama 設置完成"

# 設置環境變量
setup-env:
	@echo "⚙️ 設置環境變量..."
	@if [ ! -f .env ]; then \
		cp .env.example .env; \
		echo "✅ 已創建 .env 文件，請根據需要修改配置"; \
	else \
		echo "⚠️  .env 文件已存在，跳過創建"; \
	fi

# 運行測試
test:
	@echo "🧪 運行安裝測試..."
	python test_installation.py

# 健康檢查
health:
	@echo "🏥 檢查服務健康狀態..."
	python main.py health

# 檢查依賴
check-deps:
	@echo "📋 檢查依賴包..."
	pip check
	@echo "✅ 依賴檢查完成"

# 進入交互模式
run:
	python main.py interactive

interactive:
	python main.py interactive

# 分析目錄
analyze:
	@if [ -z "$(DIR)" ]; then \
		echo "❌ 請指定目錄: make analyze DIR=/path/to/directory"; \
		exit 1; \
	fi
	@echo "🔍 分析目錄: $(DIR)"
	python main.py analyze "$(DIR)"

# 格式化代碼
format:
	@echo "🎨 格式化代碼..."
	black src/ *.py
	@echo "✅ 代碼格式化完成"

# 代碼檢查
lint:
	@echo "🔍 運行代碼檢查..."
	ruff check src/ *.py
	@echo "📝 運行類型檢查..."
	mypy src/ --ignore-missing-imports
	@echo "✅ 代碼檢查完成"

# 清理臨時文件
clean:
	@echo "🧹 清理臨時文件..."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name "*.pyo" -delete 2>/dev/null || true
	find . -type f -name ".coverage" -delete 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	@echo "✅ 清理完成"

# 一鍵設置（完整安裝流程）
setup: setup-env install setup-ollama test
	@echo ""
	@echo "🎉 Directory Analytics Agent 設置完成！"
	@echo ""
	@echo "下一步："
	@echo "1. 檢查並修改 .env 文件中的配置"
	@echo "2. 檢查並修改 config/config.yaml 中的配置"
	@echo "3. 運行 'make health' 檢查服務狀態"
	@echo "4. 運行 'make run' 開始使用"

# 開發環境設置
dev-setup: setup
	@echo "🔧 安裝開發依賴..."
	pip install pytest black ruff mypy
	@echo "✅ 開發環境設置完成"

# 運行所有檢查
check-all: check-deps lint test health
	@echo "✅ 所有檢查完成"

# 創建發布包
package:
	@echo "📦 創建發布包..."
	mkdir -p dist
	tar -czf dist/directory-analytics-agent.tar.gz \
		--exclude='.git' \
		--exclude='__pycache__' \
		--exclude='*.pyc' \
		--exclude='.env' \
		--exclude='output/*' \
		--exclude='logs/*' \
		--exclude='dist' \
		.
	@echo "✅ 發布包已創建: dist/directory-analytics-agent.tar.gz"

# 顯示狀態
status:
	@echo "📊 Directory Analytics Agent 狀態:"
	@echo ""
	@echo "📁 項目目錄: $(PWD)"
	@echo "🐍 Python 版本: $(shell python --version)"
	@echo "📦 pip 版本: $(shell pip --version)"
	@echo ""
	@if [ -f .env ]; then \
		echo "✅ .env 文件存在"; \
	else \
		echo "❌ .env 文件不存在"; \
	fi
	@if [ -f config/config.yaml ]; then \
		echo "✅ 配置文件存在"; \
	else \
		echo "❌ 配置文件不存在"; \
	fi
	@echo ""
	@echo "🤖 Ollama 狀態:"
	@ollama list 2>/dev/null | head -5 || echo "❌ Ollama 未運行或未安裝"

# 顯示日誌
logs:
	@if [ -f logs/directory_analytics.log ]; then \
		echo "📄 最近的日誌 (最後 20 行):"; \
		tail -20 logs/directory_analytics.log; \
	else \
		echo "❌ 日誌文件不存在"; \
	fi

# 清理輸出
clean-output:
	@echo "🗑️  清理輸出目錄..."
	rm -rf output/*
	@echo "✅ 輸出目錄已清理"

# 備份配置
backup-config:
	@echo "💾 備份配置文件..."
	mkdir -p backups
	cp .env backups/.env.backup.$(shell date +%Y%m%d_%H%M%S) 2>/dev/null || true
	cp config/config.yaml backups/config.yaml.backup.$(shell date +%Y%m%d_%H%M%S)
	@echo "✅ 配置文件已備份到 backups/ 目錄"