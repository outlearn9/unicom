from typing import Dict, Any, List
from datetime import datetime
from ....core.agent_builder import AgentBuilder

class AgentTemplates:
    """Example agent templates for common use cases"""
    
    @staticmethod
    async def create_email_assistant(agent_builder: AgentBuilder, user_id: str):
        """Create an email management assistant"""
        description = """
        Help me manage my emails by:
        1. Categorizing incoming emails by priority
        2. Drafting responses based on my writing style
        3. Following up on unanswered important emails
        4. Scheduling meetings from email requests
        5. Creating task reminders from action items
        Use my previous email history to learn my communication style
        """
        return await agent_builder.create_workflow_from_description(
            description=description,
            user_id=user_id
        )
    
    @staticmethod
    async def create_content_creator(agent_builder: AgentBuilder, user_id: str):
        """Create a content creation assistant"""
        description = """
        Help me create content by:
        1. Generating blog post ideas based on my interests
        2. Creating outlines for articles
        3. Writing drafts in my style
        4. Adding relevant images using DALL-E
        5. Creating social media posts from the content
        6. Making videos using my voice and image
        Learn from my existing content and writing style
        """
        return await agent_builder.create_workflow_from_description(
            description=description,
            user_id=user_id
        )
    
    @staticmethod
    async def create_research_assistant(agent_builder: AgentBuilder, user_id: str):
        """Create a research assistant"""
        description = """
        Help me with research by:
        1. Gathering information from multiple sources
        2. Fact-checking and validating information
        3. Creating summaries and key points
        4. Generating visual data representations
        5. Maintaining a research journal
        6. Suggesting related topics to explore
        Learn from my research interests and previous work
        """
        return await agent_builder.create_workflow_from_description(
            description=description,
            user_id=user_id
        )
    
    @staticmethod
    async def create_personal_assistant(agent_builder: AgentBuilder, user_id: str):
        """Create a personal assistant"""
        description = """
        Help me manage my daily life by:
        1. Maintaining my calendar and schedule
        2. Making reservations and bookings
        3. Managing my task list and reminders
        4. Tracking expenses and budgets
        5. Monitoring important deadlines
        6. Providing daily briefings
        Learn my preferences and habits over time
        """
        return await agent_builder.create_workflow_from_description(
            description=description,
            user_id=user_id
        )
    
    @staticmethod
    async def create_coding_assistant(agent_builder: AgentBuilder, user_id: str):
        """Create a coding assistant"""
        description = """
        Help me with coding tasks by:
        1. Reviewing code for best practices
        2. Suggesting optimizations
        3. Writing unit tests
        4. Documenting code
        5. Managing git operations
        6. Debugging issues
        Learn from my coding style and preferences
        """
        return await agent_builder.create_workflow_from_description(
            description=description,
            user_id=user_id
        )
    
    @staticmethod
    async def create_meeting_assistant(agent_builder: AgentBuilder, user_id: str):
        """Create a meeting assistant"""
        description = """
        Help me with meetings by:
        1. Taking and summarizing notes
        2. Creating action items and tasks
        3. Sending follow-up emails
        4. Recording and transcribing meetings
        5. Generating meeting minutes
        6. Scheduling follow-ups
        Learn from meeting patterns and participant interactions
        """
        return await agent_builder.create_workflow_from_description(
            description=description,
            user_id=user_id
        )
    
    @staticmethod
    async def create_social_media_manager(agent_builder: AgentBuilder, user_id: str):
        """Create a social media management assistant"""
        description = """
        Help me manage social media by:
        1. Creating and scheduling posts
        2. Generating images and videos
        3. Engaging with followers
        4. Analyzing performance metrics
        5. Suggesting trending topics
        6. Managing multiple platforms
        Use my voice and style for content creation
        """
        return await agent_builder.create_workflow_from_description(
            description=description,
            user_id=user_id
        )
    
    @staticmethod
    async def create_learning_assistant(agent_builder: AgentBuilder, user_id: str):
        """Create a learning assistant"""
        description = """
        Help me learn new subjects by:
        1. Creating study plans
        2. Generating practice questions
        3. Providing explanations
        4. Creating flashcards
        5. Tracking progress
        6. Suggesting additional resources
        Adapt to my learning style and pace
        """
        return await agent_builder.create_workflow_from_description(
            description=description,
            user_id=user_id
        )
