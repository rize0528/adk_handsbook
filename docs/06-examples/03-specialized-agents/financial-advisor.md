# Financial Advisor Agent 完整實作指南

> 個人理財規劃與投資組合管理智能顧問系統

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
- **💰 投資組合分析**：自動分析資產配置、風險回報和績效表現
- **📊 風險評估**：個人風險承受能力評估和投資適合性分析
- **🎯 目標規劃**：退休規劃、教育基金、買房等財務目標制定
- **📈 市場洞察**：實時市場分析和投資機會識別
- **🔔 智能提醒**：重要財經事件和投資決策提醒

### 技術棧
- **數據源**：Yahoo Finance、Alpha Vantage、經濟指標 APIs
- **分析引擎**：Modern Portfolio Theory、Monte Carlo 模擬
- **風險模型**：VaR、Sharpe Ratio、最大回撤分析
- **模型**：Gemini Pro for planning, Gemini Flash for market analysis
- **部署**：Vertex AI Agent Engines, Google Cloud Functions

### 複雜度指標
- **開發時間**：4-6 週
- **技能要求**：⭐⭐⭐⭐ (高級)
- **維護難度**：⭐⭐⭐⭐ (高)

---

## 🏗️ 架構設計

### 系統架構圖

```mermaid
graph TB
    subgraph "Financial Advisor System"
        A[Main Advisor Agent] --> B[Portfolio Manager Agent]
        A --> C[Risk Assessment Agent]
        A --> D[Financial Planner Agent]
        A --> E[Market Analysis Agent]
        
        B --> F[Asset Allocation Tool]
        B --> G[Performance Analysis Tool]
        B --> H[Rebalancing Tool]
        
        C --> I[Risk Profiling Tool]
        C --> J[Scenario Analysis Tool]
        C --> K[Compliance Check Tool]
        
        D --> L[Goal Setting Tool]
        D --> M[Cash Flow Projection]
        D --> N[Tax Optimization Tool]
        
        E --> O[Market Data Collector]
        E --> P[Trend Analysis Tool]
        E --> Q[News Sentiment Tool]
    end
    
    subgraph "External Services"
        R[Financial Data APIs]
        S[Economic Indicators]
        T[Market News Sources]
        U[Regulatory Databases]
    end
    
    B -.-> R
    E -.-> S
    E -.-> T
    C -.-> U
```

### 核心架構模式

#### 1. 主顧問 Agent 設計
```python
# financial_advisor/core/main_advisor.py
from google.adk.agents import Agent
from google.adk.tools import ToolContext
from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)

def create_financial_advisor() -> Agent:
    """創建主財務顧問 Agent"""
    
    return Agent(
        name="financial_advisor",
        model="gemini-pro",
        description="個人財務規劃與投資管理顧問",
        instruction="""
        你是專業的財務顧問，負責提供全方位的個人財務服務：
        
        # 核心服務
        1. 投資組合管理與優化
        2. 個人風險評估與管理
        3. 財務目標規劃與追蹤
        4. 市場分析與投資建議
        
        # 服務原則
        - 客戶利益至上，提供客觀建議
        - 基於數據分析，避免情緒決策
        - 遵循監管要求，確保合規性
        - 個人化服務，考慮客戶特殊情況
        
        # 分析流程
        1. 客戶財務狀況評估
        2. 風險承受能力分析
        3. 投資目標制定
        4. 資產配置建議
        5. 持續監控與調整
        
        可用的專業 Agent：
        - portfolio_manager: 投資組合管理
        - risk_assessor: 風險評估分析
        - financial_planner: 財務規劃制定
        - market_analyst: 市場分析研究
        
        始終以客戶的最佳利益為出發點，提供專業可靠的財務建議。
        """,
        sub_agents=[
            create_portfolio_manager(),
            create_risk_assessor(),
            create_financial_planner(),
            create_market_analyst()
        ],
        tools=[
            comprehensive_financial_review,
            generate_investment_recommendations,
            create_financial_plan,
            monitor_portfolio_performance
        ]
    )

def comprehensive_financial_review(
    client_profile: Dict[str, Any],
    financial_data: Dict[str, Any],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """全面財務檢視工具"""
    
    try:
        review_context = {
            "client_id": client_profile.get("client_id"),
            "review_date": datetime.now(),
            "financial_snapshot": {},
            "analysis_results": {},
            "recommendations": []
        }
        
        # 階段 1: 財務狀況分析
        logger.info("開始財務狀況分析")
        financial_analysis = analyze_financial_position(
            client_profile, financial_data, tool_context
        )
        review_context["analysis_results"]["financial_position"] = financial_analysis
        
        # 階段 2: 投資組合評估
        if financial_data.get("portfolio"):
            logger.info("開始投資組合評估")
            portfolio_analysis = delegate_to_portfolio_manager(
                financial_data["portfolio"], review_context, tool_context
            )
            review_context["analysis_results"]["portfolio"] = portfolio_analysis
        
        # 階段 3: 風險評估
        logger.info("開始風險評估")
        risk_analysis = delegate_to_risk_assessor(
            client_profile, financial_data, review_context, tool_context
        )
        review_context["analysis_results"]["risk_assessment"] = risk_analysis
        
        # 階段 4: 財務規劃
        logger.info("開始財務規劃")
        planning_analysis = delegate_to_financial_planner(
            client_profile, review_context, tool_context
        )
        review_context["analysis_results"]["financial_planning"] = planning_analysis
        
        # 階段 5: 市場環境分析
        logger.info("開始市場分析")
        market_analysis = delegate_to_market_analyst(
            client_profile.get("investment_preferences", {}), tool_context
        )
        review_context["analysis_results"]["market_outlook"] = market_analysis
        
        # 生成綜合建議
        comprehensive_recommendations = generate_integrated_recommendations(
            review_context["analysis_results"], client_profile
        )
        review_context["recommendations"] = comprehensive_recommendations
        
        # 儲存檢視結果
        store_financial_review(review_context, tool_context.state)
        
        return {
            "status": "review_completed",
            "client_id": client_profile.get("client_id"),
            "review_summary": {
                "financial_health_score": calculate_financial_health_score(
                    review_context["analysis_results"]
                ),
                "key_recommendations": comprehensive_recommendations[:5],
                "next_review_date": calculate_next_review_date(client_profile)
            },
            "detailed_analysis": review_context["analysis_results"]
        }
        
    except Exception as e:
        logger.error(f"財務檢視失敗: {e}")
        return {
            "status": "review_error",
            "error": str(e),
            "client_id": client_profile.get("client_id")
        }
```

#### 2. 客戶資料管理
```python
# financial_advisor/core/client_management.py
from dataclasses import dataclass
from typing import Dict, List, Any, Optional
from datetime import datetime, date
import json

@dataclass
class ClientProfile:
    """客戶資料模型"""
    client_id: str
    personal_info: Dict[str, Any]
    financial_info: Dict[str, Any]
    investment_preferences: Dict[str, Any]
    risk_tolerance: Dict[str, Any]
    financial_goals: List[Dict[str, Any]]
    created_at: datetime
    last_updated: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "client_id": self.client_id,
            "personal_info": self.personal_info,
            "financial_info": self.financial_info,
            "investment_preferences": self.investment_preferences,
            "risk_tolerance": self.risk_tolerance,
            "financial_goals": self.financial_goals,
            "created_at": self.created_at.isoformat(),
            "last_updated": self.last_updated.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ClientProfile':
        return cls(
            client_id=data["client_id"],
            personal_info=data["personal_info"],
            financial_info=data["financial_info"],
            investment_preferences=data["investment_preferences"],
            risk_tolerance=data["risk_tolerance"],
            financial_goals=data["financial_goals"],
            created_at=datetime.fromisoformat(data["created_at"]),
            last_updated=datetime.fromisoformat(data["last_updated"])
        )

class ClientProfileManager:
    """客戶資料管理器"""
    
    def __init__(self, tool_context: ToolContext):
        self.context = tool_context
        self.profiles_key = "client_profiles"
    
    def create_client_profile(
        self,
        personal_info: Dict[str, Any],
        initial_assessment: Dict[str, Any]
    ) -> ClientProfile:
        """創建新客戶資料"""
        
        client_id = f"client_{int(datetime.now().timestamp())}"
        
        profile = ClientProfile(
            client_id=client_id,
            personal_info=personal_info,
            financial_info=initial_assessment.get("financial_info", {}),
            investment_preferences=initial_assessment.get("investment_preferences", {}),
            risk_tolerance=initial_assessment.get("risk_tolerance", {}),
            financial_goals=initial_assessment.get("financial_goals", []),
            created_at=datetime.now(),
            last_updated=datetime.now()
        )
        
        self.save_profile(profile)
        return profile
    
    def get_profile(self, client_id: str) -> Optional[ClientProfile]:
        """獲取客戶資料"""
        profiles = self.context.state.get(self.profiles_key, {})
        profile_data = profiles.get(client_id)
        if profile_data:
            return ClientProfile.from_dict(profile_data)
        return None
    
    def save_profile(self, profile: ClientProfile):
        """儲存客戶資料"""
        if self.profiles_key not in self.context.state:
            self.context.state[self.profiles_key] = {}
        
        profile.last_updated = datetime.now()
        self.context.state[self.profiles_key][profile.client_id] = profile.to_dict()
    
    def update_financial_info(
        self, 
        client_id: str, 
        financial_update: Dict[str, Any]
    ) -> bool:
        """更新財務資訊"""
        profile = self.get_profile(client_id)
        if profile:
            profile.financial_info.update(financial_update)
            self.save_profile(profile)
            return True
        return False
```

---

## 🧩 核心組件實作

### 1. 投資組合管理 Agent

```python
# financial_advisor/agents/portfolio_manager.py
from google.adk.agents import Agent
from google.adk.tools import ToolContext
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

def create_portfolio_manager() -> Agent:
    """創建投資組合管理 Agent"""
    
    return Agent(
        name="portfolio_manager",
        model="gemini-pro",
        description="專業投資組合管理與優化",
        instruction="""
        你是投資組合管理專家，負責：
        
        # 核心職責
        1. 投資組合構建與優化
        2. 資產配置策略制定
        3. 風險調整後收益最大化
        4. 定期再平衡建議
        
        # 管理原則
        - 現代投資組合理論 (MPT) 應用
        - 風險分散化策略
        - 成本效益考量
        - 流動性管理
        
        # 分析工具
        - 夏普比率優化
        - VaR 風險控制
        - 相關性分析
        - 績效歸因分析
        
        # 輸出標準
        - 量化的配置建議
        - 風險收益分析
        - 實施時程規劃
        - 監控指標設定
        """,
        tools=[
            optimize_portfolio_allocation,
            analyze_portfolio_performance,
            generate_rebalancing_plan,
            calculate_risk_metrics,
            backtest_strategy
        ]
    )

def optimize_portfolio_allocation(
    investment_universe: List[str],
    client_constraints: Dict[str, Any],
    market_data: Dict[str, Any],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """投資組合配置優化工具"""
    
    try:
        # 準備歷史數據
        price_data = prepare_price_data(investment_universe, market_data)
        returns_data = calculate_returns(price_data)
        
        # 計算預期收益和協方差矩陣
        expected_returns = calculate_expected_returns(returns_data)
        cov_matrix = calculate_covariance_matrix(returns_data)
        
        # 設定優化約束
        constraints = build_optimization_constraints(client_constraints)
        
        # 執行投資組合優化
        optimization_result = perform_portfolio_optimization(
            expected_returns, cov_matrix, constraints
        )
        
        # 計算風險收益指標
        portfolio_metrics = calculate_portfolio_metrics(
            optimization_result["weights"],
            expected_returns,
            cov_matrix
        )
        
        # 生成配置建議
        allocation_recommendation = {
            "optimal_weights": optimization_result["weights"],
            "expected_return": portfolio_metrics["expected_return"],
            "expected_volatility": portfolio_metrics["volatility"],
            "sharpe_ratio": portfolio_metrics["sharpe_ratio"],
            "asset_breakdown": create_asset_breakdown(
                investment_universe, optimization_result["weights"]
            ),
            "implementation_plan": generate_implementation_plan(
                optimization_result, client_constraints
            )
        }
        
        # 儲存優化結果
        store_portfolio_optimization(allocation_recommendation, tool_context.state)
        
        return {
            "status": "optimization_completed",
            "recommendation": allocation_recommendation,
            "optimization_details": optimization_result
        }
        
    except Exception as e:
        logger.error(f"投資組合優化失敗: {e}")
        return {
            "status": "optimization_error",
            "error": str(e)
        }

def perform_portfolio_optimization(
    expected_returns: np.ndarray,
    cov_matrix: np.ndarray,
    constraints: Dict[str, Any]
) -> Dict[str, Any]:
    """執行投資組合優化"""
    
    num_assets = len(expected_returns)
    
    # 目標函數：最大化夏普比率
    def objective(weights):
        portfolio_return = np.sum(weights * expected_returns)
        portfolio_vol = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))
        
        # 無風險利率（假設為2%）
        risk_free_rate = 0.02
        sharpe_ratio = (portfolio_return - risk_free_rate) / portfolio_vol
        
        return -sharpe_ratio  # 最大化 = 最小化負值
    
    # 約束條件
    constraint_list = []
    
    # 權重總和為1
    constraint_list.append({
        'type': 'eq',
        'fun': lambda x: np.sum(x) - 1
    })
    
    # 個別資產權重限制
    if constraints.get("max_individual_weight"):
        max_weight = constraints["max_individual_weight"]
        for i in range(num_assets):
            constraint_list.append({
                'type': 'ineq',
                'fun': lambda x, i=i: max_weight - x[i]
            })
    
    # 最小權重限制
    if constraints.get("min_individual_weight"):
        min_weight = constraints["min_individual_weight"]
        for i in range(num_assets):
            constraint_list.append({
                'type': 'ineq', 
                'fun': lambda x, i=i: x[i] - min_weight
            })
    
    # 資產類別限制
    if constraints.get("asset_class_limits"):
        for asset_class, limits in constraints["asset_class_limits"].items():
            class_indices = get_asset_class_indices(asset_class, num_assets)
            if limits.get("min"):
                constraint_list.append({
                    'type': 'ineq',
                    'fun': lambda x: np.sum(x[class_indices]) - limits["min"]
                })
            if limits.get("max"):
                constraint_list.append({
                    'type': 'ineq',
                    'fun': lambda x: limits["max"] - np.sum(x[class_indices])
                })
    
    # 權重邊界
    bounds = tuple(
        (constraints.get("min_weight", 0), constraints.get("max_weight", 1))
        for _ in range(num_assets)
    )
    
    # 初始猜測（等權重）
    initial_guess = np.array([1.0 / num_assets] * num_assets)
    
    # 執行優化
    result = minimize(
        objective,
        initial_guess,
        method='SLSQP',
        bounds=bounds,
        constraints=constraint_list,
        options={'ftol': 1e-9, 'disp': True}
    )
    
    if result.success:
        optimal_weights = result.x
        final_sharpe = -result.fun
        
        return {
            "success": True,
            "weights": optimal_weights,
            "sharpe_ratio": final_sharpe,
            "optimization_details": {
                "iterations": result.nit,
                "function_evaluations": result.nfev,
                "status": result.message
            }
        }
    else:
        return {
            "success": False,
            "error": result.message,
            "fallback_weights": initial_guess
        }

def analyze_portfolio_performance(
    portfolio_data: Dict[str, Any],
    benchmark_data: Dict[str, Any],
    analysis_period: str,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """投資組合績效分析工具"""
    
    try:
        # 準備績效數據
        portfolio_returns = prepare_portfolio_returns(portfolio_data, analysis_period)
        benchmark_returns = prepare_benchmark_returns(benchmark_data, analysis_period)
        
        # 計算績效指標
        performance_metrics = calculate_comprehensive_metrics(
            portfolio_returns, benchmark_returns
        )
        
        # 風險分析
        risk_analysis = perform_risk_analysis(portfolio_returns)
        
        # 歸因分析
        attribution_analysis = perform_attribution_analysis(
            portfolio_data, benchmark_data, analysis_period
        )
        
        # 時間序列分析
        time_series_analysis = analyze_performance_over_time(
            portfolio_returns, benchmark_returns
        )
        
        performance_report = {
            "analysis_period": analysis_period,
            "performance_metrics": performance_metrics,
            "risk_analysis": risk_analysis,
            "attribution_analysis": attribution_analysis,
            "time_series_analysis": time_series_analysis,
            "summary_insights": generate_performance_insights(
                performance_metrics, risk_analysis
            )
        }
        
        # 儲存分析結果
        store_performance_analysis(performance_report, tool_context.state)
        
        return {
            "status": "analysis_completed",
            "performance_report": performance_report
        }
        
    except Exception as e:
        logger.error(f"績效分析失敗: {e}")
        return {
            "status": "analysis_error",
            "error": str(e)
        }

def calculate_comprehensive_metrics(
    portfolio_returns: pd.Series,
    benchmark_returns: pd.Series
) -> Dict[str, float]:
    """計算全面績效指標"""
    
    # 基本收益指標
    total_return = (1 + portfolio_returns).prod() - 1
    annualized_return = (1 + portfolio_returns).prod() ** (252 / len(portfolio_returns)) - 1
    
    benchmark_total_return = (1 + benchmark_returns).prod() - 1
    benchmark_annualized_return = (1 + benchmark_returns).prod() ** (252 / len(benchmark_returns)) - 1
    
    # 風險指標
    volatility = portfolio_returns.std() * np.sqrt(252)
    benchmark_volatility = benchmark_returns.std() * np.sqrt(252)
    
    # 風險調整後收益指標
    risk_free_rate = 0.02  # 假設無風險利率2%
    sharpe_ratio = (annualized_return - risk_free_rate) / volatility
    
    # 相對績效指標
    excess_returns = portfolio_returns - benchmark_returns
    tracking_error = excess_returns.std() * np.sqrt(252)
    information_ratio = excess_returns.mean() * 252 / tracking_error if tracking_error > 0 else 0
    
    # Beta 和 Alpha
    beta = np.cov(portfolio_returns, benchmark_returns)[0, 1] / np.var(benchmark_returns)
    alpha = annualized_return - (risk_free_rate + beta * (benchmark_annualized_return - risk_free_rate))
    
    # 最大回撤
    cumulative_returns = (1 + portfolio_returns).cumprod()
    rolling_max = cumulative_returns.expanding().max()
    drawdown = (cumulative_returns - rolling_max) / rolling_max
    max_drawdown = drawdown.min()
    
    # Calmar 比率
    calmar_ratio = annualized_return / abs(max_drawdown) if max_drawdown != 0 else 0
    
    return {
        "total_return": float(total_return),
        "annualized_return": float(annualized_return),
        "volatility": float(volatility),
        "sharpe_ratio": float(sharpe_ratio),
        "max_drawdown": float(max_drawdown),
        "calmar_ratio": float(calmar_ratio),
        "beta": float(beta),
        "alpha": float(alpha),
        "information_ratio": float(information_ratio),
        "tracking_error": float(tracking_error),
        "benchmark_return": float(benchmark_annualized_return),
        "benchmark_volatility": float(benchmark_volatility),
        "excess_return": float(annualized_return - benchmark_annualized_return)
    }
```

### 2. 風險評估 Agent

```python
# financial_advisor/agents/risk_assessor.py
from google.adk.agents import Agent
from google.adk.tools import ToolContext
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.ensemble import RandomForestRegressor
import logging

logger = logging.getLogger(__name__)

def create_risk_assessor() -> Agent:
    """創建風險評估 Agent"""
    
    return Agent(
        name="risk_assessor",
        model="gemini-pro", 
        description="個人和投資組合風險評估專家",
        instruction="""
        你是風險評估專家，負責：
        
        # 風險評估維度
        1. 個人風險承受能力評估
        2. 投資組合風險量化分析
        3. 市場風險情境分析
        4. 流動性風險評估
        
        # 評估方法
        - 問卷調查與行為分析
        - VaR 和 CVaR 計算
        - 蒙地卡羅模擬
        - 壓力測試
        
        # 合規要求
        - 適合性評估
        - 風險披露
        - 投資者保護
        - 監管合規
        
        # 輸出標準
        - 客觀的風險評級
        - 量化的風險指標
        - 情境分析結果
        - 風險管理建議
        """,
        tools=[
            assess_risk_tolerance,
            calculate_portfolio_var,
            perform_stress_testing,
            analyze_correlation_risk,
            generate_risk_report
        ]
    )

def assess_risk_tolerance(
    client_profile: Dict[str, Any],
    questionnaire_responses: Dict[str, Any],
    behavioral_data: Dict[str, Any],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """風險承受能力評估工具"""
    
    try:
        # 基本資料評分
        demographic_score = calculate_demographic_risk_score(client_profile)
        
        # 問卷回答評分
        questionnaire_score = evaluate_risk_questionnaire(questionnaire_responses)
        
        # 行為分析評分
        behavioral_score = analyze_risk_behavior(behavioral_data)
        
        # 財務狀況評分
        financial_score = assess_financial_capacity(client_profile.get("financial_info", {}))
        
        # 綜合風險承受能力計算
        risk_tolerance = calculate_composite_risk_tolerance(
            demographic_score,
            questionnaire_score,
            behavioral_score,
            financial_score
        )
        
        # 風險等級分類
        risk_category = categorize_risk_tolerance(risk_tolerance["composite_score"])
        
        # 適合性分析
        suitability_analysis = perform_suitability_assessment(
            risk_category, client_profile
        )
        
        assessment_result = {
            "risk_tolerance_score": risk_tolerance["composite_score"],
            "risk_category": risk_category,
            "component_scores": {
                "demographic": demographic_score,
                "questionnaire": questionnaire_score,
                "behavioral": behavioral_score,
                "financial": financial_score
            },
            "suitability_analysis": suitability_analysis,
            "recommended_allocation_ranges": get_allocation_ranges(risk_category),
            "risk_factors": identify_key_risk_factors(
                questionnaire_responses, behavioral_data
            )
        }
        
        # 儲存評估結果
        store_risk_assessment(assessment_result, tool_context.state)
        
        return {
            "status": "assessment_completed",
            "risk_assessment": assessment_result
        }
        
    except Exception as e:
        logger.error(f"風險評估失敗: {e}")
        return {
            "status": "assessment_error",
            "error": str(e)
        }

def calculate_demographic_risk_score(client_profile: Dict[str, Any]) -> Dict[str, Any]:
    """計算人口統計風險評分"""
    
    personal_info = client_profile.get("personal_info", {})
    
    # 年齡評分 (年輕人風險承受能力較高)
    age = personal_info.get("age", 35)
    age_score = max(0, min(100, 100 - (age - 25) * 1.5))
    
    # 收入評分 (收入越高風險承受能力越高)
    annual_income = personal_info.get("annual_income", 50000)
    income_score = min(100, (annual_income / 100000) * 50 + 25)
    
    # 職業評分 (穩定職業風險承受能力較高)
    occupation = personal_info.get("occupation", "employee")
    occupation_scores = {
        "government": 70,
        "professional": 75,
        "employee": 60,
        "entrepreneur": 85,
        "retired": 40,
        "student": 30
    }
    occupation_score = occupation_scores.get(occupation, 50)
    
    # 教育水平評分
    education = personal_info.get("education", "bachelor")
    education_scores = {
        "high_school": 40,
        "bachelor": 60,
        "master": 75,
        "phd": 85
    }
    education_score = education_scores.get(education, 50)
    
    # 家庭狀況評分 (家庭負擔影響風險承受能力)
    dependents = personal_info.get("dependents", 0)
    family_score = max(20, 80 - dependents * 15)
    
    # 加權平均
    weights = {
        "age": 0.3,
        "income": 0.25,
        "occupation": 0.2,
        "education": 0.15,
        "family": 0.1
    }
    
    composite_score = (
        age_score * weights["age"] +
        income_score * weights["income"] +
        occupation_score * weights["occupation"] +
        education_score * weights["education"] +
        family_score * weights["family"]
    )
    
    return {
        "composite_score": composite_score,
        "component_scores": {
            "age_score": age_score,
            "income_score": income_score,
            "occupation_score": occupation_score,
            "education_score": education_score,
            "family_score": family_score
        },
        "weights": weights
    }

def calculate_portfolio_var(
    portfolio_positions: Dict[str, float],
    historical_data: Dict[str, pd.DataFrame],
    confidence_levels: List[float],
    time_horizons: List[int],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """計算投資組合風險值 (VaR)"""
    
    try:
        # 準備收益率數據
        returns_data = prepare_returns_matrix(portfolio_positions, historical_data)
        
        # 計算投資組合收益率
        portfolio_weights = np.array(list(portfolio_positions.values()))
        portfolio_returns = returns_data.dot(portfolio_weights)
        
        var_results = {}
        
        for confidence_level in confidence_levels:
            for time_horizon in time_horizons:
                # 歷史模擬法 VaR
                historical_var = calculate_historical_var(
                    portfolio_returns, confidence_level, time_horizon
                )
                
                # 參數法 VaR (假設正態分佈)
                parametric_var = calculate_parametric_var(
                    portfolio_returns, confidence_level, time_horizon
                )
                
                # 蒙地卡羅模擬 VaR
                monte_carlo_var = calculate_monte_carlo_var(
                    portfolio_returns, confidence_level, time_horizon
                )
                
                # 條件風險值 (CVaR/Expected Shortfall)
                cvar = calculate_conditional_var(
                    portfolio_returns, confidence_level, time_horizon
                )
                
                key = f"{confidence_level}_{time_horizon}d"
                var_results[key] = {
                    "confidence_level": confidence_level,
                    "time_horizon": time_horizon,
                    "historical_var": historical_var,
                    "parametric_var": parametric_var,
                    "monte_carlo_var": monte_carlo_var,
                    "conditional_var": cvar,
                    "recommended_var": historical_var  # 使用歷史模擬作為主要估計
                }
        
        # 風險分解分析
        component_var = calculate_component_var(
            portfolio_positions, returns_data, 0.95, 1
        )
        
        # 邊際風險貢獻
        marginal_var = calculate_marginal_var(
            portfolio_positions, returns_data, 0.95, 1
        )
        
        var_analysis = {
            "var_estimates": var_results,
            "component_analysis": component_var,
            "marginal_contributions": marginal_var,
            "risk_attribution": calculate_risk_attribution(component_var),
            "risk_concentration": analyze_risk_concentration(component_var)
        }
        
        # 儲存 VaR 分析結果
        store_var_analysis(var_analysis, tool_context.state)
        
        return {
            "status": "var_calculated",
            "var_analysis": var_analysis
        }
        
    except Exception as e:
        logger.error(f"VaR 計算失敗: {e}")
        return {
            "status": "var_error",
            "error": str(e)
        }

def calculate_historical_var(
    returns: pd.Series, 
    confidence_level: float, 
    time_horizon: int
) -> float:
    """歷史模擬法計算 VaR"""
    
    # 調整時間範圍
    scaled_returns = returns * np.sqrt(time_horizon)
    
    # 計算分位數
    alpha = 1 - confidence_level
    var = -np.percentile(scaled_returns, alpha * 100)
    
    return float(var)

def perform_stress_testing(
    portfolio_data: Dict[str, Any],
    stress_scenarios: List[Dict[str, Any]],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """壓力測試工具"""
    
    try:
        stress_results = {}
        
        for scenario in stress_scenarios:
            scenario_name = scenario["name"]
            scenario_shocks = scenario["shocks"]
            
            # 應用壓力情境
            stressed_portfolio = apply_stress_scenario(
                portfolio_data, scenario_shocks
            )
            
            # 計算壓力測試結果
            scenario_result = {
                "scenario_name": scenario_name,
                "portfolio_loss": calculate_portfolio_loss(
                    portfolio_data, stressed_portfolio
                ),
                "asset_level_impact": calculate_asset_impacts(
                    portfolio_data, stressed_portfolio
                ),
                "risk_metrics": calculate_stressed_risk_metrics(stressed_portfolio),
                "recovery_analysis": analyze_recovery_potential(
                    stressed_portfolio, scenario_shocks
                )
            }
            
            stress_results[scenario_name] = scenario_result
        
        # 綜合壓力測試分析
        comprehensive_analysis = {
            "worst_case_scenario": identify_worst_case(stress_results),
            "risk_concentration": analyze_stress_concentration(stress_results),
            "resilience_score": calculate_portfolio_resilience(stress_results),
            "mitigation_strategies": suggest_risk_mitigation(stress_results)
        }
        
        stress_test_report = {
            "scenario_results": stress_results,
            "comprehensive_analysis": comprehensive_analysis,
            "recommendations": generate_stress_test_recommendations(
                comprehensive_analysis
            )
        }
        
        # 儲存壓力測試結果
        store_stress_test(stress_test_report, tool_context.state)
        
        return {
            "status": "stress_test_completed",
            "stress_test_report": stress_test_report
        }
        
    except Exception as e:
        logger.error(f"壓力測試失敗: {e}")
        return {
            "status": "stress_test_error",
            "error": str(e)
        }
```

這個 Financial Advisor Agent 實作展示了個人理財規劃的完整自動化系統，包含了投資組合管理、風險評估、財務規劃等關鍵功能。接下來我將繼續創建更多專業 Agent 的實作指南。