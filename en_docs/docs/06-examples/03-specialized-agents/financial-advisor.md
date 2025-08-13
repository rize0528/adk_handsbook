# Financial Advisor Agent Complete Implementation Guide

> Intelligent Personal Financial Planning and Portfolio Management Advisory System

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

### Feature Highlights
- **💰 Portfolio Analysis**: Automated analysis of asset allocation, risk-return profiles, and performance evaluation
- **📊 Risk Assessment**: Personal risk tolerance evaluation and investment suitability analysis
- **🎯 Goal Planning**: Financial goal setting for retirement planning, education funds, home buying, etc.
- **📈 Market Insights**: Real-time market analysis and investment opportunity identification
- **🔔 Smart Alerts**: Important financial event notifications and investment decision reminders

### Technology Stack
- **Data Sources**: Yahoo Finance, Alpha Vantage, Economic Indicators APIs
- **Analysis Engine**: Modern Portfolio Theory, Monte Carlo Simulation
- **Risk Models**: VaR, Sharpe Ratio, Maximum Drawdown Analysis
- **Models**: Gemini Pro for planning, Gemini Flash for market analysis
- **Deployment**: Vertex AI Agent Engines, Google Cloud Functions

### Complexity Metrics
- **Development Time**: 4-6 weeks
- **Skill Requirements**: ⭐⭐⭐⭐ (Advanced)
- **Maintenance Difficulty**: ⭐⭐⭐⭐ (High)

---

## 🏗️ Architecture Design

### System Architecture Diagram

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

### Core Architecture Patterns

#### 1. Main Advisor Agent Design
```python
# financial_advisor/core/main_advisor.py
from google.adk.agents import Agent
from google.adk.tools import ToolContext
from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)

def create_financial_advisor() -> Agent:
    """Create main financial advisor Agent"""
    
    return Agent(
        name="financial_advisor",
        model="gemini-pro",
        description="Personal financial planning and investment management advisor",
        instruction="""
        You are a professional financial advisor responsible for providing comprehensive personal financial services:
        
        # Core Services
        1. Investment portfolio management and optimization
        2. Personal risk assessment and management
        3. Financial goal planning and tracking
        4. Market analysis and investment recommendations
        
        # Service Principles
        - Client interests first, provide objective advice
        - Data-driven analysis, avoid emotional decisions
        - Comply with regulatory requirements, ensure compliance
        - Personalized service, consider client-specific situations
        
        # Analysis Process
        1. Client financial situation assessment
        2. Risk tolerance analysis
        3. Investment objective setting
        4. Asset allocation recommendations
        5. Continuous monitoring and adjustment
        
        Available specialized Agents:
        - portfolio_manager: Investment portfolio management
        - risk_assessor: Risk assessment analysis
        - financial_planner: Financial planning development
        - market_analyst: Market analysis research
        
        Always prioritize client's best interests and provide professional, reliable financial advice.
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
    """Comprehensive financial review tool"""
    
    try:
        review_context = {
            "client_id": client_profile.get("client_id"),
            "review_date": datetime.now(),
            "financial_snapshot": {},
            "analysis_results": {},
            "recommendations": []
        }
        
        # Phase 1: Financial position analysis
        logger.info("Starting financial position analysis")
        financial_analysis = analyze_financial_position(
            client_profile, financial_data, tool_context
        )
        review_context["analysis_results"]["financial_position"] = financial_analysis
        
        # Phase 2: Portfolio evaluation
        if financial_data.get("portfolio"):
            logger.info("Starting portfolio evaluation")
            portfolio_analysis = delegate_to_portfolio_manager(
                financial_data["portfolio"], review_context, tool_context
            )
            review_context["analysis_results"]["portfolio"] = portfolio_analysis
        
        # Phase 3: Risk assessment
        logger.info("Starting risk assessment")
        risk_analysis = delegate_to_risk_assessor(
            client_profile, financial_data, review_context, tool_context
        )
        review_context["analysis_results"]["risk_assessment"] = risk_analysis
        
        # Phase 4: Financial planning
        logger.info("Starting financial planning")
        planning_analysis = delegate_to_financial_planner(
            client_profile, review_context, tool_context
        )
        review_context["analysis_results"]["financial_planning"] = planning_analysis
        
        # Phase 5: Market environment analysis
        logger.info("Starting market analysis")
        market_analysis = delegate_to_market_analyst(
            client_profile.get("investment_preferences", {}), tool_context
        )
        review_context["analysis_results"]["market_outlook"] = market_analysis
        
        # Generate comprehensive recommendations
        comprehensive_recommendations = generate_integrated_recommendations(
            review_context["analysis_results"], client_profile
        )
        review_context["recommendations"] = comprehensive_recommendations
        
        # Store review results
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
        logger.error(f"Financial review failed: {e}")
        return {
            "status": "review_error",
            "error": str(e),
            "client_id": client_profile.get("client_id")
        }
```

#### 2. Client Data Management
```python
# financial_advisor/core/client_management.py
from dataclasses import dataclass
from typing import Dict, List, Any, Optional
from datetime import datetime, date
import json

@dataclass
class ClientProfile:
    """Client profile data model"""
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
    """Client profile manager"""
    
    def __init__(self, tool_context: ToolContext):
        self.context = tool_context
        self.profiles_key = "client_profiles"
    
    def create_client_profile(
        self,
        personal_info: Dict[str, Any],
        initial_assessment: Dict[str, Any]
    ) -> ClientProfile:
        """Create new client profile"""
        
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
        """Get client profile"""
        profiles = self.context.state.get(self.profiles_key, {})
        profile_data = profiles.get(client_id)
        if profile_data:
            return ClientProfile.from_dict(profile_data)
        return None
    
    def save_profile(self, profile: ClientProfile):
        """Save client profile"""
        if self.profiles_key not in self.context.state:
            self.context.state[self.profiles_key] = {}
        
        profile.last_updated = datetime.now()
        self.context.state[self.profiles_key][profile.client_id] = profile.to_dict()
    
    def update_financial_info(
        self, 
        client_id: str, 
        financial_update: Dict[str, Any]
    ) -> bool:
        """Update financial information"""
        profile = self.get_profile(client_id)
        if profile:
            profile.financial_info.update(financial_update)
            self.save_profile(profile)
            return True
        return False
```

---

## 🧩 Core Component Implementation

### 1. Portfolio Management Agent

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
    """Create portfolio management Agent"""
    
    return Agent(
        name="portfolio_manager",
        model="gemini-pro",
        description="Professional portfolio management and optimization",
        instruction="""
        You are a portfolio management expert responsible for:
        
        # Core Responsibilities
        1. Investment portfolio construction and optimization
        2. Asset allocation strategy development
        3. Risk-adjusted return maximization
        4. Regular rebalancing recommendations
        
        # Management Principles
        - Modern Portfolio Theory (MPT) application
        - Risk diversification strategies
        - Cost-effectiveness considerations
        - Liquidity management
        
        # Analysis Tools
        - Sharpe ratio optimization
        - VaR risk control
        - Correlation analysis
        - Performance attribution analysis
        
        # Output Standards
        - Quantified allocation recommendations
        - Risk-return analysis
        - Implementation timeline planning
        - Monitoring metric setup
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
    """Portfolio allocation optimization tool"""
    
    try:
        # Prepare historical data
        price_data = prepare_price_data(investment_universe, market_data)
        returns_data = calculate_returns(price_data)
        
        # Calculate expected returns and covariance matrix
        expected_returns = calculate_expected_returns(returns_data)
        cov_matrix = calculate_covariance_matrix(returns_data)
        
        # Set optimization constraints
        constraints = build_optimization_constraints(client_constraints)
        
        # Execute portfolio optimization
        optimization_result = perform_portfolio_optimization(
            expected_returns, cov_matrix, constraints
        )
        
        # Calculate risk-return metrics
        portfolio_metrics = calculate_portfolio_metrics(
            optimization_result["weights"],
            expected_returns,
            cov_matrix
        )
        
        # Generate allocation recommendations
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
        
        # Store optimization results
        store_portfolio_optimization(allocation_recommendation, tool_context.state)
        
        return {
            "status": "optimization_completed",
            "recommendation": allocation_recommendation,
            "optimization_details": optimization_result
        }
        
    except Exception as e:
        logger.error(f"Portfolio optimization failed: {e}")
        return {
            "status": "optimization_error",
            "error": str(e)
        }

def perform_portfolio_optimization(
    expected_returns: np.ndarray,
    cov_matrix: np.ndarray,
    constraints: Dict[str, Any]
) -> Dict[str, Any]:
    """Execute portfolio optimization"""
    
    num_assets = len(expected_returns)
    
    # Objective function: maximize Sharpe ratio
    def objective(weights):
        portfolio_return = np.sum(weights * expected_returns)
        portfolio_vol = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))
        
        # Risk-free rate (assumed 2%)
        risk_free_rate = 0.02
        sharpe_ratio = (portfolio_return - risk_free_rate) / portfolio_vol
        
        return -sharpe_ratio  # Maximize = minimize negative value
    
    # Constraints
    constraint_list = []
    
    # Weights sum to 1
    constraint_list.append({
        'type': 'eq',
        'fun': lambda x: np.sum(x) - 1
    })
    
    # Individual asset weight limits
    if constraints.get("max_individual_weight"):
        max_weight = constraints["max_individual_weight"]
        for i in range(num_assets):
            constraint_list.append({
                'type': 'ineq',
                'fun': lambda x, i=i: max_weight - x[i]
            })
    
    # Minimum weight limits
    if constraints.get("min_individual_weight"):
        min_weight = constraints["min_individual_weight"]
        for i in range(num_assets):
            constraint_list.append({
                'type': 'ineq', 
                'fun': lambda x, i=i: x[i] - min_weight
            })
    
    # Asset class limits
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
    
    # Weight boundaries
    bounds = tuple(
        (constraints.get("min_weight", 0), constraints.get("max_weight", 1))
        for _ in range(num_assets)
    )
    
    # Initial guess (equal weights)
    initial_guess = np.array([1.0 / num_assets] * num_assets)
    
    # Execute optimization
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
    """Portfolio performance analysis tool"""
    
    try:
        # Prepare performance data
        portfolio_returns = prepare_portfolio_returns(portfolio_data, analysis_period)
        benchmark_returns = prepare_benchmark_returns(benchmark_data, analysis_period)
        
        # Calculate performance metrics
        performance_metrics = calculate_comprehensive_metrics(
            portfolio_returns, benchmark_returns
        )
        
        # Risk analysis
        risk_analysis = perform_risk_analysis(portfolio_returns)
        
        # Attribution analysis
        attribution_analysis = perform_attribution_analysis(
            portfolio_data, benchmark_data, analysis_period
        )
        
        # Time series analysis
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
        
        # Store analysis results
        store_performance_analysis(performance_report, tool_context.state)
        
        return {
            "status": "analysis_completed",
            "performance_report": performance_report
        }
        
    except Exception as e:
        logger.error(f"Performance analysis failed: {e}")
        return {
            "status": "analysis_error",
            "error": str(e)
        }

def calculate_comprehensive_metrics(
    portfolio_returns: pd.Series,
    benchmark_returns: pd.Series
) -> Dict[str, float]:
    """Calculate comprehensive performance metrics"""
    
    # Basic return metrics
    total_return = (1 + portfolio_returns).prod() - 1
    annualized_return = (1 + portfolio_returns).prod() ** (252 / len(portfolio_returns)) - 1
    
    benchmark_total_return = (1 + benchmark_returns).prod() - 1
    benchmark_annualized_return = (1 + benchmark_returns).prod() ** (252 / len(benchmark_returns)) - 1
    
    # Risk metrics
    volatility = portfolio_returns.std() * np.sqrt(252)
    benchmark_volatility = benchmark_returns.std() * np.sqrt(252)
    
    # Risk-adjusted return metrics
    risk_free_rate = 0.02  # Assumed risk-free rate 2%
    sharpe_ratio = (annualized_return - risk_free_rate) / volatility
    
    # Relative performance metrics
    excess_returns = portfolio_returns - benchmark_returns
    tracking_error = excess_returns.std() * np.sqrt(252)
    information_ratio = excess_returns.mean() * 252 / tracking_error if tracking_error > 0 else 0
    
    # Beta and Alpha
    beta = np.cov(portfolio_returns, benchmark_returns)[0, 1] / np.var(benchmark_returns)
    alpha = annualized_return - (risk_free_rate + beta * (benchmark_annualized_return - risk_free_rate))
    
    # Maximum drawdown
    cumulative_returns = (1 + portfolio_returns).cumprod()
    rolling_max = cumulative_returns.expanding().max()
    drawdown = (cumulative_returns - rolling_max) / rolling_max
    max_drawdown = drawdown.min()
    
    # Calmar ratio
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

### 2. Risk Assessment Agent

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
    """Create risk assessment Agent"""
    
    return Agent(
        name="risk_assessor",
        model="gemini-pro", 
        description="Personal and portfolio risk assessment expert",
        instruction="""
        You are a risk assessment expert responsible for:
        
        # Risk Assessment Dimensions
        1. Personal risk tolerance evaluation
        2. Portfolio risk quantitative analysis
        3. Market risk scenario analysis
        4. Liquidity risk assessment
        
        # Assessment Methods
        - Questionnaire surveys and behavioral analysis
        - VaR and CVaR calculations
        - Monte Carlo simulation
        - Stress testing
        
        # Compliance Requirements
        - Suitability assessment
        - Risk disclosure
        - Investor protection
        - Regulatory compliance
        
        # Output Standards
        - Objective risk ratings
        - Quantified risk metrics
        - Scenario analysis results
        - Risk management recommendations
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
    """Risk tolerance assessment tool"""
    
    try:
        # Basic demographic scoring
        demographic_score = calculate_demographic_risk_score(client_profile)
        
        # Questionnaire response scoring
        questionnaire_score = evaluate_risk_questionnaire(questionnaire_responses)
        
        # Behavioral analysis scoring
        behavioral_score = analyze_risk_behavior(behavioral_data)
        
        # Financial capacity scoring
        financial_score = assess_financial_capacity(client_profile.get("financial_info", {}))
        
        # Composite risk tolerance calculation
        risk_tolerance = calculate_composite_risk_tolerance(
            demographic_score,
            questionnaire_score,
            behavioral_score,
            financial_score
        )
        
        # Risk category classification
        risk_category = categorize_risk_tolerance(risk_tolerance["composite_score"])
        
        # Suitability analysis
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
        
        # Store assessment results
        store_risk_assessment(assessment_result, tool_context.state)
        
        return {
            "status": "assessment_completed",
            "risk_assessment": assessment_result
        }
        
    except Exception as e:
        logger.error(f"Risk assessment failed: {e}")
        return {
            "status": "assessment_error",
            "error": str(e)
        }

def calculate_demographic_risk_score(client_profile: Dict[str, Any]) -> Dict[str, Any]:
    """Calculate demographic risk score"""
    
    personal_info = client_profile.get("personal_info", {})
    
    # Age scoring (younger people have higher risk tolerance)
    age = personal_info.get("age", 35)
    age_score = max(0, min(100, 100 - (age - 25) * 1.5))
    
    # Income scoring (higher income leads to higher risk tolerance)
    annual_income = personal_info.get("annual_income", 50000)
    income_score = min(100, (annual_income / 100000) * 50 + 25)
    
    # Occupation scoring (stable occupations have higher risk tolerance)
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
    
    # Education level scoring
    education = personal_info.get("education", "bachelor")
    education_scores = {
        "high_school": 40,
        "bachelor": 60,
        "master": 75,
        "phd": 85
    }
    education_score = education_scores.get(education, 50)
    
    # Family situation scoring (family burden affects risk tolerance)
    dependents = personal_info.get("dependents", 0)
    family_score = max(20, 80 - dependents * 15)
    
    # Weighted average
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
    """Calculate portfolio Value at Risk (VaR)"""
    
    try:
        # Prepare returns data
        returns_data = prepare_returns_matrix(portfolio_positions, historical_data)
        
        # Calculate portfolio returns
        portfolio_weights = np.array(list(portfolio_positions.values()))
        portfolio_returns = returns_data.dot(portfolio_weights)
        
        var_results = {}
        
        for confidence_level in confidence_levels:
            for time_horizon in time_horizons:
                # Historical simulation VaR
                historical_var = calculate_historical_var(
                    portfolio_returns, confidence_level, time_horizon
                )
                
                # Parametric VaR (assuming normal distribution)
                parametric_var = calculate_parametric_var(
                    portfolio_returns, confidence_level, time_horizon
                )
                
                # Monte Carlo simulation VaR
                monte_carlo_var = calculate_monte_carlo_var(
                    portfolio_returns, confidence_level, time_horizon
                )
                
                # Conditional Value at Risk (CVaR/Expected Shortfall)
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
                    "recommended_var": historical_var  # Use historical simulation as primary estimate
                }
        
        # Risk decomposition analysis
        component_var = calculate_component_var(
            portfolio_positions, returns_data, 0.95, 1
        )
        
        # Marginal risk contribution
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
        
        # Store VaR analysis results
        store_var_analysis(var_analysis, tool_context.state)
        
        return {
            "status": "var_calculated",
            "var_analysis": var_analysis
        }
        
    except Exception as e:
        logger.error(f"VaR calculation failed: {e}")
        return {
            "status": "var_error",
            "error": str(e)
        }

def calculate_historical_var(
    returns: pd.Series, 
    confidence_level: float, 
    time_horizon: int
) -> float:
    """Calculate VaR using historical simulation method"""
    
    # Adjust for time horizon
    scaled_returns = returns * np.sqrt(time_horizon)
    
    # Calculate percentile
    alpha = 1 - confidence_level
    var = -np.percentile(scaled_returns, alpha * 100)
    
    return float(var)

def perform_stress_testing(
    portfolio_data: Dict[str, Any],
    stress_scenarios: List[Dict[str, Any]],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """Stress testing tool"""
    
    try:
        stress_results = {}
        
        for scenario in stress_scenarios:
            scenario_name = scenario["name"]
            scenario_shocks = scenario["shocks"]
            
            # Apply stress scenario
            stressed_portfolio = apply_stress_scenario(
                portfolio_data, scenario_shocks
            )
            
            # Calculate stress test results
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
        
        # Comprehensive stress test analysis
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
        
        # Store stress test results
        store_stress_test(stress_test_report, tool_context.state)
        
        return {
            "status": "stress_test_completed",
            "stress_test_report": stress_test_report
        }
        
    except Exception as e:
        logger.error(f"Stress testing failed: {e}")
        return {
            "status": "stress_test_error",
            "error": str(e)
        }
```

This Financial Advisor Agent implementation demonstrates a complete automated system for personal financial planning, including portfolio management, risk assessment, financial planning, and other key functionalities. The system provides comprehensive investment advisory services with professional-grade analysis tools and risk management capabilities.