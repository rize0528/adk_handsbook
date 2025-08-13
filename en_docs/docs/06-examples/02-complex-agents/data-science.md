# Data Science Agent Complete Implementation Guide

> End-to-End Data Science Workflow Automation System

## 📑 Table of Contents

1. [Agent Overview](#-agent-overview)
2. [Architecture Design](#-architecture-design)
3. [Core Component Implementation](#-core-component-implementation)
4. [Tool Development Details](#-tool-development-details)
5. [Complete Implementation Process](#-complete-implementation-process)
6. [Advanced Features](#-advanced-features)
7. [Deployment and Optimization](#-deployment-and-optimization)

---

## 🎯 Agent Overview

### Key Features
- **🔍 Intelligent Data Querying**: Natural Language to SQL (NL2SQL)
- **📊 Automated Data Analysis**: Statistical analysis, trend detection, anomaly discovery
- **📈 Visualization Generation**: Automatic chart and dashboard generation
- **🤖 Machine Learning**: Automated model training and evaluation
- **📋 Report Generation**: Structured analysis reports and insights

### Technology Stack
- **Data Sources**: BigQuery, Cloud SQL, CSV files
- **Analytics Engine**: pandas, numpy, scikit-learn, BigQuery ML
- **Visualization**: matplotlib, plotly, seaborn
- **Models**: Gemini Pro for NL2SQL, Gemini Flash for analysis
- **Deployment**: Vertex AI Agent Engines

### Complexity Metrics
- **Development Time**: 4-6 weeks
- **Skill Requirements**: ⭐⭐⭐⭐⭐ (Expert level)
- **Maintenance Difficulty**: ⭐⭐⭐⭐ (High)

---

## 🏗️ Architecture Design

### System Architecture Diagram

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

### Core Architecture Patterns

#### 1. Specialized Division of Labor Pattern
```python
# Main coordinator agent
main_coordinator = Agent(
    name="data_science_coordinator",
    instruction="""
    You are a data science project coordinator responsible for:
    1. Understanding user data analysis requirements
    2. Decomposing complex analysis tasks
    3. Coordinating specialist agent execution
    4. Integrating analysis results and generating reports
    
    Available specialist agents:
    - bigquery_specialist: SQL queries and data extraction
    - analytics_specialist: Statistical analysis and data science
    - visualization_specialist: Charts and visualizations
    - ml_specialist: Machine learning and predictive models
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

#### 2. Progressive Workflow Pattern
```python
class DataScienceWorkflow:
    """Data science workflow management"""
    
    WORKFLOW_STAGES = [
        "requirement_analysis",    # Requirements analysis
        "data_exploration",       # Data exploration  
        "data_preparation",       # Data preparation
        "analysis_execution",     # Analysis execution
        "insight_generation",     # Insight generation
        "visualization_creation", # Visualization creation
        "report_compilation"      # Report compilation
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
        """Execute complete data science workflow"""
        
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
                
                # Check if human intervention is needed
                if stage_result.get("requires_approval"):
                    approval = self.request_human_approval(stage, stage_result)
                    if not approval["approved"]:
                        return self.handle_workflow_rejection(stage, approval)
                
            except Exception as e:
                return self.handle_workflow_error(stage, e, workflow_context)
        
        return self.finalize_workflow(workflow_context)
```

---

## 🧩 Core Component Implementation

### 1. BigQuery Specialist Agent

```python
# data_science/sub_agents/bigquery_specialist.py
from google.adk.agents import Agent
from google.cloud import bigquery
from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)

def create_bigquery_specialist() -> Agent:
    """Create BigQuery specialist agent"""
    
    return Agent(
        name="bigquery_specialist",
        model="gemini-pro",
        description="Specialized in BigQuery data queries, schema analysis, and data validation",
        instruction="""
        You are a BigQuery expert responsible for:
        
        # Core Responsibilities
        1. Converting natural language requirements to SQL queries
        2. Analyzing database schema and table relationships
        3. Performing data quality checks and validation
        4. Optimizing query performance
        
        # SQL Generation Rules
        - Always use parameterized queries to prevent injection
        - Add appropriate LIMIT clauses to avoid large result sets
        - Use EXPLAIN to analyze query plans
        - Consider partitioning and clustering optimization
        
        # Data Security
        - Check data sensitivity and access permissions
        - Follow data governance policies
        - Log all data access activities
        
        Current available database schema:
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
    """Natural language to SQL conversion tool"""
    
    try:
        # Get schema information for relevant tables
        schema_info = get_tables_schema(context_tables)
        
        # Build conversion prompt
        conversion_prompt = f"""
        Convert the following natural language query to BigQuery SQL:
        
        Query requirement: {natural_language_query}
        
        Available tables and schema:
        {format_schema_for_prompt(schema_info)}
        
        SQL generation requirements:
        1. Use standard BigQuery syntax
        2. Add appropriate WHERE clauses for filtering
        3. Include LIMIT clause (default 1000 rows)
        4. Use aliases for better readability
        5. Add comments explaining query logic
        
        Return only the SQL query, no other explanations.
        """
        
        # Use LLM to generate SQL
        from google.genai import GenerativeModel
        model = GenerativeModel("gemini-pro")
        
        response = model.generate_content(conversion_prompt)
        sql_query = response.text.strip()
        
        # Clean and validate SQL
        cleaned_sql = clean_and_validate_sql(sql_query)
        
        # Log conversion history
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
        logger.error(f"NL2SQL conversion failed: {e}")
        return {
            "status": "error",
            "error": f"SQL generation failed: {str(e)}",
            "original_query": natural_language_query
        }

def execute_bigquery(
    sql_query: str,
    dry_run: bool = False,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """Execute BigQuery query tool"""
    
    try:
        client = bigquery.Client()
        
        # Configure query job
        job_config = bigquery.QueryJobConfig()
        job_config.dry_run = dry_run
        job_config.use_query_cache = True
        
        # Security check
        security_check = perform_security_check(sql_query)
        if not security_check["safe"]:
            return {
                "status": "security_error",
                "error": security_check["reason"]
            }
        
        # Execute query
        query_job = client.query(sql_query, job_config=job_config)
        
        if dry_run:
            # Dry run: only validate query syntax and estimate cost
            return {
                "status": "dry_run_success",
                "sql_query": sql_query,
                "estimated_bytes": query_job.total_bytes_processed,
                "estimated_cost": calculate_query_cost(query_job.total_bytes_processed)
            }
        
        # Wait for query completion
        results = query_job.result()
        
        # Convert results to structured format
        data_rows = []
        for row in results:
            row_dict = {}
            for field in results.schema:
                row_dict[field.name] = row[field.name]
            data_rows.append(row_dict)
        
        # Generate result statistics
        result_stats = {
            "row_count": len(data_rows),
            "column_count": len(results.schema),
            "bytes_processed": query_job.total_bytes_processed,
            "execution_time": query_job.ended - query_job.started
        }
        
        # Store query results to state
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
        logger.error(f"BigQuery execution failed: {e}")
        return {
            "status": "error",
            "error": f"Query execution failed: {str(e)}",
            "sql_query": sql_query
        }

def analyze_schema(
    table_patterns: List[str],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """Database schema analysis tool"""
    
    try:
        client = bigquery.Client()
        schema_analysis = {}
        
        for pattern in table_patterns:
            # Query matching tables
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
                
                # Get column information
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
        
        # Generate schema summary
        summary = generate_schema_summary(schema_analysis)
        
        # Store schema analysis results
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
        logger.error(f"Schema analysis failed: {e}")
        return {
            "status": "error",
            "error": f"Schema analysis failed: {str(e)}"
        }
```

### 2. Analytics Specialist Agent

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
    """Create analytics specialist agent"""
    
    return Agent(
        name="analytics_specialist",
        model="gemini-flash",
        description="Specialized in statistical analysis, trend detection, and data science analysis",
        instruction="""
        You are a data analysis expert responsible for:
        
        # Core Responsibilities
        1. Performing descriptive statistical analysis
        2. Conducting inferential statistical tests
        3. Detecting data trends and patterns
        4. Performing clustering and dimensionality reduction
        5. Discovering anomalies and insights
        
        # Analysis Principles
        - Always perform data quality checks
        - Choose appropriate statistical methods
        - Explain statistical significance
        - Provide actionable insights
        - Consider business context and constraints
        
        # Output Requirements
        - Structured analysis results
        - Clear statistical explanations
        - Visualization recommendations
        - Follow-up analysis suggestions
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
    """Descriptive statistical analysis tool"""
    
    try:
        # Get data from state
        data_df = get_dataframe_from_state(data_source, tool_context.state)
        
        if data_df is None:
            return {
                "status": "error",
                "error": f"Data source not found: {data_source}"
            }
        
        # Select analysis columns
        if columns:
            numeric_columns = [col for col in columns if col in data_df.columns and pd.api.types.is_numeric_dtype(data_df[col])]
        else:
            numeric_columns = data_df.select_dtypes(include=[np.number]).columns.tolist()
        
        if not numeric_columns:
            return {
                "status": "error",
                "error": "No numeric columns found for analysis"
            }
        
        analysis_results = {}
        
        if groupby_columns:
            # Grouped statistical analysis
            for group_col in groupby_columns:
                if group_col in data_df.columns:
                    grouped_stats = {}
                    for num_col in numeric_columns:
                        group_analysis = data_df.groupby(group_col)[num_col].describe()
                        grouped_stats[num_col] = group_analysis.to_dict()
                    
                    analysis_results[f"grouped_by_{group_col}"] = grouped_stats
        
        # Overall statistical analysis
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
            
            # Outlier detection (IQR method)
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
        
        # Generate analysis summary
        summary = generate_descriptive_summary(overall_stats)
        
        # Store analysis results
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
        logger.error(f"Descriptive statistical analysis failed: {e}")
        return {
            "status": "error",
            "error": f"Statistical analysis failed: {str(e)}"
        }

def correlation_analysis(
    data_source: str,
    method: str = "pearson",
    threshold: float = 0.5,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """Correlation analysis tool"""
    
    try:
        data_df = get_dataframe_from_state(data_source, tool_context.state)
        
        # Select numeric columns
        numeric_df = data_df.select_dtypes(include=[np.number])
        
        if numeric_df.shape[1] < 2:
            return {
                "status": "error",
                "error": "At least two numeric columns are required for correlation analysis"
            }
        
        # Calculate correlation matrix
        if method == "pearson":
            corr_matrix = numeric_df.corr(method='pearson')
        elif method == "spearman":
            corr_matrix = numeric_df.corr(method='spearman')
        elif method == "kendall":
            corr_matrix = numeric_df.corr(method='kendall')
        else:
            return {
                "status": "error",
                "error": f"Unsupported correlation method: {method}"
            }
        
        # Find high correlation pairs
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
        
        # Sort high correlation pairs
        high_correlations.sort(key=lambda x: abs(x["correlation"]), reverse=True)
        
        # Generate correlation insights
        insights = generate_correlation_insights(high_correlations, corr_matrix)
        
        analysis_results = {
            "correlation_matrix": corr_matrix.to_dict(),
            "high_correlations": high_correlations,
            "method": method,
            "threshold": threshold,
            "insights": insights
        }
        
        # Store results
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
        logger.error(f"Correlation analysis failed: {e}")
        return {
            "status": "error",
            "error": f"Correlation analysis failed: {str(e)}"
        }

def trend_detection(
    data_source: str,
    time_column: str,
    value_columns: List[str],
    trend_window: int = 30,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """Trend detection tool"""
    
    try:
        data_df = get_dataframe_from_state(data_source, tool_context.state)
        
        # Convert time column
        if time_column not in data_df.columns:
            return {
                "status": "error",
                "error": f"Time column {time_column} does not exist"
            }
        
        data_df[time_column] = pd.to_datetime(data_df[time_column])
        data_df = data_df.sort_values(time_column)
        
        trend_results = {}
        
        for value_col in value_columns:
            if value_col not in data_df.columns:
                continue
            
            if not pd.api.types.is_numeric_dtype(data_df[value_col]):
                continue
            
            # Prepare time series data
            ts_data = data_df[[time_column, value_col]].dropna()
            ts_data.set_index(time_column, inplace=True)
            
            # Calculate moving average
            ts_data[f'{value_col}_ma'] = ts_data[value_col].rolling(
                window=min(trend_window, len(ts_data))
            ).mean()
            
            # Trend detection (linear regression)
            from sklearn.linear_model import LinearRegression
            
            # Prepare regression data
            X = np.arange(len(ts_data)).reshape(-1, 1)
            y = ts_data[value_col].values
            
            # Fit linear model
            model = LinearRegression()
            model.fit(X, y)
            
            # Calculate trend statistics
            slope = model.coef_[0]
            r_squared = model.score(X, y)
            
            # Trend direction and strength
            if abs(slope) < 0.01:
                trend_direction = "stable"
            elif slope > 0:
                trend_direction = "increasing"
            else:
                trend_direction = "decreasing"
            
            trend_strength = categorize_trend_strength(r_squared)
            
            # Seasonality detection (simplified)
            seasonality_score = detect_seasonality(ts_data[value_col])
            
            # Change point detection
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
        
        # Generate trend insights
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
        
        # Store results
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
        logger.error(f"Trend detection failed: {e}")
        return {
            "status": "error",
            "error": f"Trend detection failed: {str(e)}"
        }
```

This Data Science Agent implementation demonstrates complete automation of enterprise-level data science workflows, including all key components from data querying to insight generation. The system showcases sophisticated multi-agent coordination patterns and comprehensive data analysis capabilities.

Would you like me to continue with the remaining complex agent implementations and detailed guides?