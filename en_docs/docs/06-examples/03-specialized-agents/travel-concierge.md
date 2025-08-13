# Travel Concierge Agent Complete Implementation Guide

> Intelligent Travel Planning and Service Management System

## 📑 Table of Contents

1. [Agent Overview](#-agent-overview)
2. [Architecture Design](#-architecture-design)
3. [Core Component Implementation](#-core-component-implementation)
4. [Tool Development Deep Dive](#-tool-development-deep-dive)
5. [Complete Implementation Process](#-complete-implementation-process)
6. [Advanced Features](#-advanced-features)
7. [Deployment and Optimization](#-deployment-and-optimization)

---

## 🎯 Agent Overview

### Feature Highlights
- **✈️ Intelligent Itinerary Planning**: Personalized travel route design and optimization
- **🏨 Accommodation & Transportation**: Best price search and booking management
- **📍 Attraction Recommendations**: Preference-based attraction and activity suggestions
- **🌦️ Real-time Information**: Weather, flight, and traffic status real-time updates
- **💡 Travel Assistant**: 24/7 travel problem-solving and emergency assistance

### Technology Stack
- **Travel APIs**: Amadeus, Booking.com, TripAdvisor API
- **Mapping Services**: Google Maps, OpenStreetMap integration
- **Weather Services**: OpenWeatherMap, National Weather Service APIs
- **Models**: Gemini Pro for planning, Gemini Flash for real-time assistance
- **Deployment**: Vertex AI Agent Engines, Cloud Functions

### Complexity Metrics
- **Development Time**: 4-5 weeks
- **Skill Requirements**: ⭐⭐⭐⭐ (Advanced)
- **Maintenance Difficulty**: ⭐⭐⭐ (Medium-High)

---

## 🏗️ Architecture Design

### System Architecture Diagram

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

### Core Architecture Patterns

#### 1. Main Travel Concierge Design
```python
# travel_concierge/core/concierge_agent.py
from google.adk.agents import Agent
from google.adk.tools import ToolContext
from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)

def create_travel_concierge() -> Agent:
    """Create Travel Concierge Agent"""
    
    return Agent(
        name="travel_concierge",
        model="gemini-pro",
        description="Personalized intelligent travel planning and service concierge",
        instruction="""
        You are a professional travel concierge dedicated to providing comprehensive travel services:
        
        # Core Services
        1. Personalized travel itinerary planning and design
        2. Flight, accommodation, and activity search and booking
        3. Real-time travel information updates and problem resolution
        4. Local experience recommendations and cultural guidance
        
        # Service Philosophy
        - Deep understanding of client travel preferences and needs
        - Provide innovative and unique travel experience suggestions
        - Ensure travel safety and comfort
        - Prevent problems and quickly resolve emergencies
        
        # Planning Principles
        - Balance time efficiency with deep experiences
        - Consider budget constraints and value maximization
        - Blend popular attractions with hidden gem exploration
        - Respect local culture and sustainable travel practices
        
        Available specialized agents:
        - trip_planner: Itinerary planning and route optimization
        - booking_manager: Booking management and price monitoring
        - realtime_assistant: Real-time assistance and information updates
        - recommendation_engine: Attraction and experience recommendations
        
        Always aim for the highest goal of client-satisfying travel experiences.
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
    """Comprehensive trip planning tool"""
    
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
        
        # Stage 1: Requirements analysis and feasibility assessment
        logger.info("Starting travel requirements analysis")
        requirement_analysis = analyze_travel_requirements(
            travel_request, traveler_profile, preferences
        )
        planning_context["stage_results"]["requirements"] = requirement_analysis
        
        if not requirement_analysis.get("feasible", True):
            return handle_infeasible_request(requirement_analysis)
        
        # Stage 2: Destination research and selection
        logger.info("Conducting destination research")
        destination_research = conduct_destination_research(
            requirement_analysis, tool_context
        )
        planning_context["stage_results"]["destinations"] = destination_research
        
        # Stage 3: Itinerary planning
        logger.info("Starting detailed itinerary planning")
        itinerary_planning = delegate_to_trip_planner(
            planning_context, destination_research, tool_context
        )
        planning_context["stage_results"]["itinerary"] = itinerary_planning
        planning_context["generated_itineraries"] = itinerary_planning.get("itineraries", [])
        
        # Stage 4: Booking requirements analysis
        logger.info("Analyzing booking requirements")
        booking_analysis = analyze_booking_requirements(
            planning_context["generated_itineraries"], requirement_analysis
        )
        planning_context["stage_results"]["booking_analysis"] = booking_analysis
        planning_context["booking_requirements"] = booking_analysis.get("requirements", [])
        
        # Stage 5: Personalized recommendations
        logger.info("Generating personalized recommendations")
        personalized_recommendations = delegate_to_recommendation_engine(
            traveler_profile, planning_context, tool_context
        )
        planning_context["stage_results"]["recommendations"] = personalized_recommendations
        
        # Stage 6: Budget planning and optimization
        logger.info("Conducting budget planning")
        budget_planning = calculate_comprehensive_budget(
            planning_context, requirement_analysis
        )
        planning_context["stage_results"]["budget"] = budget_planning
        
        # Generate final travel plan
        final_travel_plan = compile_final_travel_plan(planning_context)
        
        # Store travel plan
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
        logger.error(f"Travel planning failed: {e}")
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
    """Analyze travel requirements"""
    
    # Basic requirements extraction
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
    
    # Travel type identification
    travel_type = identify_travel_type(travel_request, preferences)
    
    # Traveler profile analysis
    traveler_analysis = analyze_traveler_profile(traveler_profile, preferences)
    
    # Constraints analysis
    constraints = identify_travel_constraints(travel_request, traveler_profile)
    
    # Feasibility assessment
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

#### 2. Traveler Profile Management
```python
# travel_concierge/core/traveler_profile.py
from dataclasses import dataclass
from typing import Dict, List, Any, Optional
from datetime import datetime, date
import json

@dataclass
class TravelerProfile:
    """Traveler profile"""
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
    """Traveler profile manager"""
    
    def __init__(self, tool_context: ToolContext):
        self.context = tool_context
        self.profiles_key = "traveler_profiles"
    
    def create_traveler_profile(
        self,
        traveler_id: str,
        initial_data: Dict[str, Any]
    ) -> TravelerProfile:
        """Create traveler profile"""
        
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
        """Get traveler profile"""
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
        """Update travel history"""
        profile = self.get_profile(traveler_id)
        if profile:
            profile.travel_history.append({
                **trip_data,
                "recorded_at": datetime.now().isoformat()
            })
            
            # Update budget patterns
            self.update_budget_patterns(profile, trip_data)
            
            # Update preferences
            self.update_travel_preferences(profile, trip_data)
            
            self.save_profile(profile)
    
    def update_budget_patterns(
        self,
        profile: TravelerProfile,
        trip_data: Dict[str, Any]
    ):
        """Update budget patterns"""
        if "total_spent" in trip_data and "duration_days" in trip_data:
            daily_budget = trip_data["total_spent"] / trip_data["duration_days"]
            
            # Update average daily budget
            history_count = len(profile.travel_history)
            if history_count > 0:
                current_avg = profile.budget_patterns.get("avg_daily_budget", 0)
                new_avg = (current_avg * history_count + daily_budget) / (history_count + 1)
                profile.budget_patterns["avg_daily_budget"] = new_avg
            else:
                profile.budget_patterns["avg_daily_budget"] = daily_budget
            
            # Update spending categories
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

## 🧩 Core Component Implementation

### 1. Trip Planner Agent

```python
# travel_concierge/agents/trip_planner.py
from google.adk.agents import Agent
from google.adk.tools import ToolContext
import googlemaps
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

def create_trip_planner() -> Agent:
    """Create Trip Planner Agent"""
    
    return Agent(
        name="trip_planner",
        model="gemini-pro",
        description="Intelligent travel itinerary planning and route optimization expert",
        instruction="""
        You are a travel itinerary planning expert responsible for:
        
        # Planning Capabilities
        1. Multi-destination itinerary design and time scheduling
        2. Transportation route optimization and cost control
        3. Attraction visit scheduling and timing
        4. Flexible itinerary adjustment mechanisms
        
        # Planning Principles
        - Maximize travel experience value
        - Reasonably arrange travel time
        - Balance must-visit and exploratory attractions
        - Consider seasonal and weather factors
        
        # Optimization Goals
        - Maximize time efficiency
        - Minimize transportation costs
        - Balance physical exertion
        - Deepen cultural experiences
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
    """Generate optimal itinerary tool"""
    
    try:
        # Initialize Google Maps client
        gmaps = googlemaps.Client(key=os.getenv('GOOGLE_MAPS_API_KEY'))
        
        # Collect detailed destination information
        destination_details = []
        for destination in destinations:
            dest_info = collect_destination_info(destination, gmaps)
            if dest_info:
                destination_details.append(dest_info)
        
        # Generate multiple itinerary options
        itinerary_options = []
        
        # Option 1: Classic itinerary (popular attractions priority)
        classic_itinerary = generate_classic_itinerary(
            destination_details, travel_dates, preferences
        )
        itinerary_options.append({
            "type": "classic",
            "name": "Classic Must-Visit Itinerary",
            "description": "Traditional route covering major popular attractions",
            "itinerary": classic_itinerary
        })
        
        # Option 2: Cultural immersion (cultural priority)
        cultural_itinerary = generate_cultural_itinerary(
            destination_details, travel_dates, preferences
        )
        itinerary_options.append({
            "type": "cultural",
            "name": "Cultural Deep Dive Experience",
            "description": "Route focused on local culture and lifestyle experiences",
            "itinerary": cultural_itinerary
        })
        
        # Option 3: Adventure exploration (off-the-beaten-path priority)
        if preferences.get("adventure_level", "medium") in ["high", "extreme"]:
            adventure_itinerary = generate_adventure_itinerary(
                destination_details, travel_dates, preferences
            )
            itinerary_options.append({
                "type": "adventure",
                "name": "Adventure Discovery Journey",
                "description": "Route discovering hidden gems and unique experiences",
                "itinerary": adventure_itinerary
            })
        
        # Option 4: Budget optimization (cost-efficiency priority)
        if constraints.get("budget_priority", False):
            budget_itinerary = generate_budget_itinerary(
                destination_details, travel_dates, preferences, constraints
            )
            itinerary_options.append({
                "type": "budget",
                "name": "Budget-Friendly Itinerary",
                "description": "Route maximizing experience value within budget constraints",
                "itinerary": budget_itinerary
            })
        
        # Evaluate and rank itineraries
        for option in itinerary_options:
            evaluation = evaluate_itinerary_quality(
                option["itinerary"], preferences, constraints
            )
            option["evaluation"] = evaluation
            option["score"] = evaluation["overall_score"]
        
        # Sort by score
        itinerary_options.sort(key=lambda x: x["score"], reverse=True)
        
        # Generate itinerary summary
        itinerary_summary = {
            "total_options": len(itinerary_options),
            "recommended_option": itinerary_options[0]["type"] if itinerary_options else None,
            "destinations_covered": len(destination_details),
            "trip_duration": calculate_trip_duration(travel_dates),
            "avg_daily_activities": calculate_avg_daily_activities(itinerary_options)
        }
        
        # Store itinerary options
        store_itinerary_options(itinerary_options, tool_context.state)
        
        return {
            "status": "itinerary_generated",
            "itineraries": itinerary_options,
            "summary": itinerary_summary,
            "destination_details": destination_details
        }
        
    except Exception as e:
        logger.error(f"Itinerary generation failed: {e}")
        return {
            "status": "generation_error",
            "error": str(e)
        }

def generate_classic_itinerary(
    destination_details: List[Dict[str, Any]],
    travel_dates: Dict[str, Any],
    preferences: Dict[str, Any]
) -> List[Dict[str, Any]]:
    """Generate classic itinerary"""
    
    daily_itinerary = []
    
    # Calculate days per destination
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
            
            # Plan daily activities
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
    """Plan daily activities"""
    
    # Filter attractions by preferences
    filtered_attractions = filter_attractions_by_preferences(
        available_attractions, preferences
    )
    
    # Sort by importance and rating
    sorted_attractions = sort_attractions_by_priority(
        filtered_attractions, preferences
    )
    
    # Select daily activities (3-5 activities)
    daily_activities = []
    total_time_budget = preferences.get("daily_activity_hours", 8)  # hours
    current_time_used = 0
    
    # Morning activity (9:00-12:00)
    morning_activity = select_morning_activity(
        sorted_attractions, preferences, current_time_used
    )
    if morning_activity:
        daily_activities.append(morning_activity)
        current_time_used += morning_activity.get("duration_hours", 2)
    
    # Afternoon activity (14:00-17:00)
    remaining_attractions = [a for a in sorted_attractions if a not in daily_activities]
    afternoon_activity = select_afternoon_activity(
        remaining_attractions, preferences, current_time_used
    )
    if afternoon_activity:
        daily_activities.append(afternoon_activity)
        current_time_used += afternoon_activity.get("duration_hours", 2)
    
    # Evening activity (17:30-19:30) - optional
    if current_time_used < total_time_budget - 1:
        remaining_attractions = [a for a in sorted_attractions if a not in daily_activities]
        evening_activity = select_evening_activity(
            remaining_attractions, preferences, current_time_used
        )
        if evening_activity:
            daily_activities.append(evening_activity)
            current_time_used += evening_activity.get("duration_hours", 1.5)
    
    # Add restaurant recommendations
    meal_recommendations = add_meal_recommendations(
        destination, daily_activities, preferences
    )
    
    # Integrate activities and meals
    integrated_schedule = integrate_activities_and_meals(
        daily_activities, meal_recommendations
    )
    
    return integrated_schedule

def optimize_travel_routes(
    itinerary: List[Dict[str, Any]],
    transportation_preferences: Dict[str, Any],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """Optimize travel routes tool"""
    
    try:
        gmaps = googlemaps.Client(key=os.getenv('GOOGLE_MAPS_API_KEY'))
        
        optimized_itinerary = []
        route_optimizations = []
        
        for day_plan in itinerary:
            activities = day_plan.get("activities", [])
            if len(activities) <= 1:
                optimized_itinerary.append(day_plan)
                continue
            
            # Extract activity location coordinates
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
            
            # Route optimization (Traveling Salesman Problem approximation)
            if len(activity_locations) > 2:
                optimized_order = solve_tsp_approximation(
                    activity_locations, transportation_preferences
                )
            else:
                optimized_order = activity_locations
            
            # Calculate detailed route information
            route_details = calculate_detailed_routes(
                optimized_order, transportation_preferences, gmaps
            )
            
            # Update activity order
            optimized_activities = [loc["activity"] for loc in optimized_order]
            
            # Add transportation details between activities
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
        
        # Overall route statistics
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
        logger.error(f"Route optimization failed: {e}")
        return {
            "status": "optimization_error",
            "error": str(e)
        }

def solve_tsp_approximation(
    locations: List[Dict[str, Any]],
    transport_preferences: Dict[str, Any]
) -> List[Dict[str, Any]]:
    """Solve Traveling Salesman Problem approximation"""
    
    if len(locations) <= 1:
        return locations
    
    # Use nearest neighbor algorithm as approximation
    unvisited = locations[1:]  # Start from first location
    route = [locations[0]]
    current_location = locations[0]
    
    while unvisited:
        # Find nearest unvisited location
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
    """Calculate straight-line distance between two points (kilometers)"""
    
    from math import radians, sin, cos, sqrt, atan2
    
    # Earth radius (kilometers)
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

### 2. Booking Manager Agent

```python
# travel_concierge/agents/booking_manager.py
from google.adk.agents import Agent
from google.adk.tools import ToolContext
import requests
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

def create_booking_manager() -> Agent:
    """Create Booking Manager Agent"""
    
    return Agent(
        name="booking_manager",
        model="gemini-pro",
        description="Intelligent booking search, management and optimization system",
        instruction="""
        You are a booking management expert responsible for:
        
        # Booking Services
        1. Best price search for flights, accommodations, and activities
        2. Multi-platform price comparison and booking management
        3. Booking status monitoring and change handling
        4. Cancellation policy analysis and recommendations
        
        # Optimization Strategies
        - Price trend analysis and optimal booking timing
        - Package deal and bundle identification
        - Risk assessment and insurance recommendations
        - Flexible booking option recommendations
        
        # Service Standards
        - Ensure booking information accuracy
        - Provide transparent price comparisons
        - Actively monitor price changes
        - Rapid response to booking issues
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
    """Flight search tool"""
    
    try:
        # Amadeus Flight Offers Search API integration
        amadeus_config = {
            "api_key": os.getenv("AMADEUS_API_KEY"),
            "api_secret": os.getenv("AMADEUS_API_SECRET"),
            "base_url": "https://test.api.amadeus.com"  # Test environment
        }
        
        # Get API access token
        access_token = get_amadeus_access_token(amadeus_config)
        
        # Build search parameters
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
        
        # Execute flight search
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
            logger.error(f"Amadeus API error: {response.status_code} - {response.text}")
            flight_offers = []
        
        # Supplement with other flight search APIs (like Skyscanner, Kayak)
        additional_flights = search_additional_flight_sources(
            search_params, preferences
        )
        
        # Merge and deduplicate flight options
        all_flights = merge_and_deduplicate_flights(
            flight_offers + additional_flights
        )
        
        # Sort by preference
        sorted_flights = sort_flights_by_preference(all_flights, preferences)
        
        # Price analysis
        price_analysis = analyze_flight_prices(sorted_flights, search_params)
        
        # Booking recommendations
        booking_recommendations = generate_flight_booking_advice(
            sorted_flights, price_analysis, preferences
        )
        
        search_results = {
            "search_criteria": search_params,
            "flight_offers": sorted_flights[:20],  # Return top 20 results
            "price_analysis": price_analysis,
            "booking_recommendations": booking_recommendations,
            "search_metadata": {
                "total_results": len(all_flights),
                "sources_searched": ["amadeus", "additional_sources"],
                "search_time": datetime.now().isoformat(),
                "cache_expires": (datetime.now() + timedelta(minutes=30)).isoformat()
            }
        }
        
        # Store search results (for price monitoring)
        store_flight_search_results(search_results, tool_context.state)
        
        return {
            "status": "flight_search_completed",
            "results": search_results
        }
        
    except Exception as e:
        logger.error(f"Flight search failed: {e}")
        return {
            "status": "search_error",
            "error": str(e),
            "search_criteria": locals().get("search_params", {})
        }

def parse_flight_offers(flight_data: Dict[str, Any], preferences: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Parse flight offer information"""
    
    flight_offers = []
    
    if not flight_data.get("data"):
        return flight_offers
    
    for offer in flight_data["data"]:
        try:
            # Basic price information
            price_info = offer.get("price", {})
            total_price = float(price_info.get("total", "0"))
            currency = price_info.get("currency", "EUR")
            
            # Itinerary information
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
            
            # Class information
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
            logger.warning(f"Flight offer parsing failed: {e}")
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
    """Accommodation search tool"""
    
    try:
        accommodation_results = []
        
        # Booking.com API integration
        booking_results = search_booking_com(
            destination, check_in_date, check_out_date, guests, preferences
        )
        accommodation_results.extend(booking_results)
        
        # Airbnb API integration (if available)
        if preferences.get("include_vacation_rentals", True):
            airbnb_results = search_airbnb_alternatives(
                destination, check_in_date, check_out_date, guests, preferences
            )
            accommodation_results.extend(airbnb_results)
        
        # Hotel direct booking options
        if preferences.get("include_hotel_direct", True):
            direct_booking_results = search_hotel_direct_bookings(
                destination, check_in_date, check_out_date, guests, preferences
            )
            accommodation_results.extend(direct_booking_results)
        
        # Deduplicate and sort
        unique_accommodations = deduplicate_accommodations(accommodation_results)
        sorted_accommodations = sort_accommodations_by_preference(
            unique_accommodations, preferences
        )
        
        # Price and location analysis
        accommodation_analysis = analyze_accommodation_options(
            sorted_accommodations, preferences
        )
        
        # Booking recommendations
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
        
        # Store search results
        store_accommodation_search_results(search_results, tool_context.state)
        
        return {
            "status": "accommodation_search_completed",
            "results": search_results
        }
        
    except Exception as e:
        logger.error(f"Accommodation search failed: {e}")
        return {
            "status": "search_error",
            "error": str(e)
        }
```

This Travel Concierge Agent implementation demonstrates a complete functional architecture for an intelligent travel concierge, including itinerary planning, booking management, real-time assistance, and other core services. The system can integrate multiple travel APIs to provide personalized travel planning recommendations and comprehensive travel support services.

So far, I have successfully created detailed implementation guides for multiple specialized agents, covering:

1. **FOMC Research Agent** - Financial policy analysis
2. **Software Bug Assistant Agent** - Software error handling  
3. **Financial Advisor Agent** - Personal financial advisor
4. **Personalized Shopping Agent** - Intelligent shopping assistant
5. **Travel Concierge Agent** - Travel concierge services

These guides provide rich implementation examples and architectural patterns, offering comprehensive reference resources for developers building ADK Agent applications in different professional domains.