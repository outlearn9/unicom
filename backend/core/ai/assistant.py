from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum
from pydantic import BaseModel
import openai
from langchain.chat_models import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.memory import ConversationBufferMemory


class AssistantMode(str, Enum):
    """Different modes for the AI Assistant"""
    SUMMARIZE = "summarize"  # Quick summaries of content
    ANALYZE = "analyze"      # Deep analysis of content
    PLAN = "plan"           # Task and timeline planning
    ASSIST = "assist"       # General assistance and Q&A
    ORGANIZE = "organize"   # Organization and categorization


class AssistantRequest(BaseModel):
    """Request model for AI Assistant"""
    mode: AssistantMode
    content: str
    context: Optional[Dict[str, Any]] = None
    user_id: Optional[str] = None


class TaskItem(BaseModel):
    """Model for a task item"""
    description: str
    deadline: Optional[datetime]
    category: str  # 'personal' or 'professional'
    priority: int  # 1-5
    source: Optional[str]  # where this task was derived from


class DailySummary(BaseModel):
    """Model for daily summary"""
    date: datetime
    action_items: List[TaskItem]
    key_points: List[str]
    upcoming_deadlines: List[TaskItem]


class UniversalAssistant:
    """Universal AI Assistant that can be called from anywhere in the app"""

    def __init__(self, openai_api_key: str):
        self.llm = ChatOpenAI(
            model_name="gpt-4",
            temperature=0.7,
            api_key=openai_api_key
        )
        self.memory = ConversationBufferMemory()
        self._initialize_prompts()

    def _initialize_prompts(self):
        """Initialize various prompts for different modes"""
        self.summarize_prompt = PromptTemplate(
            input_variables=["content"],
            template="""
            Provide a concise summary of the following content, highlighting the most important points:
            
            {content}
            
            Summary:
            """
        )

        self.analyze_prompt = PromptTemplate(
            input_variables=["content"],
            template="""
            Analyze the following content and provide:
            1. Key insights
            2. Action items with suggested deadlines
            3. Important decisions or conclusions
            4. Follow-up items
            
            Content:
            {content}
            """
        )

        self.plan_prompt = PromptTemplate(
            input_variables=["content", "context"],
            template="""
            Review the following tasks and context:
            
            Tasks:
            {content}
            
            Context:
            {context}
            
            Create a structured plan with:
            1. Prioritized task list with deadlines
            2. Dependencies between tasks
            3. Suggested timeline
            4. Resource requirements
            """
        )

        self.categorize_prompt = PromptTemplate(
            input_variables=["content"],
            template="""
            Analyze the following items and categorize them into Personal and Professional categories.
            For each item, provide:
            1. Category (Personal/Professional)
            2. Priority (1-5)
            3. Suggested deadline
            4. Any dependencies
            
            Items:
            {content}
            """
        )

    async def process_request(self, request: AssistantRequest) -> Any:
        """Process an assistant request based on the mode"""
        if request.mode == AssistantMode.SUMMARIZE:
            return await self._handle_summarize(request)
        elif request.mode == AssistantMode.ANALYZE:
            return await self._handle_analyze(request)
        elif request.mode == AssistantMode.PLAN:
            return await self._handle_plan(request)
        elif request.mode == AssistantMode.ORGANIZE:
            return await self._handle_organize(request)
        elif request.mode == AssistantMode.ASSIST:
            return await self._handle_assist(request)
        
        raise ValueError(f"Unsupported mode: {request.mode}")

    async def _handle_summarize(self, request: AssistantRequest) -> str:
        """Handle summarization requests"""
        response = await openai.ChatCompletion.acreate(
            model="gpt-4",
            messages=[
                {"role": "system", "content": self.summarize_prompt.format(content=request.content)},
                {"role": "user", "content": "Please provide the summary."}
            ]
        )
        return response.choices[0].message.content

    async def _handle_analyze(self, request: AssistantRequest) -> Dict[str, Any]:
        """Handle analysis requests"""
        response = await openai.ChatCompletion.acreate(
            model="gpt-4",
            messages=[
                {"role": "system", "content": self.analyze_prompt.format(content=request.content)},
                {"role": "user", "content": "Please provide the analysis."}
            ]
        )
        return self._parse_analysis_response(response.choices[0].message.content)

    async def _handle_plan(self, request: AssistantRequest) -> List[TaskItem]:
        """Handle planning requests"""
        response = await openai.ChatCompletion.acreate(
            model="gpt-4",
            messages=[
                {"role": "system", "content": self.plan_prompt.format(
                    content=request.content,
                    context=request.context or {}
                )},
                {"role": "user", "content": "Please provide the plan."}
            ]
        )
        return self._parse_tasks_response(response.choices[0].message.content)

    async def _handle_organize(self, request: AssistantRequest) -> Dict[str, List[TaskItem]]:
        """Handle organization/categorization requests"""
        response = await openai.ChatCompletion.acreate(
            model="gpt-4",
            messages=[
                {"role": "system", "content": self.categorize_prompt.format(content=request.content)},
                {"role": "user", "content": "Please categorize the items."}
            ]
        )
        return self._parse_categories_response(response.choices[0].message.content)

    async def _handle_assist(self, request: AssistantRequest) -> str:
        """Handle general assistance requests"""
        response = await openai.ChatCompletion.acreate(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are a helpful AI assistant. Help the user with their request."},
                {"role": "user", "content": request.content}
            ]
        )
        return response.choices[0].message.content

    async def get_daily_summary(self, user_id: str, date: datetime) -> DailySummary:
        """Generate a daily summary for the user"""
        # TODO: Fetch user's data for the day from various sources
        # For now, returning a placeholder
        return DailySummary(
            date=date,
            action_items=[],
            key_points=[],
            upcoming_deadlines=[]
        )

    def _parse_analysis_response(self, response: str) -> Dict[str, Any]:
        """Parse the analysis response into structured data"""
        # TODO: Implement proper parsing
        return {
            "insights": [],
            "action_items": [],
            "decisions": [],
            "follow_ups": []
        }

    def _parse_tasks_response(self, response: str) -> List[TaskItem]:
        """Parse the tasks response into structured data"""
        # TODO: Implement proper parsing
        return []

    def _parse_categories_response(self, response: str) -> Dict[str, List[TaskItem]]:
        """Parse the categories response into structured data"""
        # TODO: Implement proper parsing
        return {
            "personal": [],
            "professional": []
        }
