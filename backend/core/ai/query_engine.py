from typing import List, Dict, Any, Optional
from datetime import datetime
import asyncio
import json
import aiohttp
from enum import Enum
from pydantic import BaseModel
import openai
from langchain.chat_models import ChatOpenAI
from langchain.tools import Tool
from langchain.agents import initialize_agent, AgentType
from .assistant import UniversalAssistant


class QueryType(str, Enum):
    """Types of general queries"""
    WEATHER = "weather"
    TRAVEL = "travel"
    CALENDAR = "calendar"
    FINANCE = "finance"
    NEWS = "news"
    GENERAL = "general"


class QueryContext(BaseModel):
    """Context for the query"""
    user_location: Optional[str] = None
    user_preferences: Optional[Dict[str, Any]] = None
    calendar_data: Optional[Dict[str, Any]] = None
    time_range: Optional[Dict[str, datetime]] = None


class GeneralQuery(BaseModel):
    """Model for general queries"""
    query: str
    context: Optional[QueryContext] = None


class QueryResponse(BaseModel):
    """Model for query responses"""
    answer: str
    data: Optional[Dict[str, Any]] = None
    sources: Optional[List[str]] = None
    suggestions: Optional[List[str]] = None


class SmartQueryEngine:
    """Engine for handling general-purpose queries"""

    def __init__(
        self,
        openai_api_key: str,
        weather_api_key: Optional[str] = None,
        news_api_key: Optional[str] = None,
        finance_api_key: Optional[str] = None
    ):
        self.openai_api_key = openai_api_key
        self.weather_api_key = weather_api_key
        self.news_api_key = news_api_key
        self.finance_api_key = finance_api_key
        
        self.llm = ChatOpenAI(
            model_name="gpt-4",
            temperature=0.7,
            api_key=openai_api_key
        )
        
        self._initialize_tools()

    def _initialize_tools(self):
        """Initialize various tools for the query engine"""
        self.tools = [
            Tool(
                name="Weather",
                func=self._get_weather,
                description="Get weather information for a location"
            ),
            Tool(
                name="Calendar",
                func=self._check_calendar,
                description="Check calendar availability and events"
            ),
            Tool(
                name="Travel",
                func=self._get_travel_info,
                description="Get travel-related information and suggestions"
            ),
            Tool(
                name="Finance",
                func=self._get_financial_data,
                description="Get financial information and market data"
            ),
            Tool(
                name="News",
                func=self._get_news,
                description="Get latest news and updates"
            )
        ]
        
        self.agent = initialize_agent(
            tools=self.tools,
            llm=self.llm,
            agent=AgentType.CONVERSATIONAL_REACT_DESCRIPTION,
            verbose=True
        )

    async def process_query(self, query: GeneralQuery) -> QueryResponse:
        """Process a general query and return relevant information"""
        query_type = self._classify_query(query.query)
        
        if query_type == QueryType.WEATHER:
            return await self._handle_weather_query(query)
        elif query_type == QueryType.TRAVEL:
            return await self._handle_travel_query(query)
        elif query_type == QueryType.CALENDAR:
            return await self._handle_calendar_query(query)
        elif query_type == QueryType.FINANCE:
            return await self._handle_finance_query(query)
        elif query_type == QueryType.NEWS:
            return await self._handle_news_query(query)
        
        # For general queries, use the agent
        return await self._handle_general_query(query)

    def _classify_query(self, query: str) -> QueryType:
        """Classify the type of query"""
        # Use GPT to classify query type
        response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "Classify this query into one of these categories: WEATHER, TRAVEL, CALENDAR, FINANCE, NEWS, GENERAL"},
                {"role": "user", "content": query}
            ]
        )
        return QueryType(response.choices[0].message.content.lower())

    async def _get_weather(self, location: str) -> Dict[str, Any]:
        """Get weather information for a location"""
        if not self.weather_api_key:
            return {"error": "Weather API key not configured"}
        
        async with aiohttp.ClientSession() as session:
            url = f"https://api.weatherapi.com/v1/forecast.json?key={self.weather_api_key}&q={location}"
            async with session.get(url) as response:
                return await response.json()

    async def _check_calendar(self, time_range: Dict[str, datetime]) -> List[Dict[str, Any]]:
        """Check calendar for available slots"""
        # TODO: Implement calendar integration
        return []

    async def _get_travel_info(self, query: str) -> Dict[str, Any]:
        """Get travel-related information"""
        # Use GPT to generate travel suggestions
        response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "Generate travel suggestions based on the query"},
                {"role": "user", "content": query}
            ]
        )
        return {
            "suggestions": response.choices[0].message.content,
            "destinations": [],  # TODO: Add real destinations data
            "timing": []  # TODO: Add timing suggestions
        }

    async def _get_financial_data(self, query: str) -> Dict[str, Any]:
        """Get financial information"""
        if not self.finance_api_key:
            return {"error": "Finance API key not configured"}
            
        # TODO: Implement financial data fetching
        return {}

    async def _get_news(self, query: str) -> List[Dict[str, Any]]:
        """Get relevant news articles"""
        if not self.news_api_key:
            return {"error": "News API key not configured"}
            
        # TODO: Implement news fetching
        return []

    async def _handle_weather_query(self, query: GeneralQuery) -> QueryResponse:
        """Handle weather-related queries"""
        location = query.context.user_location if query.context else "current_location"
        weather_data = await self._get_weather(location)
        
        response = await openai.ChatCompletion.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "Format this weather data into a natural response:"},
                {"role": "user", "content": str(weather_data)}
            ]
        )
        
        return QueryResponse(
            answer=response.choices[0].message.content,
            data=weather_data,
            sources=["WeatherAPI"]
        )

    async def _handle_travel_query(self, query: GeneralQuery) -> QueryResponse:
        """Handle travel-related queries"""
        # If calendar context is available, check for free time
        calendar_data = []
        if query.context and query.context.calendar_data:
            calendar_data = await self._check_calendar(query.context.calendar_data)
        
        # Get travel suggestions
        travel_info = await self._get_travel_info(query.query)
        
        return QueryResponse(
            answer=travel_info["suggestions"],
            data={
                "calendar": calendar_data,
                "travel_options": travel_info
            },
            suggestions=travel_info.get("destinations", [])
        )

    async def _handle_calendar_query(self, query: GeneralQuery) -> QueryResponse:
        """Handle calendar-related queries"""
        if not query.context or not query.context.calendar_data:
            return QueryResponse(
                answer="I need access to your calendar to help with this query.",
                suggestions=["Please connect your calendar"]
            )
            
        calendar_data = await self._check_calendar(query.context.calendar_data)
        
        response = await openai.ChatCompletion.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "Analyze this calendar data and answer the query:"},
                {"role": "user", "content": f"Query: {query.query}\nCalendar data: {calendar_data}"}
            ]
        )
        
        return QueryResponse(
            answer=response.choices[0].message.content,
            data={"calendar": calendar_data}
        )

    async def _handle_finance_query(self, query: GeneralQuery) -> QueryResponse:
        """Handle finance-related queries"""
        financial_data = await self._get_financial_data(query.query)
        
        response = await openai.ChatCompletion.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "Analyze this financial data and answer the query:"},
                {"role": "user", "content": f"Query: {query.query}\nData: {financial_data}"}
            ]
        )
        
        return QueryResponse(
            answer=response.choices[0].message.content,
            data=financial_data,
            sources=["Financial API"]
        )

    async def _handle_news_query(self, query: GeneralQuery) -> QueryResponse:
        """Handle news-related queries"""
        news_data = await self._get_news(query.query)
        
        response = await openai.ChatCompletion.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "Summarize these news articles in response to the query:"},
                {"role": "user", "content": f"Query: {query.query}\nArticles: {news_data}"}
            ]
        )
        
        return QueryResponse(
            answer=response.choices[0].message.content,
            data={"articles": news_data},
            sources=[article["source"] for article in news_data] if news_data else []
        )

    async def _handle_general_query(self, query: GeneralQuery) -> QueryResponse:
        """Handle general queries using the agent"""
        response = await self.agent.arun(input=query.query)
        
        return QueryResponse(
            answer=response,
            suggestions=[]  # TODO: Generate relevant suggestions
        )
