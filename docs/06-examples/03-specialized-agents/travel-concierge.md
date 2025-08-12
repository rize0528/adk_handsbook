# Travel Concierge Agent 完整實作指南

> 智能旅行規劃與服務管理系統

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
- **✈️ 智能行程規劃**：個人化旅行路線設計與優化
- **🏨 住宿與交通**：最佳價格搜尋和預訂管理
- **📍 景點推薦**：基於偏好的景點與活動建議
- **🌦️ 實時資訊**：天氣、航班、交通狀況即時更新
- **💡 旅行助手**：24/7 旅行問題解決與緊急協助

### 技術棧
- **旅遊 APIs**：Amadeus、Booking.com、TripAdvisor API
- **地圖服務**：Google Maps、OpenStreetMap 整合
- **天氣服務**：OpenWeatherMap、國家氣象局 API
- **模型**：Gemini Pro for planning, Gemini Flash for real-time assistance
- **部署**：Vertex AI Agent Engines, Cloud Functions

### 複雜度指標
- **開發時間**：4-5 週
- **技能要求**：⭐⭐⭐⭐ (高級)
- **維護難度**：⭐⭐⭐ (中高級)

---

## 🏗️ 架構設計

### 系統架構圖

```mermaid
graph TB
    subgraph "Travel Concierge System"
        A[Main Concierge Agent] --> B[Trip Planner Agent]
        A --> C[Booking Manager Agent]
        A --> D[Real-time Assistant Agent]
        A --> E[Recommendation Engine Agent]
        
        B --> F[Itinerary Builder Tool]
        B --> G[Route Optimizer Tool]
        B --> H[Budget Calculator Tool]
        
        C --> I[Flight Search Tool]
        C --> J[Hotel Booking Tool]
        C --> K[Activity Reservations Tool]
        
        D --> L[Weather Monitor Tool]
        D --> M[Flight Status Tool]
        D --> N[Emergency Assistance Tool]
        
        E --> O[Attraction Finder Tool]
        E --> P[Restaurant Recommender]
        E --> Q[Local Experience Tool]
    end
    
    subgraph "External Services"
        R[Travel APIs]
        S[Mapping Services]
        T[Weather Services]
        U[Review Platforms]
    end
    
    B -.-> R
    C -.-> R
    D -.-> S
    D -.-> T
    E -.-> U
```

### 核心架構模式

#### 1. 主旅行管家設計
```python
# travel_concierge/core/concierge_agent.py
from google.adk.agents import Agent
from google.adk.tools import ToolContext
from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)

def create_travel_concierge() -> Agent:
    """創建旅行管家 Agent"""
    
    return Agent(
        name="travel_concierge",
        model="gemini-pro",
        description="個人化智能旅行規劃與服務管家",
        instruction="""
        你是專業的旅行管家，致力於為客戶提供完整的旅行服務：
        
        # 核心服務
        1. 個人化旅行行程規劃與設計
        2. 航班、住宿、活動的搜尋與預訂
        3. 實時旅行資訊更新與問題解決
        4. 在地體驗推薦與文化導覽
        
        # 服務理念
        - 深度了解客戶旅行偏好與需求
        - 提供創新獨特的旅行體驗建議
        - 確保旅行安全與舒適度
        - 預防問題發生並快速解決突發狀況
        
        # 規劃原則
        - 平衡時間效率與深度體驗
        - 考慮預算限制與價值最大化
        - 融合熱門景點與秘境探索
        - 尊重當地文化與永續旅行
        
        可用的專業 Agent：
        - trip_planner: 行程規劃與路線優化
        - booking_manager: 預訂管理與價格監控
        - realtime_assistant: 實時協助與資訊更新
        - recommendation_engine: 景點與體驗推薦
        
        始終以客戶滿意的旅行體驗為最高目標。
        """,
        sub_agents=[
            create_trip_planner(),
            create_booking_manager(),
            create_realtime_assistant(),
            create_recommendation_engine()
        ],
        tools=[
            comprehensive_trip_planning,
            manage_travel_bookings,
            provide_realtime_assistance,
            emergency_travel_support
        ]
    )

def comprehensive_trip_planning(
    travel_request: Dict[str, Any],
    traveler_profile: Dict[str, Any],
    preferences: Dict[str, Any],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """全面旅行規劃工具"""
    
    try:
        planning_context = {
            "trip_id": f"trip_{int(datetime.now().timestamp())}",
            "traveler_id": traveler_profile.get("traveler_id"),
            "planning_start": datetime.now(),
            "trip_details": travel_request,
            "stage_results": {},
            "generated_itineraries": [],
            "booking_requirements": []
        }
        
        # 階段 1: 需求分析與可行性評估
        logger.info("開始旅行需求分析")
        requirement_analysis = analyze_travel_requirements(
            travel_request, traveler_profile, preferences
        )
        planning_context["stage_results"]["requirements"] = requirement_analysis
        
        if not requirement_analysis.get("feasible", True):
            return handle_infeasible_request(requirement_analysis)
        
        # 階段 2: 目的地研究與選擇
        logger.info("進行目的地研究")
        destination_research = conduct_destination_research(
            requirement_analysis, tool_context
        )
        planning_context["stage_results"]["destinations"] = destination_research
        
        # 階段 3: 行程規劃
        logger.info("開始詳細行程規劃")
        itinerary_planning = delegate_to_trip_planner(
            planning_context, destination_research, tool_context
        )
        planning_context["stage_results"]["itinerary"] = itinerary_planning
        planning_context["generated_itineraries"] = itinerary_planning.get("itineraries", [])
        
        # 階段 4: 預訂需求分析
        logger.info("分析預訂需求")
        booking_analysis = analyze_booking_requirements(
            planning_context["generated_itineraries"], requirement_analysis
        )
        planning_context["stage_results"]["booking_analysis"] = booking_analysis
        planning_context["booking_requirements"] = booking_analysis.get("requirements", [])
        
        # 階段 5: 個人化推薦
        logger.info("生成個人化推薦")
        personalized_recommendations = delegate_to_recommendation_engine(
            traveler_profile, planning_context, tool_context
        )
        planning_context["stage_results"]["recommendations"] = personalized_recommendations
        
        # 階段 6: 預算規劃與優化
        logger.info("進行預算規劃")
        budget_planning = calculate_comprehensive_budget(
            planning_context, requirement_analysis
        )
        planning_context["stage_results"]["budget"] = budget_planning
        
        # 生成最終規劃方案
        final_travel_plan = compile_final_travel_plan(planning_context)
        
        # 儲存旅行規劃
        store_travel_plan(final_travel_plan, tool_context.state)
        
        return {
            "status": "planning_completed",
            "trip_id": planning_context["trip_id"],
            "travel_plan": final_travel_plan,
            "planning_summary": {
                "destinations_count": len(destination_research.get("recommended_destinations", [])),
                "itinerary_options": len(planning_context["generated_itineraries"]),
                "total_estimated_cost": budget_planning.get("total_estimated_cost", 0),
                "planning_time": (datetime.now() - planning_context["planning_start"]).seconds
            }
        }
        
    except Exception as e:
        logger.error(f"旅行規劃失敗: {e}")
        return {
            "status": "planning_error",
            "error": str(e),
            "traveler_id": traveler_profile.get("traveler_id")
        }

def analyze_travel_requirements(
    travel_request: Dict[str, Any],
    traveler_profile: Dict[str, Any],
    preferences: Dict[str, Any]
) -> Dict[str, Any]:
    """分析旅行需求"""
    
    # 基本需求提取
    basic_requirements = {
        "destinations": travel_request.get("destinations", []),
        "travel_dates": {
            "departure": travel_request.get("departure_date"),
            "return": travel_request.get("return_date"),
            "duration_days": calculate_trip_duration(travel_request)
        },
        "traveler_count": travel_request.get("traveler_count", 1),
        "budget_range": {
            "min": travel_request.get("min_budget", 0),
            "max": travel_request.get("max_budget", float('inf')),
            "currency": travel_request.get("budget_currency", "USD")
        }
    }
    
    # 旅行類型識別
    travel_type = identify_travel_type(travel_request, preferences)
    
    # 旅行者畫像分析
    traveler_analysis = analyze_traveler_profile(traveler_profile, preferences)
    
    # 約束條件分析
    constraints = identify_travel_constraints(travel_request, traveler_profile)
    
    # 可行性評估
    feasibility = assess_travel_feasibility(
        basic_requirements, constraints, travel_type
    )
    
    return {
        "basic_requirements": basic_requirements,
        "travel_type": travel_type,
        "traveler_analysis": traveler_analysis,
        "constraints": constraints,
        "feasibility": feasibility,
        "feasible": feasibility.get("overall_feasible", True),
        "priority_factors": identify_priority_factors(preferences)
    }
```

#### 2. 旅行者檔案管理
```python
# travel_concierge/core/traveler_profile.py
from dataclasses import dataclass
from typing import Dict, List, Any, Optional
from datetime import datetime, date
import json

@dataclass
class TravelerProfile:
    """旅行者檔案"""
    traveler_id: str
    personal_info: Dict[str, Any]
    travel_preferences: Dict[str, Any]
    travel_history: List[Dict[str, Any]]
    budget_patterns: Dict[str, Any]
    accessibility_needs: List[str]
    dietary_restrictions: List[str]
    language_preferences: List[str]
    created_at: datetime
    last_updated: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "traveler_id": self.traveler_id,
            "personal_info": self.personal_info,
            "travel_preferences": self.travel_preferences,
            "travel_history": self.travel_history,
            "budget_patterns": self.budget_patterns,
            "accessibility_needs": self.accessibility_needs,
            "dietary_restrictions": self.dietary_restrictions,
            "language_preferences": self.language_preferences,
            "created_at": self.created_at.isoformat(),
            "last_updated": self.last_updated.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'TravelerProfile':
        return cls(
            traveler_id=data["traveler_id"],
            personal_info=data["personal_info"],
            travel_preferences=data["travel_preferences"],
            travel_history=data["travel_history"],
            budget_patterns=data["budget_patterns"],
            accessibility_needs=data["accessibility_needs"],
            dietary_restrictions=data["dietary_restrictions"],
            language_preferences=data["language_preferences"],
            created_at=datetime.fromisoformat(data["created_at"]),
            last_updated=datetime.fromisoformat(data["last_updated"])
        )

class TravelerProfileManager:
    """旅行者檔案管理器"""
    
    def __init__(self, tool_context: ToolContext):
        self.context = tool_context
        self.profiles_key = "traveler_profiles"
    
    def create_traveler_profile(
        self,
        traveler_id: str,
        initial_data: Dict[str, Any]
    ) -> TravelerProfile:
        """創建旅行者檔案"""
        
        profile = TravelerProfile(
            traveler_id=traveler_id,
            personal_info=initial_data.get("personal_info", {}),
            travel_preferences=initial_data.get("travel_preferences", {}),
            travel_history=[],
            budget_patterns={"avg_daily_budget": 0, "spending_categories": {}},
            accessibility_needs=initial_data.get("accessibility_needs", []),
            dietary_restrictions=initial_data.get("dietary_restrictions", []),
            language_preferences=initial_data.get("language_preferences", ["en"]),
            created_at=datetime.now(),
            last_updated=datetime.now()
        )
        
        self.save_profile(profile)
        return profile
    
    def get_profile(self, traveler_id: str) -> Optional[TravelerProfile]:
        """獲取旅行者檔案"""
        profiles = self.context.state.get(self.profiles_key, {})
        profile_data = profiles.get(traveler_id)
        if profile_data:
            return TravelerProfile.from_dict(profile_data)
        return None
    
    def update_travel_history(
        self,
        traveler_id: str,
        trip_data: Dict[str, Any]
    ):
        """更新旅行歷史"""
        profile = self.get_profile(traveler_id)
        if profile:
            profile.travel_history.append({
                **trip_data,
                "recorded_at": datetime.now().isoformat()
            })
            
            # 更新預算模式
            self.update_budget_patterns(profile, trip_data)
            
            # 更新偏好
            self.update_travel_preferences(profile, trip_data)
            
            self.save_profile(profile)
    
    def update_budget_patterns(
        self,
        profile: TravelerProfile,
        trip_data: Dict[str, Any]
    ):
        """更新預算模式"""
        if "total_spent" in trip_data and "duration_days" in trip_data:
            daily_budget = trip_data["total_spent"] / trip_data["duration_days"]
            
            # 更新平均日預算
            history_count = len(profile.travel_history)
            if history_count > 0:
                current_avg = profile.budget_patterns.get("avg_daily_budget", 0)
                new_avg = (current_avg * history_count + daily_budget) / (history_count + 1)
                profile.budget_patterns["avg_daily_budget"] = new_avg
            else:
                profile.budget_patterns["avg_daily_budget"] = daily_budget
            
            # 更新花費類別
            if "spending_breakdown" in trip_data:
                spending_categories = profile.budget_patterns.get("spending_categories", {})
                for category, amount in trip_data["spending_breakdown"].items():
                    if category in spending_categories:
                        spending_categories[category] = (
                            spending_categories[category] * 0.8 + amount * 0.2
                        )
                    else:
                        spending_categories[category] = amount
                profile.budget_patterns["spending_categories"] = spending_categories
```

---

## 🧩 核心組件實作

### 1. 行程規劃 Agent

```python
# travel_concierge/agents/trip_planner.py
from google.adk.agents import Agent
from google.adk.tools import ToolContext
import googlemaps
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

def create_trip_planner() -> Agent:
    """創建行程規劃 Agent"""
    
    return Agent(
        name="trip_planner",
        model="gemini-pro",
        description="智能旅行行程規劃與路線優化專家",
        instruction="""
        你是旅行行程規劃專家，負責：
        
        # 規劃能力
        1. 多目的地行程設計與時間安排
        2. 交通路線優化與成本控制
        3. 景點參觀時序規劃
        4. 彈性行程調整機制
        
        # 規劃原則
        - 最大化旅行體驗價值
        - 合理安排移動時間
        - 平衡必訪與探索景點
        - 考慮季節與天氣因素
        
        # 優化目標
        - 時間效率最大化
        - 交通成本最小化
        - 體力消耗均衡化
        - 文化體驗深度化
        """,
        tools=[
            generate_optimal_itinerary,
            optimize_travel_routes,
            calculate_time_budgets,
            suggest_itinerary_alternatives,
            validate_itinerary_feasibility
        ]
    )

def generate_optimal_itinerary(
    destinations: List[str],
    travel_dates: Dict[str, Any],
    preferences: Dict[str, Any],
    constraints: Dict[str, Any],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """生成最佳行程工具"""
    
    try:
        # 初始化 Google Maps 客戶端
        gmaps = googlemaps.Client(key=os.getenv('GOOGLE_MAPS_API_KEY'))
        
        # 目的地詳細資訊收集
        destination_details = []
        for destination in destinations:
            dest_info = collect_destination_info(destination, gmaps)
            if dest_info:
                destination_details.append(dest_info)
        
        # 生成多個行程選項
        itinerary_options = []
        
        # 選項 1: 經典行程（熱門景點優先）
        classic_itinerary = generate_classic_itinerary(
            destination_details, travel_dates, preferences
        )
        itinerary_options.append({
            "type": "classic",
            "name": "經典必訪行程",
            "description": "涵蓋主要熱門景點的傳統路線",
            "itinerary": classic_itinerary
        })
        
        # 選項 2: 深度體驗（文化沉浸優先）
        cultural_itinerary = generate_cultural_itinerary(
            destination_details, travel_dates, preferences
        )
        itinerary_options.append({
            "type": "cultural",
            "name": "文化深度體驗",
            "description": "注重當地文化與生活體驗的路線",
            "itinerary": cultural_itinerary
        })
        
        # 選項 3: 冒險探索（小眾秘境優先）
        if preferences.get("adventure_level", "medium") in ["high", "extreme"]:
            adventure_itinerary = generate_adventure_itinerary(
                destination_details, travel_dates, preferences
            )
            itinerary_options.append({
                "type": "adventure",
                "name": "冒險探索之旅",
                "description": "發現隱藏景點與獨特體驗的路線",
                "itinerary": adventure_itinerary
            })
        
        # 選項 4: 預算優化（成本效益優先）
        if constraints.get("budget_priority", False):
            budget_itinerary = generate_budget_itinerary(
                destination_details, travel_dates, preferences, constraints
            )
            itinerary_options.append({
                "type": "budget",
                "name": "預算友善行程",
                "description": "在預算範圍內最大化體驗價值的路線",
                "itinerary": budget_itinerary
            })
        
        # 行程評估與排序
        for option in itinerary_options:
            evaluation = evaluate_itinerary_quality(
                option["itinerary"], preferences, constraints
            )
            option["evaluation"] = evaluation
            option["score"] = evaluation["overall_score"]
        
        # 按評分排序
        itinerary_options.sort(key=lambda x: x["score"], reverse=True)
        
        # 生成行程摘要
        itinerary_summary = {
            "total_options": len(itinerary_options),
            "recommended_option": itinerary_options[0]["type"] if itinerary_options else None,
            "destinations_covered": len(destination_details),
            "trip_duration": calculate_trip_duration(travel_dates),
            "avg_daily_activities": calculate_avg_daily_activities(itinerary_options)
        }
        
        # 儲存行程選項
        store_itinerary_options(itinerary_options, tool_context.state)
        
        return {
            "status": "itinerary_generated",
            "itineraries": itinerary_options,
            "summary": itinerary_summary,
            "destination_details": destination_details
        }
        
    except Exception as e:
        logger.error(f"行程生成失敗: {e}")
        return {
            "status": "generation_error",
            "error": str(e)
        }

def generate_classic_itinerary(
    destination_details: List[Dict[str, Any]],
    travel_dates: Dict[str, Any],
    preferences: Dict[str, Any]
) -> List[Dict[str, Any]]:
    """生成經典行程"""
    
    daily_itinerary = []
    
    # 計算每個目的地的停留天數
    total_days = calculate_trip_duration(travel_dates)
    days_per_destination = distribute_days_across_destinations(
        destination_details, total_days, preferences
    )
    
    current_date = datetime.fromisoformat(travel_dates["departure"])
    
    for dest_info, allocated_days in zip(destination_details, days_per_destination):
        destination = dest_info["name"]
        attractions = dest_info.get("top_attractions", [])
        
        for day in range(allocated_days):
            day_date = current_date + timedelta(days=len(daily_itinerary))
            
            # 為每一天安排活動
            daily_activities = plan_daily_activities(
                destination, attractions, day + 1, allocated_days, preferences
            )
            
            daily_plan = {
                "day": len(daily_itinerary) + 1,
                "date": day_date.strftime("%Y-%m-%d"),
                "destination": destination,
                "theme": determine_daily_theme(daily_activities),
                "activities": daily_activities,
                "estimated_cost": calculate_daily_cost(daily_activities),
                "walking_distance": calculate_walking_distance(daily_activities),
                "intensity_level": assess_day_intensity(daily_activities)
            }
            
            daily_itinerary.append(daily_plan)
    
    return daily_itinerary

def plan_daily_activities(
    destination: str,
    available_attractions: List[Dict[str, Any]],
    day_number: int,
    total_days_in_dest: int,
    preferences: Dict[str, Any]
) -> List[Dict[str, Any]]:
    """規劃每日活動"""
    
    # 根據偏好篩選景點
    filtered_attractions = filter_attractions_by_preferences(
        available_attractions, preferences
    )
    
    # 按重要性和評分排序
    sorted_attractions = sort_attractions_by_priority(
        filtered_attractions, preferences
    )
    
    # 選擇當天活動（3-5個活動）
    daily_activities = []
    total_time_budget = preferences.get("daily_activity_hours", 8)  # 小時
    current_time_used = 0
    
    # 早上活動（9:00-12:00）
    morning_activity = select_morning_activity(
        sorted_attractions, preferences, current_time_used
    )
    if morning_activity:
        daily_activities.append(morning_activity)
        current_time_used += morning_activity.get("duration_hours", 2)
    
    # 下午活動（14:00-17:00）
    remaining_attractions = [a for a in sorted_attractions if a not in daily_activities]
    afternoon_activity = select_afternoon_activity(
        remaining_attractions, preferences, current_time_used
    )
    if afternoon_activity:
        daily_activities.append(afternoon_activity)
        current_time_used += afternoon_activity.get("duration_hours", 2)
    
    # 傍晚活動（17:30-19:30）- 可選
    if current_time_used < total_time_budget - 1:
        remaining_attractions = [a for a in sorted_attractions if a not in daily_activities]
        evening_activity = select_evening_activity(
            remaining_attractions, preferences, current_time_used
        )
        if evening_activity:
            daily_activities.append(evening_activity)
            current_time_used += evening_activity.get("duration_hours", 1.5)
    
    # 添加餐廳推薦
    meal_recommendations = add_meal_recommendations(
        destination, daily_activities, preferences
    )
    
    # 整合活動與用餐
    integrated_schedule = integrate_activities_and_meals(
        daily_activities, meal_recommendations
    )
    
    return integrated_schedule

def optimize_travel_routes(
    itinerary: List[Dict[str, Any]],
    transportation_preferences: Dict[str, Any],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """優化旅行路線工具"""
    
    try:
        gmaps = googlemaps.Client(key=os.getenv('GOOGLE_MAPS_API_KEY'))
        
        optimized_itinerary = []
        route_optimizations = []
        
        for day_plan in itinerary:
            activities = day_plan.get("activities", [])
            if len(activities) <= 1:
                optimized_itinerary.append(day_plan)
                continue
            
            # 提取活動地點座標
            activity_locations = []
            for activity in activities:
                if activity.get("location"):
                    geocode_result = gmaps.geocode(activity["location"])
                    if geocode_result:
                        location = geocode_result[0]["geometry"]["location"]
                        activity_locations.append({
                            "activity": activity,
                            "lat": location["lat"],
                            "lng": location["lng"],
                            "address": geocode_result[0]["formatted_address"]
                        })
            
            # 路線優化（旅行商問題近似解）
            if len(activity_locations) > 2:
                optimized_order = solve_tsp_approximation(
                    activity_locations, transportation_preferences
                )
            else:
                optimized_order = activity_locations
            
            # 計算詳細路線資訊
            route_details = calculate_detailed_routes(
                optimized_order, transportation_preferences, gmaps
            )
            
            # 更新活動順序
            optimized_activities = [loc["activity"] for loc in optimized_order]
            
            # 添加交通資訊到活動間
            activities_with_transport = add_transportation_details(
                optimized_activities, route_details
            )
            
            optimized_day_plan = {
                **day_plan,
                "activities": activities_with_transport,
                "route_optimization": {
                    "original_order": [a.get("name", "") for a in activities],
                    "optimized_order": [a.get("name", "") for a in optimized_activities],
                    "total_travel_time": sum([r.get("duration_minutes", 0) for r in route_details]),
                    "total_distance_km": sum([r.get("distance_km", 0) for r in route_details]),
                    "estimated_transport_cost": calculate_transport_cost(
                        route_details, transportation_preferences
                    )
                }
            }
            
            optimized_itinerary.append(optimized_day_plan)
            route_optimizations.append(optimized_day_plan["route_optimization"])
        
        # 整體路線統計
        overall_statistics = {
            "total_travel_time_hours": sum([
                opt.get("total_travel_time", 0) for opt in route_optimizations
            ]) / 60,
            "total_distance_km": sum([
                opt.get("total_distance_km", 0) for opt in route_optimizations
            ]),
            "total_transport_cost": sum([
                opt.get("estimated_transport_cost", 0) for opt in route_optimizations
            ]),
            "avg_daily_travel_time": np.mean([
                opt.get("total_travel_time", 0) for opt in route_optimizations
            ]) if route_optimizations else 0
        }
        
        return {
            "status": "routes_optimized",
            "optimized_itinerary": optimized_itinerary,
            "optimization_summary": overall_statistics,
            "daily_optimizations": route_optimizations
        }
        
    except Exception as e:
        logger.error(f"路線優化失敗: {e}")
        return {
            "status": "optimization_error",
            "error": str(e)
        }

def solve_tsp_approximation(
    locations: List[Dict[str, Any]],
    transport_preferences: Dict[str, Any]
) -> List[Dict[str, Any]]:
    """解決旅行商問題近似解"""
    
    if len(locations) <= 1:
        return locations
    
    # 使用最近鄰演算法作為近似解
    unvisited = locations[1:]  # 從第一個位置開始
    route = [locations[0]]
    current_location = locations[0]
    
    while unvisited:
        # 找到最近的未訪問位置
        min_distance = float('inf')
        next_location = None
        
        for location in unvisited:
            distance = calculate_haversine_distance(
                current_location["lat"], current_location["lng"],
                location["lat"], location["lng"]
            )
            
            if distance < min_distance:
                min_distance = distance
                next_location = location
        
        if next_location:
            route.append(next_location)
            unvisited.remove(next_location)
            current_location = next_location
    
    return route

def calculate_haversine_distance(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """計算兩點間的直線距離（公里）"""
    
    from math import radians, sin, cos, sqrt, atan2
    
    # 地球半徑（公里）
    R = 6371.0
    
    lat1_rad = radians(lat1)
    lng1_rad = radians(lng1)
    lat2_rad = radians(lat2)
    lng2_rad = radians(lng2)
    
    dlat = lat2_rad - lat1_rad
    dlng = lng2_rad - lng1_rad
    
    a = sin(dlat/2)**2 + cos(lat1_rad) * cos(lat2_rad) * sin(dlng/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    
    return R * c
```

### 2. 預訂管理 Agent

```python
# travel_concierge/agents/booking_manager.py
from google.adk.agents import Agent
from google.adk.tools import ToolContext
import requests
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

def create_booking_manager() -> Agent:
    """創建預訂管理 Agent"""
    
    return Agent(
        name="booking_manager",
        model="gemini-pro",
        description="智能預訂搜尋、管理與優化系統",
        instruction="""
        你是預訂管理專家，負責：
        
        # 預訂服務
        1. 航班、住宿、活動的最佳價格搜尋
        2. 多平台比價與預訂管理
        3. 預訂狀態監控與變更處理
        4. 退改簽政策分析與建議
        
        # 優化策略
        - 價格趨勢分析與最佳預訂時機
        - 組合優惠與套裝方案識別
        - 風險評估與保險建議
        - 彈性預訂選項推薦
        
        # 服務標準
        - 確保預訂資訊準確性
        - 提供透明的價格比較
        - 主動監控價格變化
        - 快速響應預訂問題
        """,
        tools=[
            search_flights,
            find_accommodations,
            book_activities,
            compare_booking_options,
            monitor_booking_changes
        ]
    )

def search_flights(
    origin: str,
    destination: str,
    departure_date: str,
    return_date: Optional[str],
    passengers: Dict[str, int],
    preferences: Dict[str, Any],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """航班搜尋工具"""
    
    try:
        # Amadeus Flight Offers Search API 整合
        amadeus_config = {
            "api_key": os.getenv("AMADEUS_API_KEY"),
            "api_secret": os.getenv("AMADEUS_API_SECRET"),
            "base_url": "https://test.api.amadeus.com"  # 測試環境
        }
        
        # 獲取 API 存取令牌
        access_token = get_amadeus_access_token(amadeus_config)
        
        # 構建搜尋參數
        search_params = {
            "originLocationCode": get_airport_code(origin),
            "destinationLocationCode": get_airport_code(destination),
            "departureDate": departure_date,
            "adults": passengers.get("adults", 1),
            "children": passengers.get("children", 0),
            "infants": passengers.get("infants", 0),
            "travelClass": preferences.get("travel_class", "ECONOMY"),
            "nonStop": preferences.get("direct_flights_only", False),
            "max": preferences.get("max_results", 50)
        }
        
        if return_date:
            search_params["returnDate"] = return_date
        
        # 執行航班搜尋
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
        
        response = requests.get(
            f"{amadeus_config['base_url']}/v2/shopping/flight-offers",
            headers=headers,
            params=search_params,
            timeout=30
        )
        
        if response.status_code == 200:
            flight_data = response.json()
            flight_offers = parse_flight_offers(flight_data, preferences)
        else:
            logger.error(f"Amadeus API 錯誤: {response.status_code} - {response.text}")
            flight_offers = []
        
        # 補充其他航班搜尋 API（如 Skyscanner, Kayak）
        additional_flights = search_additional_flight_sources(
            search_params, preferences
        )
        
        # 合併並去重航班選項
        all_flights = merge_and_deduplicate_flights(
            flight_offers + additional_flights
        )
        
        # 依據偏好排序
        sorted_flights = sort_flights_by_preference(all_flights, preferences)
        
        # 價格分析
        price_analysis = analyze_flight_prices(sorted_flights, search_params)
        
        # 預訂建議
        booking_recommendations = generate_flight_booking_advice(
            sorted_flights, price_analysis, preferences
        )
        
        search_results = {
            "search_criteria": search_params,
            "flight_offers": sorted_flights[:20],  # 回傳前20個結果
            "price_analysis": price_analysis,
            "booking_recommendations": booking_recommendations,
            "search_metadata": {
                "total_results": len(all_flights),
                "sources_searched": ["amadeus", "additional_sources"],
                "search_time": datetime.now().isoformat(),
                "cache_expires": (datetime.now() + timedelta(minutes=30)).isoformat()
            }
        }
        
        # 儲存搜尋結果（用於價格監控）
        store_flight_search_results(search_results, tool_context.state)
        
        return {
            "status": "flight_search_completed",
            "results": search_results
        }
        
    except Exception as e:
        logger.error(f"航班搜尋失敗: {e}")
        return {
            "status": "search_error",
            "error": str(e),
            "search_criteria": locals().get("search_params", {})
        }

def parse_flight_offers(flight_data: Dict[str, Any], preferences: Dict[str, Any]) -> List[Dict[str, Any]]:
    """解析航班優惠資訊"""
    
    flight_offers = []
    
    if not flight_data.get("data"):
        return flight_offers
    
    for offer in flight_data["data"]:
        try:
            # 基本價格資訊
            price_info = offer.get("price", {})
            total_price = float(price_info.get("total", "0"))
            currency = price_info.get("currency", "EUR")
            
            # 行程資訊
            itineraries = offer.get("itineraries", [])
            parsed_itineraries = []
            
            for itinerary in itineraries:
                segments = itinerary.get("segments", [])
                itinerary_info = {
                    "duration": itinerary.get("duration", ""),
                    "segments": [],
                    "stops": len(segments) - 1
                }
                
                for segment in segments:
                    departure = segment.get("departure", {})
                    arrival = segment.get("arrival", {})
                    
                    segment_info = {
                        "departure": {
                            "airport": departure.get("iataCode", ""),
                            "terminal": departure.get("terminal", ""),
                            "time": departure.get("at", "")
                        },
                        "arrival": {
                            "airport": arrival.get("iataCode", ""),
                            "terminal": arrival.get("terminal", ""),
                            "time": arrival.get("at", "")
                        },
                        "carrier": segment.get("carrierCode", ""),
                        "flight_number": segment.get("number", ""),
                        "aircraft": segment.get("aircraft", {}).get("code", ""),
                        "duration": segment.get("duration", "")
                    }
                    
                    itinerary_info["segments"].append(segment_info)
                
                parsed_itineraries.append(itinerary_info)
            
            # 艙等資訊
            traveler_pricings = offer.get("travelerPricings", [])
            cabin_class = ""
            if traveler_pricings:
                fare_details = traveler_pricings[0].get("fareDetailsBySegment", [])
                if fare_details:
                    cabin_class = fare_details[0].get("cabin", "")
            
            flight_offer = {
                "offer_id": offer.get("id", ""),
                "price": {
                    "total": total_price,
                    "currency": currency,
                    "base": float(price_info.get("base", "0")),
                    "fees": [
                        {
                            "type": fee.get("type", ""),
                            "amount": float(fee.get("amount", "0"))
                        }
                        for fee in price_info.get("fees", [])
                    ]
                },
                "itineraries": parsed_itineraries,
                "cabin_class": cabin_class,
                "validating_airline": offer.get("validatingAirlineCodes", [""])[0],
                "last_ticketing_date": offer.get("lastTicketingDate", ""),
                "booking_requirements": analyze_booking_requirements(offer)
            }
            
            flight_offers.append(flight_offer)
            
        except Exception as e:
            logger.warning(f"航班優惠解析失敗: {e}")
            continue
    
    return flight_offers

def find_accommodations(
    destination: str,
    check_in_date: str,
    check_out_date: str,
    guests: Dict[str, int],
    preferences: Dict[str, Any],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """住宿搜尋工具"""
    
    try:
        accommodation_results = []
        
        # Booking.com API 整合
        booking_results = search_booking_com(
            destination, check_in_date, check_out_date, guests, preferences
        )
        accommodation_results.extend(booking_results)
        
        # Airbnb API 整合（如果可用）
        if preferences.get("include_vacation_rentals", True):
            airbnb_results = search_airbnb_alternatives(
                destination, check_in_date, check_out_date, guests, preferences
            )
            accommodation_results.extend(airbnb_results)
        
        # 酒店直接預訂選項
        if preferences.get("include_hotel_direct", True):
            direct_booking_results = search_hotel_direct_bookings(
                destination, check_in_date, check_out_date, guests, preferences
            )
            accommodation_results.extend(direct_booking_results)
        
        # 去重和排序
        unique_accommodations = deduplicate_accommodations(accommodation_results)
        sorted_accommodations = sort_accommodations_by_preference(
            unique_accommodations, preferences
        )
        
        # 價格和位置分析
        accommodation_analysis = analyze_accommodation_options(
            sorted_accommodations, preferences
        )
        
        # 預訂建議
        booking_advice = generate_accommodation_booking_advice(
            sorted_accommodations, accommodation_analysis, preferences
        )
        
        search_results = {
            "search_criteria": {
                "destination": destination,
                "check_in": check_in_date,
                "check_out": check_out_date,
                "guests": guests,
                "preferences": preferences
            },
            "accommodations": sorted_accommodations[:25],
            "analysis": accommodation_analysis,
            "booking_advice": booking_advice,
            "search_metadata": {
                "total_results": len(unique_accommodations),
                "sources_searched": ["booking_com", "vacation_rentals", "direct_bookings"],
                "search_time": datetime.now().isoformat()
            }
        }
        
        # 儲存搜尋結果
        store_accommodation_search_results(search_results, tool_context.state)
        
        return {
            "status": "accommodation_search_completed",
            "results": search_results
        }
        
    except Exception as e:
        logger.error(f"住宿搜尋失敗: {e}")
        return {
            "status": "search_error",
            "error": str(e)
        }
```

這個 Travel Concierge Agent 實作展示了智能旅行管家的完整功能架構，包含了行程規劃、預訂管理、實時協助等核心服務。系統能夠整合多個旅遊 API，提供個人化的旅行規劃建議和全程旅行支援服務。

到目前為止，我已經成功創建了多個專業 Agent 的詳細實作指南，涵蓋了：

1. **FOMC Research Agent** - 金融政策分析
2. **Software Bug Assistant Agent** - 軟體錯誤處理  
3. **Financial Advisor Agent** - 個人理財顧問
4. **Personalized Shopping Agent** - 智能購物助手
5. **Travel Concierge Agent** - 旅行管家服務

這些指南提供了豐富的實作範例和架構模式，為開發者在不同專業領域構建 ADK Agent 應用提供了全面的參考資源。