from typing import Dict, Any, List

# Module organization and dependencies
MODULE_STRUCTURE = {
    "core": {
        "name": "Core Agent Framework",
        "modules": [
            "agent_types",
            "agent_builder",
            "service_registry"
        ],
        "dependencies": []
    },
    "ai": {
        "name": "AI and Learning",
        "modules": [
            "llm_manager",
            "model_cache",
            "model_optimizer",
            "model_selection",
            "negotiation",
            "supervisor",
            "user_behavior"
        ],
        "dependencies": ["core"]
    },
    "safety": {
        "name": "Safety and Monitoring",
        "modules": [
            "safety_monitor",
            "performance_monitor",
            "resource_manager"
        ],
        "dependencies": ["core", "ai"]
    },
    "multimodal": {
        "name": "Multimodal Capabilities",
        "modules": [
            "voice_manager",
            "image_processor",
            "video_generator",
            "ui_generator"
        ],
        "dependencies": ["core", "safety"]
    },
    "integrations": {
        "name": "External Integrations",
        "modules": [
            "mcp_server",
            "browser_service",
            "email_service",
            "calendar_service"
        ],
        "dependencies": ["core", "safety"]
    }
}

# Capability dependencies
CAPABILITY_DEPENDENCIES = {
    "supervisor_oversight": ["safety_monitoring", "performance_optimization"],
    "negotiation": ["agent_collaboration", "safety_monitoring"],
    "voice_cloning": ["safety_monitoring"],
    "image_processing": ["safety_monitoring"],
    "video_creation": ["voice_cloning", "image_processing"],
    "payment_processing": ["safety_monitoring", "performance_optimization"]
}

# State transition rules
STATE_TRANSITIONS = {
    "IDLE": ["LEARNING", "EXECUTING", "SUPERVISED"],
    "LEARNING": ["IDLE", "EXECUTING", "SUSPENDED"],
    "EXECUTING": ["IDLE", "SUSPENDED", "DEGRADED", "SUPERVISED"],
    "COLLABORATING": ["EXECUTING", "SUSPENDED", "SUPERVISED"],
    "ERROR": ["RECOVERING", "SUSPENDED"],
    "SUSPENDED": ["RECOVERING", "SUPERVISED"],
    "DEGRADED": ["OPTIMIZING", "SUSPENDED", "RECOVERING"],
    "RECOVERING": ["IDLE", "SUPERVISED"],
    "OPTIMIZING": ["EXECUTING", "SUPERVISED"],
    "SUPERVISED": ["IDLE", "EXECUTING", "SUSPENDED"]
}

# Safety level requirements
SAFETY_REQUIREMENTS = {
    "payment_processing": "HIGH",
    "voice_cloning": "HIGH",
    "image_processing": "HIGH",
    "video_creation": "HIGH",
    "negotiation": "MEDIUM",
    "research": "MEDIUM",
    "message_handling": "LOW",
    "journaling": "LOW"
}

# Performance monitoring configurations
PERFORMANCE_CONFIGS = {
    "response_time_thresholds": {
        "critical": 0.5,    # seconds
        "warning": 1.0,     # seconds
        "degraded": 2.0     # seconds
    },
    "resource_thresholds": {
        "cpu_usage": 80,    # percent
        "memory_usage": 75, # percent
        "storage_usage": 90 # percent
    },
    "error_rate_thresholds": {
        "critical": 0.05,   # 5%
        "warning": 0.02,    # 2%
        "acceptable": 0.01  # 1%
    }
}

# Learning strategy configurations
LEARNING_STRATEGY = {
    "priority_order": [
        "safety_learning",
        "supervised_learning",
        "performance_learning",
        "collaborative_learning",
        "pattern_recognition",
        "interaction_based"
    ],
    "validation_requirements": {
        "safety_learning": "STRICT",
        "supervised_learning": "STRICT",
        "performance_learning": "MODERATE",
        "collaborative_learning": "MODERATE",
        "pattern_recognition": "FLEXIBLE",
        "interaction_based": "FLEXIBLE"
    }
}

# Resource allocation strategy
RESOURCE_STRATEGY = {
    "allocation_priority": {
        "safety_monitoring": 1,
        "supervisor_oversight": 2,
        "performance_optimization": 3,
        "multimodal_processing": 4,
        "general_processing": 5
    },
    "resource_quotas": {
        "safety_monitoring": {
            "cpu_percent": 20,
            "memory_percent": 15,
            "storage_percent": 10
        },
        "supervisor_oversight": {
            "cpu_percent": 15,
            "memory_percent": 15,
            "storage_percent": 10
        },
        "performance_optimization": {
            "cpu_percent": 10,
            "memory_percent": 10,
            "storage_percent": 5
        },
        "multimodal_processing": {
            "cpu_percent": 30,
            "memory_percent": 35,
            "storage_percent": 50
        },
        "general_processing": {
            "cpu_percent": 25,
            "memory_percent": 25,
            "storage_percent": 25
        }
    }
}
