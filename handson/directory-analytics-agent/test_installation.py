#!/usr/bin/env python3
"""
Directory Analytics Agent - 安裝測試腳本

測試所有依賴和組件是否正確安裝和配置
"""

import sys
import os
import asyncio
import importlib
from pathlib import Path

def check_python_version():
    """檢查 Python 版本"""
    print("🐍 檢查 Python 版本...")
    version = sys.version_info
    if version >= (3, 8):
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} - 版本符合要求")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} - 需要 3.8 或更高版本")
        return False

def check_dependencies():
    """檢查依賴包"""
    print("\n📦 檢查依賴包...")
    
    required_packages = [
        'google.adk',
        'litellm',
        'pandas',
        'matplotlib',
        'seaborn',
        'plotly',
        'aiohttp',
        'pydantic',
        'structlog',
        'yaml'
    ]
    
    optional_packages = [
        'mcp',
        'magic',
        'kaleido'  # for plotly image export
    ]
    
    all_good = True
    
    # 檢查必需依賴
    for package in required_packages:
        try:
            importlib.import_module(package)
            print(f"✅ {package} - 已安裝")
        except ImportError:
            print(f"❌ {package} - 未安裝或無法導入")
            all_good = False
    
    # 檢查可選依賴
    print("\n📋 可選依賴:")
    for package in optional_packages:
        try:
            importlib.import_module(package)
            print(f"✅ {package} - 已安裝")
        except ImportError:
            print(f"⚠️  {package} - 未安裝（可選）")
    
    return all_good

def check_directories():
    """檢查目錄結構"""
    print("\n📁 檢查目錄結構...")
    
    required_dirs = [
        'src',
        'config',
        'output',
        'logs'
    ]
    
    required_files = [
        'src/directory_analytics_agent.py',
        'src/llm_client.py',
        'src/mcp_client.py',
        'src/file_analyzer.py',
        'src/visualization.py',
        'config/config.yaml',
        'requirements.txt',
        '.env.example'
    ]
    
    all_good = True
    
    # 檢查目錄
    for dir_name in required_dirs:
        dir_path = Path(dir_name)
        if dir_path.exists() and dir_path.is_dir():
            print(f"✅ 目錄 {dir_name} - 存在")
        else:
            print(f"❌ 目錄 {dir_name} - 不存在")
            all_good = False
            # 嘗試創建目錄
            try:
                dir_path.mkdir(parents=True, exist_ok=True)
                print(f"🔧 已創建目錄 {dir_name}")
            except Exception as e:
                print(f"❌ 無法創建目錄 {dir_name}: {e}")
    
    # 檢查文件
    for file_name in required_files:
        file_path = Path(file_name)
        if file_path.exists() and file_path.is_file():
            print(f"✅ 文件 {file_name} - 存在")
        else:
            print(f"❌ 文件 {file_name} - 不存在")
            all_good = False
    
    return all_good

def check_config():
    """檢查配置文件"""
    print("\n⚙️ 檢查配置文件...")
    
    try:
        import yaml
        
        config_path = Path('config/config.yaml')
        if config_path.exists():
            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            
            # 檢查關鍵配置項
            required_sections = ['agent', 'llm', 'mcp', 'analysis', 'output']
            
            for section in required_sections:
                if section in config:
                    print(f"✅ 配置段 {section} - 存在")
                else:
                    print(f"❌ 配置段 {section} - 缺失")
                    return False
            
            print(f"✅ 配置文件格式正確")
            return True
        else:
            print(f"❌ 配置文件 config/config.yaml 不存在")
            return False
            
    except Exception as e:
        print(f"❌ 配置文件檢查失敗: {e}")
        return False

async def check_ollama_connection():
    """檢查 Ollama 連接"""
    print("\n🤖 檢查 Ollama 連接...")
    
    try:
        import aiohttp
        
        async with aiohttp.ClientSession() as session:
            async with session.get('http://localhost:11434/api/tags', timeout=5) as response:
                if response.status == 200:
                    data = await response.json()
                    models = data.get('models', [])
                    print(f"✅ Ollama 服務正常，已安裝 {len(models)} 個模型")
                    
                    # 檢查是否有 gpt-oss:20b 模型
                    model_names = [model.get('name', '') for model in models]
                    if any('gpt-oss' in name and '20b' in name for name in model_names):
                        print(f"✅ 找到 gpt-oss:20b 模型")
                    else:
                        print(f"⚠️  未找到 gpt-oss:20b 模型，可用模型: {model_names}")
                    
                    return True
                else:
                    print(f"❌ Ollama 服務響應異常: {response.status}")
                    return False
                    
    except asyncio.TimeoutError:
        print(f"❌ Ollama 服務連接超時")
        return False
    except Exception as e:
        print(f"❌ Ollama 連接檢查失敗: {e}")
        return False

def check_permissions():
    """檢查文件權限"""
    print("\n🔐 檢查文件權限...")
    
    # 檢查當前目錄寫權限
    current_dir = Path('.')
    if os.access(current_dir, os.W_OK):
        print(f"✅ 當前目錄可寫")
    else:
        print(f"❌ 當前目錄不可寫")
        return False
    
    # 檢查輸出目錄
    output_dir = Path('output')
    output_dir.mkdir(exist_ok=True)
    if os.access(output_dir, os.W_OK):
        print(f"✅ 輸出目錄可寫")
    else:
        print(f"❌ 輸出目錄不可寫")
        return False
    
    # 檢查日誌目錄
    logs_dir = Path('logs')
    logs_dir.mkdir(exist_ok=True)
    if os.access(logs_dir, os.W_OK):
        print(f"✅ 日誌目錄可寫")
    else:
        print(f"❌ 日誌目錄不可寫")
        return False
    
    return True

async def test_basic_functionality():
    """測試基本功能"""
    print("\n🧪 測試基本功能...")
    
    try:
        # 添加 src 到路徑
        sys.path.insert(0, 'src')
        
        # 測試導入模組
        from llm_client import LiteLLMClient
        from mcp_client import MCPFileSystemClient
        from file_analyzer import FileAnalyzer
        from visualization import ChartGenerator
        
        print(f"✅ 所有模組導入成功")
        
        # 測試文件分析器
        analyzer = FileAnalyzer()
        print(f"✅ 文件分析器創建成功")
        
        # 測試圖表生成器
        chart_generator = ChartGenerator()
        print(f"✅ 圖表生成器創建成功")
        
        # 測試 LLM 客戶端創建
        llm_config = {
            "model": "ollama/gpt-oss:20b",
            "base_url": "http://localhost:11434",
            "temperature": 0.7
        }
        llm_client = LiteLLMClient(llm_config)
        print(f"✅ LLM 客戶端創建成功")
        
        # 測試 MCP 客戶端創建
        mcp_config = {
            "filesystem_server": {
                "command": "echo",
                "args": [],
                "env": {}
            }
        }
        mcp_client = MCPFileSystemClient(mcp_config)
        print(f"✅ MCP 客戶端創建成功")
        
        return True
        
    except Exception as e:
        print(f"❌ 基本功能測試失敗: {e}")
        return False

async def main():
    """主測試函數"""
    print("🔍 Directory Analytics Agent - 安裝測試")
    print("=" * 50)
    
    tests = [
        ("Python 版本", check_python_version),
        ("依賴包", check_dependencies),
        ("目錄結構", check_directories),
        ("配置文件", check_config),
        ("Ollama 連接", check_ollama_connection),
        ("文件權限", check_permissions),
        ("基本功能", test_basic_functionality)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            if asyncio.iscoroutinefunction(test_func):
                result = await test_func()
            else:
                result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ 測試 {test_name} 執行失敗: {e}")
            results.append((test_name, False))
    
    # 匯總結果
    print(f"\n{'='*50}")
    print("📋 測試結果匯總")
    print(f"{'='*50}")
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ 通過" if result else "❌ 失敗"
        print(f"{test_name:<15} : {status}")
        if result:
            passed += 1
    
    print(f"\n📊 總結: {passed}/{total} 項測試通過")
    
    if passed == total:
        print("🎉 所有測試通過！Directory Analytics Agent 已準備就緒")
        return True
    else:
        print("⚠️  部分測試失敗，請檢查上述問題並修復")
        return False

if __name__ == "__main__":
    try:
        success = asyncio.run(main())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n👋 測試被用戶中斷")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 測試執行失敗: {e}")
        sys.exit(1)