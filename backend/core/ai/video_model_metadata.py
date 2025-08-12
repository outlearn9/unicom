from dataclasses import dataclass
from typing import Dict, List, Optional, Any
from enum import Enum

class VideoModelCapability(Enum):
    CHARACTER_GENERATION = "character_generation"
    MOTION_CONTROL = "motion_control"
    VIDEO_EXTENSION = "video_extension"
    REAL_TIME_RENDERING = "real_time_rendering"
    HIGH_RESOLUTION = "high_resolution"
    EXPRESSION_CONTROL = "expression_control"
    CAMERA_CONTROL = "camera_control"
    STYLE_TRANSFER = "style_transfer"

@dataclass
class VideoModelMetadata:
    """Metadata for video generation models"""
    
    model_id: str
    name: str
    version: str
    capabilities: List[VideoModelCapability]
    resolution_range: Dict[str, int]  # min/max width/height
    performance_metrics: Dict[str, float]  # FPS, VRAM usage etc
    quality_scores: Dict[str, float]  # Different quality aspect scores
    resource_requirements: Dict[str, Any]
    
    def supports_capability(self, capability: VideoModelCapability) -> bool:
        return capability in self.capabilities
        
    def get_quality_score(self, aspect: str) -> float:
        return self.quality_scores.get(aspect, 0.0)
        
    def meets_resource_requirements(self, available_resources: Dict[str, Any]) -> bool:
        for resource, required in self.resource_requirements.items():
            if resource not in available_resources:
                return False
            if available_resources[resource] < required:
                return False
        return True

# Define metadata for supported models
MOCHI_1_METADATA = VideoModelMetadata(
    model_id="mochi_1",
    name="Mochi",
    version="1.0",
    capabilities=[
        VideoModelCapability.CHARACTER_GENERATION,
        VideoModelCapability.MOTION_CONTROL,
        VideoModelCapability.EXPRESSION_CONTROL
    ],
    resolution_range={
        "min_width": 512,
        "max_width": 1024,
        "min_height": 512,
        "max_height": 1024
    },
    performance_metrics={
        "fps": 15.0,
        "vram_usage_gb": 8.0,
        "avg_generation_time": 2.5
    },
    quality_scores={
        "visual_quality": 0.85,
        "motion_naturalness": 0.9,
        "character_fidelity": 0.88
    },
    resource_requirements={
        "vram_gb": 8,
        "cpu_cores": 4
    }
)

WAN_2_1_METADATA = VideoModelMetadata(
    model_id="wan_2_1",
    name="Wan",
    version="2.1",
    capabilities=[
        VideoModelCapability.VIDEO_EXTENSION,
        VideoModelCapability.STYLE_TRANSFER,
        VideoModelCapability.HIGH_RESOLUTION
    ],
    resolution_range={
        "min_width": 512,
        "max_width": 2048,
        "min_height": 512,
        "max_height": 2048
    },
    performance_metrics={
        "fps": 10.0,
        "vram_usage_gb": 12.0,
        "avg_generation_time": 3.5
    },
    quality_scores={
        "visual_quality": 0.92,
        "style_consistency": 0.95,
        "temporal_consistency": 0.88
    },
    resource_requirements={
        "vram_gb": 12,
        "cpu_cores": 6
    }
)

SKYREEL_V1_METADATA = VideoModelMetadata(
    model_id="skyreel_v1",
    name="SkyReel",
    version="1.0",
    capabilities=[
        VideoModelCapability.REAL_TIME_RENDERING,
        VideoModelCapability.CAMERA_CONTROL,
        VideoModelCapability.MOTION_CONTROL
    ],
    resolution_range={
        "min_width": 256,
        "max_width": 720,
        "min_height": 256,
        "max_height": 720
    },
    performance_metrics={
        "fps": 30.0,
        "vram_usage_gb": 4.0,
        "avg_generation_time": 1.0
    },
    quality_scores={
        "visual_quality": 0.75,
        "motion_naturalness": 0.85,
        "real_time_performance": 0.95
    },
    resource_requirements={
        "vram_gb": 4,
        "cpu_cores": 2
    }
)

# Registry of all supported models
VIDEO_MODELS = {
    "mochi_1": MOCHI_1_METADATA,
    "wan_2_1": WAN_2_1_METADATA, 
    "skyreel_v1": SKYREEL_V1_METADATA
}
