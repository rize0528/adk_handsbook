#!/usr/bin/env python3
"""
Directory Analytics Agent - 主程序

一個基於 ADK 的智能目錄分析代理
使用 LiteLLM + Ollama 進行 AI 推理，通過 MCP 進行文件系統操作
"""

import asyncio
import os
import sys
import argparse
import logging
from pathlib import Path
from typing import Optional, Dict, Any
import yaml
from dotenv import load_dotenv

# 添加 src 目錄到路徑
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.directory_analytics_agent import DirectoryAnalyticsAgent, DirectoryAnalyticsConfig
from src.llm_client import LiteLLMClient
from src.mcp_client import MCPFileSystemClient


class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_path: str = "config/config.yaml"):
        self.config_path = config_path
        self.config = None
        self.load_config()
    
    def load_config(self):
        """加載配置文件"""
        try:
            # 加載環境變量
            load_dotenv()
            
            # 加載 YAML 配置
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self.config = yaml.safe_load(f)
            
            # 環境變量覆蓋配置
            self._override_with_env()
            
        except FileNotFoundError:
            print(f"配置文件未找到: {self.config_path}")
            print("使用默認配置...")
            self.config = self._get_default_config()
        except Exception as e:
            print(f"配置加載失敗: {e}")
            sys.exit(1)
    
    def _override_with_env(self):
        """使用環境變量覆蓋配置"""
        env_mappings = {
            'OLLAMA_BASE_URL': ['llm', 'base_url'],
            'OLLAMA_MODEL': ['llm', 'model'],
            'LLM_TEMPERATURE': ['llm', 'temperature'],
            'LLM_MAX_TOKENS': ['llm', 'max_tokens'],
            'MCP_SERVER_PORT': ['mcp', 'filesystem', 'args'],
            'LOG_LEVEL': ['logging', 'level'],
            'OUTPUT_DIR': ['output', 'base_directory'],
            'MAX_CONCURRENT_OPERATIONS': ['performance', 'max_concurrent_operations']
        }
        
        for env_var, config_path in env_mappings.items():
            env_value = os.getenv(env_var)
            if env_value:
                try:
                    # 設置嵌套配置值
                    current = self.config
                    for key in config_path[:-1]:
                        current = current.setdefault(key, {})
                    
                    # 類型轉換
                    if env_var in ['LLM_TEMPERATURE']:
                        env_value = float(env_value)
                    elif env_var in ['LLM_MAX_TOKENS', 'MAX_CONCURRENT_OPERATIONS']:
                        env_value = int(env_value)
                    elif env_var == 'MCP_SERVER_PORT':
                        # 特殊處理 MCP 端口設置
                        port_index = current[config_path[-1]].index('3000')
                        current[config_path[-1]][port_index] = env_value
                        continue
                    
                    current[config_path[-1]] = env_value
                    
                except (ValueError, KeyError, IndexError) as e:
                    print(f"環境變量 {env_var} 設置失敗: {e}")
    
    def _get_default_config(self) -> Dict[str, Any]:
        """獲取默認配置"""
        return {
            'agent': {
                'name': 'DirectoryAnalyticsAgent',
                'version': '1.0.0'
            },
            'llm': {
                'provider': 'ollama',
                'model': 'gpt-oss:20b',
                'base_url': 'http://localhost:11434',
                'temperature': 0.7,
                'max_tokens': 4000
            },
            'mcp': {
                'filesystem': {
                    'enabled': True,
                    'command': 'mcp-server-filesystem',
                    'args': ['--allow-read', '--allow-write', '--port', '3000']
                }
            },
            'analysis': {
                'large_file_threshold': 10485760
            },
            'output': {
                'base_directory': './output',
                'create_timestamped_folders': True
            },
            'logging': {
                'level': 'INFO'
            }
        }
    
    def get_adk_config(self) -> DirectoryAnalyticsConfig:
        """獲取 ADK 配置對象"""
        config = DirectoryAnalyticsConfig()
        
        # LLM 配置
        config.llm_config = {
            "model": f"ollama/{self.config['llm']['model']}",
            "base_url": self.config['llm']['base_url'],
            "temperature": self.config['llm']['temperature'],
            "max_tokens": self.config['llm']['max_tokens']
        }
        
        # MCP 配置
        config.mcp_config = self.config['mcp']
        
        return config


class DirectoryAnalyticsCLI:
    """命令行界面"""
    
    def __init__(self):
        self.config_manager = None
        self.agent = None
    
    def setup_logging(self, log_level: str = "INFO"):
        """設置日誌"""
        # 創建日誌目錄
        os.makedirs("logs", exist_ok=True)
        
        # 配置日誌
        logging.basicConfig(
            level=getattr(logging, log_level.upper()),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/directory_analytics.log'),
                logging.StreamHandler(sys.stdout)
            ]
        )
    
    async def initialize(self, config_path: Optional[str] = None):
        """初始化代理"""
        try:
            # 加載配置
            config_file = config_path or "config/config.yaml"
            self.config_manager = ConfigManager(config_file)
            
            # 設置日誌
            log_level = self.config_manager.config.get('logging', {}).get('level', 'INFO')
            self.setup_logging(log_level)
            
            # 創建代理
            adk_config = self.config_manager.get_adk_config()
            self.agent = DirectoryAnalyticsAgent(adk_config)
            
            print("✅ Directory Analytics Agent 初始化成功")
            
        except Exception as e:
            print(f"❌ 初始化失敗: {e}")
            sys.exit(1)
    
    async def analyze_directory(self, directory_path: str, 
                              output_dir: Optional[str] = None):
        """分析目錄"""
        try:
            # 驗證目錄
            if not os.path.exists(directory_path):
                print(f"❌ 目錄不存在: {directory_path}")
                return
            
            if not os.path.isdir(directory_path):
                print(f"❌ 路徑不是目錄: {directory_path}")
                return
            
            print(f"🔍 開始分析目錄: {directory_path}")
            print("⏳ 正在進行分析，請稍候...")
            
            # 執行分析
            result = await self.agent.analyze_directory(directory_path, output_dir)
            
            # 顯示結果
            self._display_results(result)
            
        except Exception as e:
            print(f"❌ 分析失敗: {e}")
            logging.error(f"目錄分析失敗: {e}", exc_info=True)
    
    def _display_results(self, result: Dict[str, Any]):
        """顯示分析結果"""
        print("\n" + "="*60)
        print("📊 分析完成！")
        print("="*60)
        
        # 基本統計
        stats = result.get('statistics', {}).get('basic_stats', {})
        print(f"📁 目錄: {result.get('directory_path', 'N/A')}")
        print(f"📄 總文件數: {stats.get('total_files', 0):,}")
        print(f"📏 總大小: {stats.get('total_size_human', 'N/A')}")
        print(f"📅 分析時間: {result.get('analysis_time', 'N/A')}")
        
        # 文件類型統計
        file_types = result.get('statistics', {}).get('file_types', {}).get('by_extension', {})
        if file_types:
            print(f"\n🏷️  主要文件類型:")
            sorted_types = sorted(file_types.items(), key=lambda x: x[1]['count'], reverse=True)
            for ext, data in sorted_types[:5]:
                print(f"   {ext}: {data['count']} 個文件 ({data['size_human']})")
        
        # 大文件
        large_files = result.get('statistics', {}).get('large_files', [])
        if large_files:
            print(f"\n📦 大文件 (前3個):")
            for file_info in large_files[:3]:
                print(f"   {file_info['name']}: {file_info['size_human']}")
        
        # 重複文件
        duplicates = result.get('statistics', {}).get('duplicates', {})
        if duplicates.get('total_duplicate_groups', 0) > 0:
            print(f"\n🔄 重複文件:")
            print(f"   重複組數: {duplicates['total_duplicate_groups']}")
            print(f"   浪費空間: {duplicates['wasted_space_human']}")
        
        # 輸出位置
        print(f"\n💾 詳細報告保存位置:")
        print(f"   {result.get('output_directory', 'N/A')}")
        
        # 生成的圖表
        charts = result.get('charts', [])
        if charts:
            print(f"\n📈 生成的圖表:")
            for chart in charts:
                print(f"   📊 {chart.get('name', 'Unknown')}")
        
        print("\n" + "="*60)
    
    async def health_check(self):
        """健康檢查"""
        print("🏥 執行健康檢查...")
        
        try:
            # 檢查 LLM 服務
            llm_config = self.config_manager.config['llm']
            llm_client = LiteLLMClient(llm_config)
            llm_healthy = await llm_client.health_check()
            
            print(f"🤖 LLM 服務 ({llm_config['model']}): {'✅ 正常' if llm_healthy else '❌ 異常'}")
            
            # 檢查 MCP 服務
            mcp_config = self.config_manager.config['mcp']
            async with MCPFileSystemClient(mcp_config) as mcp_client:
                mcp_healthy = await mcp_client.health_check()
                print(f"🗂️  MCP 文件系統: {'✅ 正常' if mcp_healthy else '❌ 異常'}")
            
            # 檢查輸出目錄
            output_dir = self.config_manager.config['output']['base_directory']
            os.makedirs(output_dir, exist_ok=True)
            output_writable = os.access(output_dir, os.W_OK)
            print(f"💾 輸出目錄: {'✅ 可寫' if output_writable else '❌ 不可寫'}")
            
            # 整體狀態
            overall_healthy = llm_healthy and mcp_healthy and output_writable
            print(f"\n🎯 整體狀態: {'✅ 所有服務正常' if overall_healthy else '❌ 某些服務異常'}")
            
            return overall_healthy
            
        except Exception as e:
            print(f"❌ 健康檢查失敗: {e}")
            return False
    
    async def interactive_mode(self):
        """交互模式"""
        print("🎮 進入交互模式")
        print("輸入 'help' 查看可用命令，輸入 'quit' 退出")
        
        while True:
            try:
                command = input("\n📝 請輸入命令: ").strip()
                
                if command.lower() in ['quit', 'exit', 'q']:
                    print("👋 再見！")
                    break
                elif command.lower() in ['help', 'h']:
                    self._show_help()
                elif command.lower() in ['health', 'status']:
                    await self.health_check()
                elif command.startswith('analyze '):
                    directory = command[8:].strip()
                    if directory:
                        await self.analyze_directory(directory)
                    else:
                        print("❌ 請指定要分析的目錄")
                elif command == 'config':
                    self._show_config()
                else:
                    print("❌ 未知命令，輸入 'help' 查看可用命令")
                    
            except KeyboardInterrupt:
                print("\n👋 再見！")
                break
            except Exception as e:
                print(f"❌ 命令執行失敗: {e}")
    
    def _show_help(self):
        """顯示幫助信息"""
        print("""
📚 可用命令:
  analyze <目錄路徑>  - 分析指定目錄
  health            - 檢查服務健康狀態
  config            - 顯示當前配置
  help              - 顯示此幫助信息
  quit              - 退出程序

💡 使用示例:
  analyze /Users/username/Documents
  analyze ./my_project
""")
    
    def _show_config(self):
        """顯示當前配置"""
        print("\n⚙️ 當前配置:")
        config = self.config_manager.config
        print(f"  🤖 LLM 模型: {config['llm']['model']}")
        print(f"  🌐 LLM 服務: {config['llm']['base_url']}")
        print(f"  💾 輸出目錄: {config['output']['base_directory']}")
        print(f"  📊 日誌級別: {config['logging']['level']}")


def create_parser() -> argparse.ArgumentParser:
    """創建命令行參數解析器"""
    parser = argparse.ArgumentParser(
        description="Directory Analytics Agent - 智能目錄分析工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  %(prog)s analyze /path/to/directory
  %(prog)s health
  %(prog)s interactive
  %(prog)s --config custom_config.yaml analyze ./my_project
"""
    )
    
    parser.add_argument(
        '--config', '-c',
        help='配置文件路徑 (默認: config/config.yaml)',
        default='config/config.yaml'
    )
    
    parser.add_argument(
        '--output', '-o',
        help='輸出目錄路徑'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='詳細輸出'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # analyze 命令
    analyze_parser = subparsers.add_parser('analyze', help='分析目錄')
    analyze_parser.add_argument('directory', help='要分析的目錄路徑')
    
    # health 命令
    subparsers.add_parser('health', help='健康檢查')
    
    # interactive 命令
    subparsers.add_parser('interactive', help='交互模式')
    
    return parser


async def main():
    """主函數"""
    parser = create_parser()
    args = parser.parse_args()
    
    # 創建 CLI 實例
    cli = DirectoryAnalyticsCLI()
    
    try:
        # 初始化
        await cli.initialize(args.config)
        
        # 執行命令
        if args.command == 'analyze':
            await cli.analyze_directory(args.directory, args.output)
        elif args.command == 'health':
            await cli.health_check()
        elif args.command == 'interactive':
            await cli.interactive_mode()
        else:
            # 沒有指定命令，進入交互模式
            await cli.interactive_mode()
            
    except KeyboardInterrupt:
        print("\n👋 程序被用戶中斷")
    except Exception as e:
        print(f"❌ 程序執行失敗: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    # 檢查 Python 版本
    if sys.version_info < (3, 8):
        print("❌ 需要 Python 3.8 或更高版本")
        sys.exit(1)
    
    # 運行主程序
    asyncio.run(main())