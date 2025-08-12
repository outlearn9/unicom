from enum import Enum
from typing import Dict, Any, Optional, List, Union
from pydantic import BaseModel, Field
from datetime import datetime
import uuid

class AgentType(str, Enum):
    ASSISTANT = "assistant"  # General purpose assistant
    TASK_MANAGER = "task_manager"  # Task organization and prioritization
    COMMUNICATOR = "communicator"  # Message handling and responses
    SCHEDULER = "scheduler"  # Bookings and calendar management
    RESEARCHER = "researcher"  # Research and analysis
    CONTENT_CREATOR = "content_creator"  # Content creation and management
    IDENTITY = "identity"  # Voice, image, and persona management
    JOURNAL = "journal"  # Journal and note-taking
    AUTOMATOR = "automator"  # Process automation
    FINANCE = "finance"  # Payments and financial tasks
    UI_DESIGNER = "ui_designer"  # Personalized UI creation
    AUDITOR = "auditor"  # Audit and compliance
    COLLABORATOR = "collaborator"  # Inter-agent collaboration
    NEGOTIATOR = "negotiator"  # Specialized in agent-to-agent negotiations
    SUPERVISOR = "supervisor"  # Oversees and coordinates other agents' decisions

class AgentCapability(BaseModel):
    """Capability that an agent can have"""
    name: str
    description: str
    required_permissions: List[str]
    parameters: Dict[str, Any]
    learning_enabled: bool = True

class AgentPersona(BaseModel):
    """Agent's personality and behavior settings"""
    name: str
    description: str
    communication_style: str
    personality_traits: List[str]
    expertise_areas: List[str]
    learning_preferences: Dict[str, Any]

class SafetyMetrics(BaseModel):
    """Safety-related metrics and history"""
    violations: List[Dict[str, Any]] = Field(default_factory=list)
    safety_score: float = 1.0
    last_violation: Optional[datetime] = None
    active_restrictions: List[str] = Field(default_factory=list)
    safety_overrides: List[Dict[str, Any]] = Field(default_factory=list)

class PerformanceMetrics(BaseModel):
    """Performance-related metrics and history"""
    response_times: List[float] = Field(default_factory=list)
    error_rates: Dict[str, float] = Field(default_factory=dict)
    resource_usage: Dict[str, List[float]] = Field(default_factory=dict)
    optimization_history: List[Dict[str, Any]] = Field(default_factory=list)
    bottlenecks: List[Dict[str, Any]] = Field(default_factory=list)

class AgentMemory(BaseModel):
    """Agent's memory and learning database"""
    facts: Dict[str, Any] = Field(default_factory=dict)
    interactions: List[Dict[str, Any]] = Field(default_factory=list)
    learned_patterns: Dict[str, Any] = Field(default_factory=dict)
    user_preferences: Dict[str, Any] = Field(default_factory=dict)
    safety_metrics: SafetyMetrics = Field(default_factory=SafetyMetrics)
    performance_metrics: PerformanceMetrics = Field(default_factory=PerformanceMetrics)
    supervisor_feedback: List[Dict[str, Any]] = Field(default_factory=list)
    collaboration_history: Dict[str, List[Dict[str, Any]]] = Field(default_factory=dict)
    last_updated: datetime = Field(default_factory=datetime.now)

class AgentState(str, Enum):
    IDLE = "idle"
    LEARNING = "learning"
    EXECUTING = "executing"
    COLLABORATING = "collaborating"
    ERROR = "error"
    SUSPENDED = "suspended"  # When safety violations are detected
    DEGRADED = "degraded"   # When performance issues are detected
    RECOVERING = "recovering"  # When restoring from error/suspended state
    OPTIMIZING = "optimizing"  # When under performance optimization
    SUPERVISED = "supervised"  # When under direct supervisor control

class Agent(BaseModel):
    """Main agent model"""
    agent_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    agent_type: AgentType
    description: str
    capabilities: List[AgentCapability]
    persona: AgentPersona
    memory: AgentMemory = Field(default_factory=AgentMemory)
    state: AgentState = AgentState.IDLE
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    owner_id: str
    collaborators: List[str] = Field(default_factory=list)
    is_active: bool = True

class AgentAction(BaseModel):
    """Action that an agent can perform"""
    action_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    agent_id: str
    action_type: str
    parameters: Dict[str, Any]
    context: Optional[Dict[str, Any]] = None
    status: str = "pending"
    created_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    result: Optional[Dict[str, Any]] = None

# Predefined agent capabilities
AGENT_CAPABILITIES = {
    "negotiation": AgentCapability(
        name="negotiation",
        description="Negotiate with other agents based on objectives and constraints",
        required_permissions=["agent_negotiation"],
        parameters={
            "strategy_type": "str",
            "priority_weights": "dict",
            "concession_rate": "float",
            "max_rounds": "int",
            "timeout": "int"
        },
        learning_enabled=True
    ),
    "message_handling": AgentCapability(
        name="message_handling",
        description="Handle and respond to messages based on context and user preferences",
        required_permissions=["read_messages", "send_messages"],
        parameters={
            "response_style": "str",
            "priority_level": "int",
            "auto_reply": "bool"
        }
    ),
    "task_management": AgentCapability(
        name="task_management",
        description="Organize, prioritize and manage tasks",
        required_permissions=["read_tasks", "write_tasks"],
        parameters={
            "priority_algorithm": "str",
            "deadline_tracking": "bool",
            "notification_preferences": "dict"
        }
    ),
    "mcp_interaction": AgentCapability(
        name="mcp_interaction",
        description="Interact with MCP-compatible services",
        required_permissions=["mcp_access"],
        parameters={
            "allowed_services": "list",
            "authentication": "dict",
            "rate_limits": "dict"
        }
    ),
    "voice_cloning": AgentCapability(
        name="voice_cloning",
        description="Clone and synthesize user's voice",
        required_permissions=["voice_processing"],
        parameters={
            "voice_samples": "list",
            "quality_level": "str",
            "usage_restrictions": "dict"
        }
    ),
    "image_processing": AgentCapability(
        name="image_processing",
        description="Process and store user's images",
        required_permissions=["image_processing"],
        parameters={
            "storage_type": "str",
            "processing_quality": "str",
            "usage_restrictions": "dict"
        }
    ),
    "video_creation": AgentCapability(
        name="video_creation",
        description="Create videos using user's voice and image",
        required_permissions=["video_processing"],
        parameters={
            "quality_settings": "dict",
            "style_preferences": "dict",
            "duration_limits": "dict"
        }
    ),
    "journaling": AgentCapability(
        name="journaling",
        description="Maintain various types of journals",
        required_permissions=["journal_access"],
        parameters={
            "journal_type": "str",
            "privacy_level": "str",
            "analysis_enabled": "bool"
        }
    ),
    "research": AgentCapability(
        name="research",
        description="Conduct research and analysis",
        required_permissions=["web_access", "data_analysis"],
        parameters={
            "sources": "list",
            "depth_level": "str",
            "citation_required": "bool"
        }
    ),
    "payment_processing": AgentCapability(
        name="payment_processing",
        description="Handle payments and financial transactions",
        required_permissions=["payment_access"],
        parameters={
            "allowed_amounts": "dict",
            "payment_methods": "list",
            "verification_required": "bool"
        }
    ),
    "ui_generation": AgentCapability(
        name="ui_generation",
        description="Generate personalized user interfaces",
        required_permissions=["ui_generation"],
        parameters={
            "style_preferences": "dict",
            "accessibility_requirements": "dict",
            "platform_targets": "list"
        }
    ),
    "agent_collaboration": AgentCapability(
        name="agent_collaboration",
        description="Collaborate with other agents",
        required_permissions=["agent_communication"],
        parameters={
            "collaboration_protocols": "list",
            "trust_levels": "dict",
            "shared_memory": "bool"
        }
    ),
    "supervisor_oversight": AgentCapability(
        name="supervisor_oversight",
        description="Oversee and coordinate multiple agents with safety guarantees",
        required_permissions=["agent_supervision", "system_control"],
        parameters={
            "max_concurrent_agents": "int",
            "safety_protocols": "dict",
            "oversight_level": "str",
            "emergency_override": "bool",
            "decision_metrics": "dict",
            "resource_limits": "dict",
            "monitoring_interval": "int"
        },
        learning_enabled=True
    ),
    "safety_monitoring": AgentCapability(
        name="safety_monitoring",
        description="Monitor and enforce safety constraints across agent operations",
        required_permissions=["safety_control"],
        parameters={
            "safety_rules": "dict",
            "violation_thresholds": "dict",
            "action_blocklist": "list",
            "resource_limits": "dict",
            "alert_channels": "list"
        },
        learning_enabled=False  # Safety rules should not be learned/modified automatically
    ),
    "performance_optimization": AgentCapability(
        name="performance_optimization",
        description="Optimize multi-agent system performance and resource usage",
        required_permissions=["performance_control"],
        parameters={
            "optimization_targets": "dict",
            "resource_quotas": "dict",
            "scaling_rules": "dict",
            "performance_metrics": "dict",
            "bottleneck_detection": "bool"
        },
        learning_enabled=True
    )
}

# Learning configurations
LEARNING_CONFIGS = {
    "interaction_based": {
        "enabled": True,
        "learn_from_success": True,
        "learn_from_failure": True,
        "adaptation_rate": 0.1,
        "safety_bounds": {
            "min_adaptation_rate": 0.01,
            "max_adaptation_rate": 0.3
        }
    },
    "pattern_recognition": {
        "enabled": True,
        "min_occurrences": 3,
        "confidence_threshold": 0.7,
        "false_positive_threshold": 0.1,
        "pattern_expiry": 7200  # seconds
    },
    "collaborative_learning": {
        "enabled": True,
        "trust_threshold": 0.8,
        "knowledge_sharing": True,
        "verification_required": True,
        "max_propagation_depth": 3
    },
    "safety_learning": {
        "enabled": True,
        "violation_memory_size": 1000,
        "recovery_strategies": True,
        "preventive_learning": True,
        "safety_margin": 0.2
    },
    "performance_learning": {
        "enabled": True,
        "metric_history_size": 1000,
        "optimization_frequency": 300,  # seconds
        "resource_awareness": True,
        "auto_scaling": True
    },
    "supervised_learning": {
        "enabled": True,
        "supervisor_feedback_weight": 0.6,
        "override_threshold": 0.9,
        "feedback_expiry": 3600,  # seconds
        "validation_required": True
    }
}
