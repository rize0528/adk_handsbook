# Data Science Agent 完整實作指南

> 端到端數據科學工作流程自動化系統

## 📑 目錄

1. [Agent 概覽](#-agent-概覽)
2. [架構設計](#-架構設計)
3. [核心組件實作](#-核心組件實作)
4. [工具開發詳解](#-工具開發詳解)
5. [完整實作流程](#-完整實作流程)
6. [高級功能](#-高級功能)
7. [部署與優化](#-部署與優化)

---

## 🎯 Agent 概覽

### 功能特色
- **🔍 智能數據查詢**：自然語言轉 SQL (NL2SQL)
- **📊 自動數據分析**：統計分析、趨勢檢測、異常發現
- **📈 可視化生成**：自動生成圖表和儀表板
- **🤖 機器學習**：自動模型訓練和評估
- **📋 報告生成**：結構化分析報告和洞察

### 技術棧
- **數據源**：BigQuery、Cloud SQL、CSV files
- **分析引擎**：pandas、numpy、scikit-learn、BigQuery ML
- **可視化**：matplotlib、plotly、seaborn
- **模型**：Gemini Pro for NL2SQL, Gemini Flash for analysis
- **部署**：Vertex AI Agent Engines

### 複雜度指標
- **開發時間**：4-6 週
- **技能要求**：⭐⭐⭐⭐⭐ (專家級)
- **維護難度**：⭐⭐⭐⭐ (高)

---

## 🏗️ 架構設計

### 系統架構圖

```mermaid
graph TB
    subgraph "Data Science Agent System"
        A[Main Coordinator Agent] --> B[BigQuery Specialist]
        A --> C[Analytics Specialist]
        A --> D[Visualization Specialist]
        A --> E[ML Specialist]
        
        B --> F[SQL Query Tool]
        B --> G[Schema Analysis Tool]
        B --> H[Data Validation Tool]
        
        C --> I[Statistical Analysis Tool]
        C --> J[Trend Detection Tool]
        C --> K[Anomaly Detection Tool]
        
        D --> L[Chart Generation Tool]
        D --> M[Dashboard Tool]
        D --> N[Report Export Tool]
        
        E --> O[Model Training Tool]
        E --> P[Model Evaluation Tool]
        E --> Q[Prediction Tool]
    end
    
    subgraph "External Services"
        R[BigQuery]
        S[Cloud Storage]
        T[Vertex AI]
        U[Visualization APIs]
    end
    
    B -.-> R
    C -.-> S
    D -.-> U
    E -.-> T
```

### 核心架構模式

#### 1. 專業化分工模式
```python
# 主協調 Agent
main_coordinator = Agent(
    name="data_science_coordinator",
    instruction="""
    你是數據科學項目協調者，負責：
    1. 理解用戶的數據分析需求
    2. 分解複雜的分析任務
    3. 協調專業 Agent 執行
    4. 整合分析結果並生成報告
    
    可用的專業 Agent：
    - bigquery_specialist: SQL查詢和數據提取
    - analytics_specialist: 統計分析和數據科學
    - visualization_specialist: 圖表和可視化
    - ml_specialist: 機器學習和預測模型
    """,
    sub_agents=[
        bigquery_specialist,
        analytics_specialist, 
        visualization_specialist,
        ml_specialist
    ],
    tools=[
        orchestrate_workflow,
        generate_final_report,
        export_results
    ]
)
```

#### 2. 漸進式工作流程
```python
class DataScienceWorkflow:
    """數據科學工作流程管理"""
    
    WORKFLOW_STAGES = [
        "requirement_analysis",    # 需求分析
        "data_exploration",       # 數據探索  
        "data_preparation",       # 數據準備
        "analysis_execution",     # 分析執行
        "insight_generation",     # 洞察生成
        "visualization_creation", # 可視化創建
        "report_compilation"      # 報告編製
    ]
    
    def __init__(self, coordinator_agent: Agent):
        self.coordinator = coordinator_agent
        self.stage_handlers = {
            "requirement_analysis": self.analyze_requirements,
            "data_exploration": self.explore_data,
            "data_preparation": self.prepare_data,
            "analysis_execution": self.execute_analysis,
            "insight_generation": self.generate_insights,
            "visualization_creation": self.create_visualizations,
            "report_compilation": self.compile_report
        }
    
    def execute_complete_workflow(
        self, 
        user_request: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """執行完整的數據科學工作流程"""
        
        workflow_context = {
            "original_request": user_request,
            "user_context": context,
            "stage_results": {},
            "artifacts": [],
            "current_stage": None
        }
        
        for stage in self.WORKFLOW_STAGES:
            try:
                workflow_context["current_stage"] = stage
                stage_result = self.stage_handlers[stage](workflow_context)
                
                workflow_context["stage_results"][stage] = stage_result
                
                # 檢查是否需要人工介入
                if stage_result.get("requires_approval"):
                    approval = self.request_human_approval(stage, stage_result)
                    if not approval["approved"]:
                        return self.handle_workflow_rejection(stage, approval)
                
            except Exception as e:
                return self.handle_workflow_error(stage, e, workflow_context)
        
        return self.finalize_workflow(workflow_context)
```

---

## 🧩 核心組件實作

### 1. BigQuery 專業 Agent

```python
# data_science/sub_agents/bigquery_specialist.py
from google.adk.agents import Agent
from google.cloud import bigquery
from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)

def create_bigquery_specialist() -> Agent:
    """創建 BigQuery 專業 Agent"""
    
    return Agent(
        name="bigquery_specialist",
        model="gemini-pro",
        description="專門處理 BigQuery 數據查詢、架構分析和數據驗證",
        instruction="""
        你是 BigQuery 專家，負責：
        
        # 核心職責
        1. 將自然語言需求轉換為 SQL 查詢
        2. 分析數據庫架構和表關係
        3. 執行數據品質檢查和驗證
        4. 優化查詢性能
        
        # SQL 生成規則
        - 總是使用參數化查詢防止注入
        - 添加適當的 LIMIT 子句避免大結果集
        - 使用 EXPLAIN 分析查詢計劃
        - 考慮分區和叢集優化
        
        # 數據安全
        - 檢查數據敏感性和存取權限
        - 遵循數據治理政策
        - 記錄所有數據存取活動
        
        當前可用數據庫架構：
        {database_schema}
        """,
        tools=[
            nl2sql_converter,
            execute_bigquery,
            analyze_schema,
            validate_data_quality,
            optimize_query_performance
        ]
    )

def nl2sql_converter(
    natural_language_query: str,
    context_tables: List[str],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """自然語言轉 SQL 工具"""
    
    try:
        # 獲取相關表的架構資訊
        schema_info = get_tables_schema(context_tables)
        
        # 構建轉換提示
        conversion_prompt = f"""
        將以下自然語言查詢轉換為 BigQuery SQL：
        
        查詢需求：{natural_language_query}
        
        可用的表和架構：
        {format_schema_for_prompt(schema_info)}
        
        SQL 生成要求：
        1. 使用標準 BigQuery 語法
        2. 添加適當的 WHERE 子句過濾條件
        3. 包含 LIMIT 子句（預設1000行）
        4. 使用別名提高可讀性
        5. 添加註釋說明查詢邏輯
        
        只返回 SQL 查詢，不要其他說明。
        """
        
        # 使用 LLM 生成 SQL
        from google.genai import GenerativeModel
        model = GenerativeModel("gemini-pro")
        
        response = model.generate_content(conversion_prompt)
        sql_query = response.text.strip()
        
        # 清理和驗證 SQL
        cleaned_sql = clean_and_validate_sql(sql_query)
        
        # 記錄轉換歷史
        log_nl2sql_conversion(
            natural_language_query,
            cleaned_sql,
            tool_context.state
        )
        
        return {
            "status": "success",
            "original_query": natural_language_query,
            "generated_sql": cleaned_sql,
            "tables_used": context_tables,
            "estimated_cost": estimate_query_cost(cleaned_sql)
        }
        
    except Exception as e:
        logger.error(f"NL2SQL 轉換失敗: {e}")
        return {
            "status": "error",
            "error": f"SQL 生成失敗: {str(e)}",
            "original_query": natural_language_query
        }

def execute_bigquery(
    sql_query: str,
    dry_run: bool = False,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """執行 BigQuery 查詢工具"""
    
    try:
        client = bigquery.Client()
        
        # 配置查詢作業
        job_config = bigquery.QueryJobConfig()
        job_config.dry_run = dry_run
        job_config.use_query_cache = True
        
        # 安全檢查
        security_check = perform_security_check(sql_query)
        if not security_check["safe"]:
            return {
                "status": "security_error",
                "error": security_check["reason"]
            }
        
        # 執行查詢
        query_job = client.query(sql_query, job_config=job_config)
        
        if dry_run:
            # 乾運行：只驗證查詢語法和成本估算
            return {
                "status": "dry_run_success",
                "sql_query": sql_query,
                "estimated_bytes": query_job.total_bytes_processed,
                "estimated_cost": calculate_query_cost(query_job.total_bytes_processed)
            }
        
        # 等待查詢完成
        results = query_job.result()
        
        # 轉換結果為結構化格式
        data_rows = []
        for row in results:
            row_dict = {}
            for field in results.schema:
                row_dict[field.name] = row[field.name]
            data_rows.append(row_dict)
        
        # 生成結果統計
        result_stats = {
            "row_count": len(data_rows),
            "column_count": len(results.schema),
            "bytes_processed": query_job.total_bytes_processed,
            "execution_time": query_job.ended - query_job.started
        }
        
        # 儲存查詢結果到狀態
        store_query_results(
            sql_query, data_rows, result_stats, tool_context.state
        )
        
        return {
            "status": "success",
            "sql_query": sql_query,
            "data": data_rows,
            "statistics": result_stats,
            "schema": [{"name": f.name, "type": f.field_type} for f in results.schema]
        }
        
    except Exception as e:
        logger.error(f"BigQuery 執行失敗: {e}")
        return {
            "status": "error",
            "error": f"查詢執行失敗: {str(e)}",
            "sql_query": sql_query
        }

def analyze_schema(
    table_patterns: List[str],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """分析資料庫架構工具"""
    
    try:
        client = bigquery.Client()
        schema_analysis = {}
        
        for pattern in table_patterns:
            # 查詢匹配的表
            tables_query = f"""
            SELECT 
                table_catalog,
                table_schema,
                table_name,
                table_type,
                creation_time,
                ddl
            FROM `{client.project}.INFORMATION_SCHEMA.TABLES`
            WHERE table_name LIKE '{pattern}'
            ORDER BY table_name
            """
            
            tables_result = client.query(tables_query).result()
            
            for table_row in tables_result:
                table_id = f"{table_row.table_schema}.{table_row.table_name}"
                
                # 獲取欄位資訊
                columns_query = f"""
                SELECT 
                    column_name,
                    data_type,
                    is_nullable,
                    column_default,
                    is_partitioning_column,
                    clustering_ordinal_position
                FROM `{client.project}.{table_row.table_schema}.INFORMATION_SCHEMA.COLUMNS`
                WHERE table_name = '{table_row.table_name}'
                ORDER BY ordinal_position
                """
                
                columns_result = client.query(columns_query).result()
                
                columns_info = []
                for col_row in columns_result:
                    columns_info.append({
                        "name": col_row.column_name,
                        "type": col_row.data_type,
                        "nullable": col_row.is_nullable,
                        "default": col_row.column_default,
                        "is_partition": col_row.is_partitioning_column,
                        "cluster_position": col_row.clustering_ordinal_position
                    })
                
                schema_analysis[table_id] = {
                    "table_info": {
                        "name": table_row.table_name,
                        "schema": table_row.table_schema,
                        "type": table_row.table_type,
                        "created": table_row.creation_time.isoformat() if table_row.creation_time else None
                    },
                    "columns": columns_info,
                    "column_count": len(columns_info),
                    "ddl": table_row.ddl
                }
        
        # 生成架構摘要
        summary = generate_schema_summary(schema_analysis)
        
        # 儲存架構分析結果
        tool_context.state["schema_analysis"] = {
            "analysis": schema_analysis,
            "summary": summary,
            "analyzed_at": datetime.now().isoformat()
        }
        
        return {
            "status": "success",
            "schema_analysis": schema_analysis,
            "summary": summary,
            "tables_analyzed": len(schema_analysis)
        }
        
    except Exception as e:
        logger.error(f"架構分析失敗: {e}")
        return {
            "status": "error",
            "error": f"架構分析失敗: {str(e)}"
        }
```

### 2. 分析專業 Agent

```python
# data_science/sub_agents/analytics_specialist.py
import pandas as pd
import numpy as np
from scipy import stats
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
import logging

logger = logging.getLogger(__name__)

def create_analytics_specialist() -> Agent:
    """創建分析專業 Agent"""
    
    return Agent(
        name="analytics_specialist",
        model="gemini-flash",
        description="專門處理統計分析、趨勢檢測和數據科學分析",
        instruction="""
        你是數據分析專家，負責：
        
        # 核心職責
        1. 執行描述性統計分析
        2. 進行推論性統計檢驗
        3. 檢測數據趨勢和模式
        4. 執行聚類和降維分析
        5. 發現異常和洞察
        
        # 分析原則
        - 總是進行數據品質檢查
        - 選擇適當的統計方法
        - 解釋統計顯著性
        - 提供可操作的洞察
        - 考慮業務背景和限制
        
        # 輸出要求
        - 結構化的分析結果
        - 清晰的統計解釋
        - 視覺化建議
        - 後續分析建議
        """,
        tools=[
            descriptive_statistics,
            correlation_analysis,
            trend_detection,
            anomaly_detection,
            clustering_analysis,
            hypothesis_testing
        ]
    )

def descriptive_statistics(
    data_source: str,
    columns: List[str],
    groupby_columns: List[str] = None,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """描述性統計分析工具"""
    
    try:
        # 從狀態中獲取數據
        data_df = get_dataframe_from_state(data_source, tool_context.state)
        
        if data_df is None:
            return {
                "status": "error",
                "error": f"未找到數據源: {data_source}"
            }
        
        # 選擇分析欄位
        if columns:
            numeric_columns = [col for col in columns if col in data_df.columns and pd.api.types.is_numeric_dtype(data_df[col])]
        else:
            numeric_columns = data_df.select_dtypes(include=[np.number]).columns.tolist()
        
        if not numeric_columns:
            return {
                "status": "error",
                "error": "沒有找到數值型欄位進行分析"
            }
        
        analysis_results = {}
        
        if groupby_columns:
            # 分組統計分析
            for group_col in groupby_columns:
                if group_col in data_df.columns:
                    grouped_stats = {}
                    for num_col in numeric_columns:
                        group_analysis = data_df.groupby(group_col)[num_col].describe()
                        grouped_stats[num_col] = group_analysis.to_dict()
                    
                    analysis_results[f"grouped_by_{group_col}"] = grouped_stats
        
        # 整體統計分析
        overall_stats = {}
        for col in numeric_columns:
            series = data_df[col]
            
            stats_dict = {
                "count": int(series.count()),
                "mean": float(series.mean()),
                "median": float(series.median()),
                "std": float(series.std()),
                "min": float(series.min()),
                "max": float(series.max()),
                "q25": float(series.quantile(0.25)),
                "q75": float(series.quantile(0.75)),
                "skewness": float(stats.skew(series.dropna())),
                "kurtosis": float(stats.kurtosis(series.dropna())),
                "missing_values": int(series.isnull().sum()),
                "missing_percentage": float((series.isnull().sum() / len(series)) * 100)
            }
            
            # 異常值檢測 (IQR 方法)
            Q1 = stats_dict["q25"]
            Q3 = stats_dict["q75"]
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            outliers = series[(series < lower_bound) | (series > upper_bound)]
            stats_dict["outliers_count"] = len(outliers)
            stats_dict["outliers_percentage"] = float((len(outliers) / len(series)) * 100)
            
            overall_stats[col] = stats_dict
        
        analysis_results["overall_statistics"] = overall_stats
        
        # 生成分析摘要
        summary = generate_descriptive_summary(overall_stats)
        
        # 儲存分析結果
        store_analysis_results(
            "descriptive_statistics",
            analysis_results,
            tool_context.state
        )
        
        return {
            "status": "success",
            "analysis_type": "descriptive_statistics",
            "results": analysis_results,
            "summary": summary,
            "columns_analyzed": numeric_columns
        }
        
    except Exception as e:
        logger.error(f"描述性統計分析失敗: {e}")
        return {
            "status": "error",
            "error": f"統計分析失敗: {str(e)}"
        }

def correlation_analysis(
    data_source: str,
    method: str = "pearson",
    threshold: float = 0.5,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """相關性分析工具"""
    
    try:
        data_df = get_dataframe_from_state(data_source, tool_context.state)
        
        # 選擇數值型欄位
        numeric_df = data_df.select_dtypes(include=[np.number])
        
        if numeric_df.shape[1] < 2:
            return {
                "status": "error",
                "error": "至少需要兩個數值型欄位進行相關性分析"
            }
        
        # 計算相關性矩陣
        if method == "pearson":
            corr_matrix = numeric_df.corr(method='pearson')
        elif method == "spearman":
            corr_matrix = numeric_df.corr(method='spearman')
        elif method == "kendall":
            corr_matrix = numeric_df.corr(method='kendall')
        else:
            return {
                "status": "error",
                "error": f"不支援的相關性方法: {method}"
            }
        
        # 找出高相關性對
        high_correlations = []
        for i in range(len(corr_matrix.columns)):
            for j in range(i+1, len(corr_matrix.columns)):
                col1 = corr_matrix.columns[i]
                col2 = corr_matrix.columns[j]
                corr_value = corr_matrix.iloc[i, j]
                
                if abs(corr_value) >= threshold:
                    high_correlations.append({
                        "variable1": col1,
                        "variable2": col2,
                        "correlation": float(corr_value),
                        "strength": categorize_correlation_strength(abs(corr_value)),
                        "direction": "positive" if corr_value > 0 else "negative"
                    })
        
        # 排序高相關性對
        high_correlations.sort(key=lambda x: abs(x["correlation"]), reverse=True)
        
        # 生成相關性洞察
        insights = generate_correlation_insights(high_correlations, corr_matrix)
        
        analysis_results = {
            "correlation_matrix": corr_matrix.to_dict(),
            "high_correlations": high_correlations,
            "method": method,
            "threshold": threshold,
            "insights": insights
        }
        
        # 儲存結果
        store_analysis_results(
            "correlation_analysis",
            analysis_results,
            tool_context.state
        )
        
        return {
            "status": "success",
            "analysis_type": "correlation_analysis",
            "results": analysis_results,
            "high_correlations_count": len(high_correlations)
        }
        
    except Exception as e:
        logger.error(f"相關性分析失敗: {e}")
        return {
            "status": "error",
            "error": f"相關性分析失敗: {str(e)}"
        }

def trend_detection(
    data_source: str,
    time_column: str,
    value_columns: List[str],
    trend_window: int = 30,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """趨勢檢測工具"""
    
    try:
        data_df = get_dataframe_from_state(data_source, tool_context.state)
        
        # 轉換時間欄位
        if time_column not in data_df.columns:
            return {
                "status": "error",
                "error": f"時間欄位 {time_column} 不存在"
            }
        
        data_df[time_column] = pd.to_datetime(data_df[time_column])
        data_df = data_df.sort_values(time_column)
        
        trend_results = {}
        
        for value_col in value_columns:
            if value_col not in data_df.columns:
                continue
            
            if not pd.api.types.is_numeric_dtype(data_df[value_col]):
                continue
            
            # 準備時間序列數據
            ts_data = data_df[[time_column, value_col]].dropna()
            ts_data.set_index(time_column, inplace=True)
            
            # 計算移動平均
            ts_data[f'{value_col}_ma'] = ts_data[value_col].rolling(
                window=min(trend_window, len(ts_data))
            ).mean()
            
            # 趨勢檢測 (線性回歸)
            from sklearn.linear_model import LinearRegression
            
            # 準備回歸數據
            X = np.arange(len(ts_data)).reshape(-1, 1)
            y = ts_data[value_col].values
            
            # 擬合線性模型
            model = LinearRegression()
            model.fit(X, y)
            
            # 計算趨勢統計
            slope = model.coef_[0]
            r_squared = model.score(X, y)
            
            # 趨勢方向和強度
            if abs(slope) < 0.01:
                trend_direction = "stable"
            elif slope > 0:
                trend_direction = "increasing"
            else:
                trend_direction = "decreasing"
            
            trend_strength = categorize_trend_strength(r_squared)
            
            # 季節性檢測 (簡化版)
            seasonality_score = detect_seasonality(ts_data[value_col])
            
            # 變化點檢測
            change_points = detect_change_points(ts_data[value_col])
            
            trend_results[value_col] = {
                "trend_direction": trend_direction,
                "trend_strength": trend_strength,
                "slope": float(slope),
                "r_squared": float(r_squared),
                "seasonality_score": seasonality_score,
                "change_points": change_points,
                "data_points": len(ts_data),
                "time_range": {
                    "start": ts_data.index.min().isoformat(),
                    "end": ts_data.index.max().isoformat()
                }
            }
        
        # 生成趨勢洞察
        insights = generate_trend_insights(trend_results)
        
        analysis_results = {
            "trend_analysis": trend_results,
            "parameters": {
                "time_column": time_column,
                "value_columns": value_columns,
                "trend_window": trend_window
            },
            "insights": insights
        }
        
        # 儲存結果
        store_analysis_results(
            "trend_detection", 
            analysis_results,
            tool_context.state
        )
        
        return {
            "status": "success",
            "analysis_type": "trend_detection",
            "results": analysis_results,
            "variables_analyzed": len(trend_results)
        }
        
    except Exception as e:
        logger.error(f"趨勢檢測失敗: {e}")
        return {
            "status": "error",
            "error": f"趨勢檢測失敗: {str(e)}"
        }
```

這個 Data Science Agent 實作展示了企業級數據科學工作流程的完整自動化，包含了從數據查詢到洞察生成的所有關鍵環節。接下來我會繼續完成其他複雜 Agent 和專業 Agent 的詳細實作指南。

你希望我繼續完成剩下的複雜 Agent 實作指南嗎？