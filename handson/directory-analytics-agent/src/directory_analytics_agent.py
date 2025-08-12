"""
Directory Analytics Agent

一個基於 ADK 的智能目錄分析代理，使用 LiteLLM + Ollama 進行 AI 推理，
通過 MCP 服務器進行文件系統操作，生成目錄結構的分析報告和可視化圖表。
"""

import asyncio
import os
import json
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from dataclasses import dataclass, asdict

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from google.adk import Agent, AgentConfig, Tool, ToolContext, ToolResult
from google.adk.core import AgentCapability, AgentType, ExecutionContext

from .llm_client import LiteLLMClient
from .mcp_client import MCPFileSystemClient
from .visualization import ChartGenerator
from .file_analyzer import FileAnalyzer


@dataclass
class DirectoryStats:
    """目錄統計數據結構"""
    total_files: int
    total_size: int
    file_types: Dict[str, int]
    size_distribution: Dict[str, int]
    largest_files: List[Dict[str, Any]]
    directory_depth: int
    last_modified: datetime


class DirectoryAnalyticsTool(Tool):
    """目錄分析工具"""
    
    def __init__(self, mcp_client: MCPFileSystemClient, file_analyzer: FileAnalyzer):
        self.mcp_client = mcp_client
        self.file_analyzer = file_analyzer
        
    async def execute(self, directory_path: str, tool_context: ToolContext, **kwargs) -> ToolResult:
        """執行目錄分析"""
        try:
            # 驗證目錄路徑
            if not os.path.exists(directory_path):
                return ToolResult(
                    success=False,
                    error=f"目錄不存在: {directory_path}"
                )
            
            # 使用 MCP 客戶端獲取目錄內容
            files_data = await self.mcp_client.list_directory(directory_path)
            
            # 分析文件
            stats = await self.file_analyzer.analyze_directory(directory_path, files_data)
            
            return ToolResult(
                success=True,
                data=asdict(stats),
                message=f"成功分析目錄: {directory_path}"
            )
            
        except Exception as e:
            logging.error(f"目錄分析失敗: {e}")
            return ToolResult(
                success=False,
                error=str(e)
            )


class ChartGenerationTool(Tool):
    """圖表生成工具"""
    
    def __init__(self, chart_generator: ChartGenerator):
        self.chart_generator = chart_generator
        
    async def execute(self, stats_data: Dict[str, Any], output_dir: str, 
                     tool_context: ToolContext, **kwargs) -> ToolResult:
        """生成分析圖表"""
        try:
            stats = DirectoryStats(**stats_data)
            
            # 生成各種圖表
            charts = await self.chart_generator.generate_all_charts(stats, output_dir)
            
            return ToolResult(
                success=True,
                data={"charts": charts},
                message=f"成功生成 {len(charts)} 個圖表"
            )
            
        except Exception as e:
            logging.error(f"圖表生成失敗: {e}")
            return ToolResult(
                success=False,
                error=str(e)
            )


class ReportGenerationTool(Tool):
    """報告生成工具"""
    
    def __init__(self, llm_client: LiteLLMClient):
        self.llm_client = llm_client
        
    async def execute(self, stats_data: Dict[str, Any], charts_data: Dict[str, Any],
                     tool_context: ToolContext, **kwargs) -> ToolResult:
        """生成分析報告"""
        try:
            # 構建分析提示
            prompt = self._build_analysis_prompt(stats_data, charts_data)
            
            # 使用 LLM 生成報告
            report = await self.llm_client.generate_report(prompt)
            
            return ToolResult(
                success=True,
                data={"report": report},
                message="成功生成分析報告"
            )
            
        except Exception as e:
            logging.error(f"報告生成失敗: {e}")
            return ToolResult(
                success=False,
                error=str(e)
            )
    
    def _build_analysis_prompt(self, stats_data: Dict[str, Any], 
                             charts_data: Dict[str, Any]) -> str:
        """構建分析提示"""
        return f"""
請基於以下目錄分析數據生成詳細的分析報告：

目錄統計數據：
{json.dumps(stats_data, indent=2, ensure_ascii=False)}

圖表文件：
{json.dumps(charts_data, indent=2, ensure_ascii=False)}

請提供以下內容：
1. 目錄結構概覽
2. 文件類型分布分析
3. 文件大小分布分析
4. 存儲空間使用建議
5. 清理和優化建議

報告應該專業、詳細且具有實用性。
"""


class DirectoryAnalyticsAgent(Agent):
    """目錄分析智能代理"""
    
    def __init__(self, config: AgentConfig):
        # 初始化依賴組件
        self.llm_client = LiteLLMClient(config.llm_config)
        self.mcp_client = MCPFileSystemClient(config.mcp_config)
        self.file_analyzer = FileAnalyzer()
        self.chart_generator = ChartGenerator()
        
        # 初始化工具
        tools = [
            DirectoryAnalyticsTool(self.mcp_client, self.file_analyzer),
            ChartGenerationTool(self.chart_generator),
            ReportGenerationTool(self.llm_client)
        ]
        
        # 配置代理能力
        capabilities = [
            AgentCapability.TOOL_EXECUTION,
            AgentCapability.DATA_ANALYSIS,
            AgentCapability.REPORT_GENERATION
        ]
        
        super().__init__(
            name="DirectoryAnalyticsAgent",
            agent_type=AgentType.ANALYTICAL,
            capabilities=capabilities,
            tools=tools,
            config=config
        )
        
        self.setup_logging()
    
    def setup_logging(self):
        """設置日誌"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(self.__class__.__name__)
    
    async def analyze_directory(self, directory_path: str, 
                              output_dir: Optional[str] = None) -> Dict[str, Any]:
        """分析目錄並生成報告"""
        try:
            self.logger.info(f"開始分析目錄: {directory_path}")
            
            # 設置輸出目錄
            if output_dir is None:
                output_dir = f"./output/{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            os.makedirs(output_dir, exist_ok=True)
            
            # 創建執行上下文
            context = ExecutionContext()
            
            # 步驟1：分析目錄
            analysis_result = await self.execute_tool(
                "DirectoryAnalyticsTool",
                {"directory_path": directory_path},
                context
            )
            
            if not analysis_result.success:
                raise Exception(f"目錄分析失敗: {analysis_result.error}")
            
            stats_data = analysis_result.data
            
            # 步驟2：生成圖表
            chart_result = await self.execute_tool(
                "ChartGenerationTool",
                {"stats_data": stats_data, "output_dir": output_dir},
                context
            )
            
            if not chart_result.success:
                raise Exception(f"圖表生成失敗: {chart_result.error}")
            
            charts_data = chart_result.data
            
            # 步驟3：生成報告
            report_result = await self.execute_tool(
                "ReportGenerationTool",
                {"stats_data": stats_data, "charts_data": charts_data},
                context
            )
            
            if not report_result.success:
                raise Exception(f"報告生成失敗: {report_result.error}")
            
            report_data = report_result.data
            
            # 保存完整報告
            final_report = {
                "directory_path": directory_path,
                "analysis_time": datetime.now().isoformat(),
                "statistics": stats_data,
                "charts": charts_data["charts"],
                "report": report_data["report"],
                "output_directory": output_dir
            }
            
            # 保存到文件
            report_file = os.path.join(output_dir, "directory_analysis_report.json")
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(final_report, f, indent=2, ensure_ascii=False)
            
            # 保存文本報告
            text_report_file = os.path.join(output_dir, "analysis_report.md")
            with open(text_report_file, 'w', encoding='utf-8') as f:
                f.write(f"# 目錄分析報告\n\n")
                f.write(f"**分析目錄:** {directory_path}\n")
                f.write(f"**分析時間:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                f.write(report_data["report"])
            
            self.logger.info(f"分析完成，報告保存到: {output_dir}")
            
            return final_report
            
        except Exception as e:
            self.logger.error(f"分析過程失敗: {e}")
            raise
    
    async def execute_tool(self, tool_name: str, parameters: Dict[str, Any], 
                          context: ExecutionContext) -> ToolResult:
        """執行特定工具"""
        tool = next((t for t in self.tools if t.__class__.__name__ == tool_name), None)
        if not tool:
            raise Exception(f"找不到工具: {tool_name}")
        
        tool_context = ToolContext(
            agent_name=self.name,
            execution_context=context,
            tool_name=tool_name
        )
        
        return await tool.execute(tool_context=tool_context, **parameters)


# 配置類
class DirectoryAnalyticsConfig(AgentConfig):
    """目錄分析代理配置"""
    
    def __init__(self):
        super().__init__()
        
        # LLM 配置
        self.llm_config = {
            "model": "ollama/qwen2.5:20b",  # 使用本地 Ollama
            "base_url": "http://localhost:11434",
            "temperature": 0.7,
            "max_tokens": 4000
        }
        
        # MCP 配置
        self.mcp_config = {
            "filesystem_server": {
                "command": "mcp-server-filesystem",
                "args": ["--allow-read", "--allow-write"],
                "env": {}
            }
        }
        
        # 輸出配置
        self.output_config = {
            "charts_format": ["png", "html"],
            "report_format": ["markdown", "json"],
            "enable_interactive_charts": True
        }


# 入口函數
async def main():
    """主程序入口"""
    config = DirectoryAnalyticsConfig()
    agent = DirectoryAnalyticsAgent(config)
    
    # 示例：分析當前目錄
    current_dir = os.getcwd()
    result = await agent.analyze_directory(current_dir)
    
    print("分析完成！")
    print(f"報告保存位置: {result['output_directory']}")


if __name__ == "__main__":
    asyncio.run(main())