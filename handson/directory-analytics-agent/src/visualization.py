"""
Visualization Module

提供各種圖表生成功能，包括圓餅圖、分布圖等
"""

import os
import asyncio
import logging
from typing import Dict, List, Any, Tuple, Optional
from pathlib import Path
import json

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.io as pio


class ChartGenerator:
    """圖表生成器"""
    
    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)
        
        # 設置中文字體支持
        self._setup_chinese_fonts()
        
        # 設置圖表樣式
        self._setup_chart_styles()
    
    def _setup_chinese_fonts(self):
        """設置中文字體支持"""
        try:
            # 嘗試設置中文字體
            plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans', 'Arial Unicode MS']
            plt.rcParams['axes.unicode_minus'] = False
            self.logger.info("中文字體設置成功")
        except Exception as e:
            self.logger.warning(f"中文字體設置失敗，將使用默認字體: {e}")
    
    def _setup_chart_styles(self):
        """設置圖表樣式"""
        # 設置 seaborn 樣式
        sns.set_style("whitegrid")
        sns.set_palette("husl")
        
        # 設置 matplotlib 默認樣式
        plt.style.use('default')
        
        # 設置 plotly 默認模板
        pio.templates.default = "plotly_white"
    
    async def generate_all_charts(self, stats_data: Dict[str, Any], 
                                output_dir: str) -> List[Dict[str, str]]:
        """生成所有圖表"""
        try:
            charts = []
            
            # 1. 文件類型圓餅圖
            if "file_types" in stats_data and "by_extension" in stats_data["file_types"]:
                pie_chart = await self.generate_file_type_pie_chart(
                    stats_data["file_types"]["by_extension"], output_dir
                )
                charts.append(pie_chart)
            
            # 2. 文件大小分布圖
            if "size_analysis" in stats_data and "size_categories" in stats_data["size_analysis"]:
                size_chart = await self.generate_size_distribution_chart(
                    stats_data["size_analysis"], output_dir
                )
                charts.append(size_chart)
            
            # 3. 時間分析圖
            if "time_analysis" in stats_data:
                time_chart = await self.generate_time_analysis_chart(
                    stats_data["time_analysis"], output_dir
                )
                charts.append(time_chart)
            
            # 4. 目錄深度分布圖
            if "depth_analysis" in stats_data:
                depth_chart = await self.generate_depth_distribution_chart(
                    stats_data["depth_analysis"], output_dir
                )
                charts.append(depth_chart)
            
            # 5. 大文件分析圖
            if "large_files" in stats_data and stats_data["large_files"]:
                large_files_chart = await self.generate_large_files_chart(
                    stats_data["large_files"], output_dir
                )
                charts.append(large_files_chart)
            
            # 6. 綜合儀表板
            dashboard = await self.generate_dashboard(stats_data, output_dir)
            charts.append(dashboard)
            
            self.logger.info(f"成功生成 {len(charts)} 個圖表")
            return charts
            
        except Exception as e:
            self.logger.error(f"圖表生成失敗: {e}")
            raise
    
    async def generate_file_type_pie_chart(self, file_types_data: Dict[str, Any], 
                                         output_dir: str) -> Dict[str, str]:
        """生成文件類型圓餅圖"""
        try:
            # 準備數據
            extensions = []
            counts = []
            sizes = []
            
            # 只顯示前10個最多的文件類型
            sorted_types = sorted(file_types_data.items(), 
                                key=lambda x: x[1]["count"], reverse=True)[:10]
            
            for ext, data in sorted_types:
                extensions.append(ext if ext != 'no_extension' else '無擴展名')
                counts.append(data["count"])
                sizes.append(data["size"])
            
            # 使用 Plotly 生成交互式圓餅圖
            fig = make_subplots(
                rows=1, cols=2,
                specs=[[{"type": "pie"}, {"type": "pie"}]],
                subplot_titles=("按文件數量", "按存儲大小")
            )
            
            # 按數量的圓餅圖
            fig.add_trace(
                go.Pie(
                    labels=extensions,
                    values=counts,
                    name="文件數量",
                    hole=0.3,
                    textinfo='label+percent',
                    textposition='auto'
                ),
                row=1, col=1
            )
            
            # 按大小的圓餅圖
            fig.add_trace(
                go.Pie(
                    labels=extensions,
                    values=sizes,
                    name="存儲大小",
                    hole=0.3,
                    textinfo='label+percent',
                    textposition='auto'
                ),
                row=1, col=2
            )
            
            fig.update_layout(
                title_text="文件類型分布分析",
                title_x=0.5,
                showlegend=True,
                height=500
            )
            
            # 保存交互式版本
            html_path = os.path.join(output_dir, "file_types_pie_chart.html")
            fig.write_html(html_path)
            
            # 保存靜態圖片版本
            png_path = os.path.join(output_dir, "file_types_pie_chart.png")
            fig.write_image(png_path, width=1200, height=500)
            
            return {
                "name": "文件類型圓餅圖",
                "type": "pie_chart",
                "html_path": html_path,
                "png_path": png_path,
                "description": "顯示目錄中不同文件類型的分布情況"
            }
            
        except Exception as e:
            self.logger.error(f"圓餅圖生成失敗: {e}")
            raise
    
    async def generate_size_distribution_chart(self, size_data: Dict[str, Any], 
                                             output_dir: str) -> Dict[str, str]:
        """生成文件大小分布圖"""
        try:
            # 準備大小分類數據
            categories = list(size_data["size_categories"].keys())
            values = list(size_data["size_categories"].values())
            
            # 創建柱狀圖
            fig = go.Figure()
            
            colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7']
            
            fig.add_trace(
                go.Bar(
                    x=categories,
                    y=values,
                    marker_color=colors[:len(categories)],
                    text=values,
                    textposition='auto',
                    name='文件數量'
                )
            )
            
            fig.update_layout(
                title="文件大小分布",
                xaxis_title="大小分類",
                yaxis_title="文件數量",
                title_x=0.5,
                height=400
            )
            
            # 添加大小分類說明
            category_labels = {
                'tiny': '微小 (< 1KB)',
                'small': '小 (1KB - 1MB)',
                'medium': '中等 (1MB - 10MB)',
                'large': '大 (10MB - 100MB)',
                'huge': '巨大 (> 100MB)'
            }
            
            fig.update_xaxes(
                ticktext=[category_labels.get(cat, cat) for cat in categories],
                tickvals=categories
            )
            
            # 保存文件
            html_path = os.path.join(output_dir, "size_distribution.html")
            png_path = os.path.join(output_dir, "size_distribution.png")
            
            fig.write_html(html_path)
            fig.write_image(png_path, width=800, height=400)
            
            return {
                "name": "文件大小分布圖",
                "type": "bar_chart",
                "html_path": html_path,
                "png_path": png_path,
                "description": "顯示不同大小分類文件的數量分布"
            }
            
        except Exception as e:
            self.logger.error(f"大小分布圖生成失敗: {e}")
            raise
    
    async def generate_time_analysis_chart(self, time_data: Dict[str, Any], 
                                         output_dir: str) -> Dict[str, str]:
        """生成時間分析圖"""
        try:
            # 創建子圖
            fig = make_subplots(
                rows=2, cols=2,
                subplot_titles=(
                    "按年份分布", "最近活動",
                    "月份分布（今年）", "時間跨度"
                ),
                specs=[
                    [{"type": "bar"}, {"type": "bar"}],
                    [{"type": "bar"}, {"type": "indicator"}]
                ]
            )
            
            # 1. 按年份分布
            if "by_year" in time_data:
                years = list(time_data["by_year"].keys())
                year_counts = list(time_data["by_year"].values())
                
                fig.add_trace(
                    go.Bar(x=years, y=year_counts, name="年份分布"),
                    row=1, col=1
                )
            
            # 2. 最近活動
            if "recent_activity" in time_data:
                activities = list(time_data["recent_activity"].keys())
                activity_counts = list(time_data["recent_activity"].values())
                
                fig.add_trace(
                    go.Bar(x=activities, y=activity_counts, name="最近活動"),
                    row=1, col=2
                )
            
            # 3. 月份分布
            if "by_month_current_year" in time_data:
                months = list(time_data["by_month_current_year"].keys())
                month_counts = list(time_data["by_month_current_year"].values())
                
                fig.add_trace(
                    go.Bar(x=months, y=month_counts, name="月份分布"),
                    row=2, col=1
                )
            
            # 4. 時間跨度指示器
            time_span = time_data.get("time_span_days", 0)
            fig.add_trace(
                go.Indicator(
                    mode="gauge+number",
                    value=time_span,
                    title={"text": "時間跨度（天）"},
                    gauge={
                        "axis": {"range": [None, max(time_span * 1.2, 365)]},
                        "bar": {"color": "darkblue"},
                        "steps": [
                            {"range": [0, 30], "color": "lightgray"},
                            {"range": [30, 365], "color": "gray"}
                        ],
                        "threshold": {
                            "line": {"color": "red", "width": 4},
                            "thickness": 0.75,
                            "value": 365
                        }
                    }
                ),
                row=2, col=2
            )
            
            fig.update_layout(
                title="文件時間分析",
                title_x=0.5,
                height=600,
                showlegend=False
            )
            
            # 保存文件
            html_path = os.path.join(output_dir, "time_analysis.html")
            png_path = os.path.join(output_dir, "time_analysis.png")
            
            fig.write_html(html_path)
            fig.write_image(png_path, width=1000, height=600)
            
            return {
                "name": "時間分析圖",
                "type": "time_analysis",
                "html_path": html_path,
                "png_path": png_path,
                "description": "分析文件的創建和修改時間模式"
            }
            
        except Exception as e:
            self.logger.error(f"時間分析圖生成失敗: {e}")
            raise
    
    async def generate_depth_distribution_chart(self, depth_data: Dict[str, Any], 
                                              output_dir: str) -> Dict[str, str]:
        """生成目錄深度分布圖"""
        try:
            if "depth_distribution" not in depth_data:
                return {"error": "沒有深度分布數據"}
            
            depths = list(depth_data["depth_distribution"].keys())
            counts = list(depth_data["depth_distribution"].values())
            
            fig = go.Figure()
            
            fig.add_trace(
                go.Scatter(
                    x=depths,
                    y=counts,
                    mode='lines+markers',
                    name='文件數量',
                    line=dict(width=3),
                    marker=dict(size=8)
                )
            )
            
            fig.update_layout(
                title="目錄深度分布",
                xaxis_title="目錄深度",
                yaxis_title="文件數量",
                title_x=0.5,
                height=400
            )
            
            # 添加平均深度線
            avg_depth = depth_data.get("average_depth", 0)
            fig.add_hline(
                y=avg_depth, 
                line_dash="dash", 
                line_color="red",
                annotation_text=f"平均深度: {avg_depth:.1f}"
            )
            
            # 保存文件
            html_path = os.path.join(output_dir, "depth_distribution.html")
            png_path = os.path.join(output_dir, "depth_distribution.png")
            
            fig.write_html(html_path)
            fig.write_image(png_path, width=800, height=400)
            
            return {
                "name": "目錄深度分布圖",
                "type": "line_chart",
                "html_path": html_path,
                "png_path": png_path,
                "description": "顯示文件在不同目錄深度的分布情況"
            }
            
        except Exception as e:
            self.logger.error(f"深度分布圖生成失敗: {e}")
            raise
    
    async def generate_large_files_chart(self, large_files: List[Dict[str, Any]], 
                                       output_dir: str) -> Dict[str, str]:
        """生成大文件分析圖"""
        try:
            if not large_files:
                return {"error": "沒有大文件數據"}
            
            # 取前15個最大的文件
            top_files = large_files[:15]
            
            names = [f["name"][:30] + "..." if len(f["name"]) > 30 else f["name"] 
                    for f in top_files]
            sizes = [f["size"] for f in top_files]
            size_humans = [f["size_human"] for f in top_files]
            
            fig = go.Figure()
            
            fig.add_trace(
                go.Bar(
                    y=names,
                    x=sizes,
                    orientation='h',
                    text=size_humans,
                    textposition='auto',
                    name='文件大小'
                )
            )
            
            fig.update_layout(
                title="大文件排行榜",
                xaxis_title="文件大小 (字節)",
                yaxis_title="文件名",
                title_x=0.5,
                height=max(400, len(top_files) * 30),
                margin=dict(l=200)  # 增加左邊距以顯示文件名
            )
            
            # 保存文件
            html_path = os.path.join(output_dir, "large_files.html")
            png_path = os.path.join(output_dir, "large_files.png")
            
            fig.write_html(html_path)
            fig.write_image(png_path, width=1000, height=max(400, len(top_files) * 30))
            
            return {
                "name": "大文件分析圖",
                "type": "horizontal_bar",
                "html_path": html_path,
                "png_path": png_path,
                "description": "顯示目錄中最大的文件"
            }
            
        except Exception as e:
            self.logger.error(f"大文件圖生成失敗: {e}")
            raise
    
    async def generate_dashboard(self, stats_data: Dict[str, Any], 
                               output_dir: str) -> Dict[str, str]:
        """生成綜合儀表板"""
        try:
            # 創建4x2的子圖佈局
            fig = make_subplots(
                rows=3, cols=2,
                subplot_titles=(
                    "基本統計", "文件類型（TOP 5）",
                    "大小分類", "時間活動",
                    "重複文件統計", "存儲效率"
                ),
                specs=[
                    [{"type": "indicator"}, {"type": "pie"}],
                    [{"type": "bar"}, {"type": "bar"}],
                    [{"type": "indicator"}, {"type": "indicator"}]
                ]
            )
            
            # 1. 基本統計指示器
            basic_stats = stats_data.get("basic_stats", {})
            fig.add_trace(
                go.Indicator(
                    mode="number",
                    value=basic_stats.get("total_files", 0),
                    title={"text": "總文件數"},
                    number={"font": {"size": 40}}
                ),
                row=1, col=1
            )
            
            # 2. 文件類型圓餅圖（TOP 5）
            if "file_types" in stats_data:
                file_types = stats_data["file_types"]["by_extension"]
                top_types = sorted(file_types.items(), 
                                 key=lambda x: x[1]["count"], reverse=True)[:5]
                
                labels = [item[0] for item in top_types]
                values = [item[1]["count"] for item in top_types]
                
                fig.add_trace(
                    go.Pie(
                        labels=labels,
                        values=values,
                        hole=0.3
                    ),
                    row=1, col=2
                )
            
            # 3. 大小分類
            if "size_analysis" in stats_data:
                size_cats = stats_data["size_analysis"]["size_categories"]
                fig.add_trace(
                    go.Bar(
                        x=list(size_cats.keys()),
                        y=list(size_cats.values())
                    ),
                    row=2, col=1
                )
            
            # 4. 最近活動
            if "time_analysis" in stats_data:
                recent = stats_data["time_analysis"]["recent_activity"]
                fig.add_trace(
                    go.Bar(
                        x=list(recent.keys()),
                        y=list(recent.values())
                    ),
                    row=2, col=2
                )
            
            # 5. 重複文件統計
            if "duplicates" in stats_data:
                duplicate_groups = stats_data["duplicates"]["total_duplicate_groups"]
                fig.add_trace(
                    go.Indicator(
                        mode="number",
                        value=duplicate_groups,
                        title={"text": "重複文件組"},
                        number={"font": {"size": 30}}
                    ),
                    row=3, col=1
                )
            
            # 6. 存儲效率
            total_size = basic_stats.get("total_size", 1)
            wasted_space = stats_data.get("duplicates", {}).get("wasted_space", 0)
            efficiency = ((total_size - wasted_space) / total_size * 100) if total_size > 0 else 100
            
            fig.add_trace(
                go.Indicator(
                    mode="gauge+number",
                    value=efficiency,
                    title={"text": "存儲效率 (%)"},
                    gauge={
                        "axis": {"range": [None, 100]},
                        "bar": {"color": "darkgreen"},
                        "steps": [
                            {"range": [0, 50], "color": "lightgray"},
                            {"range": [50, 80], "color": "yellow"},
                            {"range": [80, 100], "color": "lightgreen"}
                        ]
                    }
                ),
                row=3, col=2
            )
            
            fig.update_layout(
                title="目錄分析儀表板",
                title_x=0.5,
                height=800,
                showlegend=False
            )
            
            # 保存文件
            html_path = os.path.join(output_dir, "dashboard.html")
            png_path = os.path.join(output_dir, "dashboard.png")
            
            fig.write_html(html_path)
            fig.write_image(png_path, width=1200, height=800)
            
            return {
                "name": "綜合儀表板",
                "type": "dashboard",
                "html_path": html_path,
                "png_path": png_path,
                "description": "目錄分析的綜合概覽儀表板"
            }
            
        except Exception as e:
            self.logger.error(f"儀表板生成失敗: {e}")
            raise
    
    async def generate_custom_chart(self, chart_config: Dict[str, Any], 
                                  data: Dict[str, Any], 
                                  output_dir: str) -> Dict[str, str]:
        """生成自定義圖表"""
        try:
            chart_type = chart_config.get("type", "bar")
            title = chart_config.get("title", "自定義圖表")
            
            if chart_type == "pie":
                fig = px.pie(
                    values=data["values"],
                    names=data["labels"],
                    title=title
                )
            elif chart_type == "bar":
                fig = px.bar(
                    x=data["x"],
                    y=data["y"],
                    title=title
                )
            elif chart_type == "line":
                fig = px.line(
                    x=data["x"],
                    y=data["y"],
                    title=title
                )
            else:
                raise ValueError(f"不支持的圖表類型: {chart_type}")
            
            # 保存文件
            filename = chart_config.get("filename", "custom_chart")
            html_path = os.path.join(output_dir, f"{filename}.html")
            png_path = os.path.join(output_dir, f"{filename}.png")
            
            fig.write_html(html_path)
            fig.write_image(png_path)
            
            return {
                "name": title,
                "type": chart_type,
                "html_path": html_path,
                "png_path": png_path,
                "description": chart_config.get("description", "自定義生成的圖表")
            }
            
        except Exception as e:
            self.logger.error(f"自定義圖表生成失敗: {e}")
            raise


# 測試函數
async def test_chart_generator():
    """測試圖表生成器"""
    generator = ChartGenerator()
    
    # 創建測試數據
    test_stats = {
        "basic_stats": {
            "total_files": 150,
            "total_size": 1024*1024*100,
            "average_file_size": 1024*700
        },
        "file_types": {
            "by_extension": {
                ".py": {"count": 50, "size": 1024*1024*20},
                ".txt": {"count": 30, "size": 1024*1024*5},
                ".jpg": {"count": 20, "size": 1024*1024*30},
                ".md": {"count": 15, "size": 1024*1024*2},
                ".json": {"count": 10, "size": 1024*1024*1}
            }
        },
        "size_analysis": {
            "size_categories": {
                "tiny": 50,
                "small": 70,
                "medium": 20,
                "large": 8,
                "huge": 2
            }
        },
        "time_analysis": {
            "by_year": {2023: 100, 2024: 50},
            "recent_activity": {
                "last_24h": 5,
                "last_week": 15,
                "last_month": 45,
                "last_year": 120
            }
        },
        "large_files": [
            {"name": "large_video.mp4", "size": 100*1024*1024, "size_human": "100 MB"},
            {"name": "database.db", "size": 50*1024*1024, "size_human": "50 MB"}
        ]
    }
    
    output_dir = "./test_output"
    os.makedirs(output_dir, exist_ok=True)
    
    print("生成測試圖表...")
    charts = await generator.generate_all_charts(test_stats, output_dir)
    
    print(f"成功生成 {len(charts)} 個圖表:")
    for chart in charts:
        print(f"  - {chart['name']}: {chart.get('html_path', 'N/A')}")


if __name__ == "__main__":
    asyncio.run(test_chart_generator())