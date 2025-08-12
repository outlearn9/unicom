from enum import Enum
from typing import Dict, Any, List, Optional, Union
from pydantic import BaseModel, Field
from datetime import datetime
import uuid

class ModelVendor(str, Enum):
    """Model vendors/creators"""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    META = "meta"
    GOOGLE = "google"
    ALIBABA = "alibaba"
    STABILITY_AI = "stability_ai"
    MISTRAL = "mistral"
    MIDJOURNEY = "midjourney"
    COQUI = "coqui"
    CHATTERBOX = "chatterbox"
    F5 = "f5"
    GENMO = "genmo"
    SKYREELS = "skyreels"
    LTX = "ltx"
    HUNYUAN = "hunyuan"
    MAGI = "magi"

class ModelCategory(str, Enum):
    """Categories of AI models"""
    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"
    MULTIMODAL = "multimodal"
    CODE = "code"

class ModelLicense(str, Enum):
    """License types for models"""
    COMMERCIAL = "commercial"
    RESEARCH = "research"
    OPEN_SOURCE = "open_source"
    PROPRIETARY = "proprietary"

class InputType(BaseModel):
    """Input specification for a model"""
    type: str
    format: str
    max_length: Optional[int] = None
    supported_mime_types: List[str] = Field(default_factory=list)
    context_window: Optional[int] = None
    required_fields: List[str] = Field(default_factory=list)
    optional_fields: List[str] = Field(default_factory=list)

class OutputType(BaseModel):
    """Output specification for a model"""
    type: str
    format: str
    max_length: Optional[int] = None
    supported_mime_types: List[str] = Field(default_factory=list)
    quality_metrics: Dict[str, Any] = Field(default_factory=dict)

class ModelParameters(BaseModel):
    """Model parameters and configuration"""
    temperature: Optional[float] = None
    top_p: Optional[float] = None
    frequency_penalty: Optional[float] = None
    presence_penalty: Optional[float] = None
    max_tokens: Optional[int] = None
    stop_sequences: List[str] = Field(default_factory=list)
    custom_parameters: Dict[str, Any] = Field(default_factory=dict)

class PerformanceMetrics(BaseModel):
    """Performance metrics for the model"""
    average_latency: float
    p95_latency: float
    p99_latency: float
    throughput: float
    error_rate: float
    success_rate: float
    cold_start_latency: Optional[float] = None
    memory_usage: Dict[str, float] = Field(default_factory=dict)
    gpu_usage: Optional[Dict[str, float]] = None

class CostMetrics(BaseModel):
    """Cost-related metrics"""
    cost_per_1k_tokens: Optional[float] = None
    cost_per_image: Optional[float] = None
    cost_per_minute: Optional[float] = None
    cost_per_request: Optional[float] = None
    billing_dimensions: Dict[str, str] = Field(default_factory=dict)

class ModelMetadata(BaseModel):
    """Complete metadata for an AI model"""
    model_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    version: str
    vendor: ModelVendor
    category: ModelCategory
    description: str
    release_date: datetime
    license: ModelLicense
    input_spec: InputType
    output_spec: OutputType
    default_parameters: ModelParameters
    performance_metrics: PerformanceMetrics
    cost_metrics: Optional[CostMetrics] = None
    capabilities: List[str] = Field(default_factory=list)
    limitations: List[str] = Field(default_factory=list)
    best_practices: List[str] = Field(default_factory=list)
    examples: List[Dict[str, Any]] = Field(default_factory=list)
    last_updated: datetime = Field(default_factory=datetime.now)
    status: str = "active"

# Comprehensive model metadata registry
MODEL_METADATA = {
    # Latest Image Generation Models - August 2025
    "qwen-image": ModelMetadata(
        model_id="qwen-image",
        name="Qwen-Image",
        version="1.0",
        vendor=ModelVendor.ALIBABA,
        category=ModelCategory.IMAGE,
        description="State-of-the-art image generation model excelling in text rendering, editing, and multilingual support",
        release_date=datetime(2025, 7, 1),
        license=ModelLicense.OPEN_SOURCE,
        input_spec=InputType(
            type="multimodal",
            format="json",
            supported_mime_types=["text/plain", "image/png", "image/jpeg"],
            required_fields=["prompt"],
            optional_fields=["language", "style", "text_guidance"]
        ),
        output_spec=OutputType(
            type="image",
            format="png",
            supported_mime_types=["image/png", "image/jpeg"],
            quality_metrics={
                "text_rendering": 0.98,
                "editing_precision": 0.95,
                "multilingual_accuracy": 0.96,
                "image_quality": 0.92,
                "style_fidelity": 0.94
            }
        ),
        default_parameters=ModelParameters(
            custom_parameters={
                "quality": "premium",
                "size": "1024x1024",
                "style": "natural",
                "language": "auto",
                "text_emphasis": 1.2
            }
        ),
        performance_metrics=PerformanceMetrics(
            average_latency=2.8,
            p95_latency=4.0,
            p99_latency=5.2,
            throughput=12.0,
            error_rate=0.01,
            success_rate=0.99,
            memory_usage={"ram": 16.0, "vram": 24.0},
            gpu_usage={"utilization": 0.80, "memory_used": 20.0}
        ),
        cost_metrics=CostMetrics(
            cost_per_1k_tokens=0.01,
            cost_per_image=0.01,
            billing_dimensions={
                "input": "tokens",
                "output": "tokens",
                "images": "count"
            }
        ),
        capabilities=[
            "image understanding",
            "detailed image description",
            "object detection",
            "text extraction from images",
            "visual question answering"
        ],
        limitations=[
            "Cannot process videos",
            "Limited to static images",
            "May struggle with complex diagrams",
            "4096 token output limit"
        ]
    ),
    
    "dall-e-3": ModelMetadata(
        name="DALL-E 3",
        version="1.0",
        vendor=ModelVendor.OPENAI,
        category=ModelCategory.IMAGE,
        description="Advanced image generation model capable of creating highly detailed and accurate images from text descriptions",
        release_date=datetime(2023, 10, 3),
        license=ModelLicense.COMMERCIAL,
        input_spec=InputType(
            type="text",
            format="string",
            max_length=4000,
            required_fields=["prompt"],
            optional_fields=["size", "quality", "style"]
        ),
        output_spec=OutputType(
            type="image",
            format="binary",
            supported_mime_types=["image/png", "image/jpeg"],
            quality_metrics={
                "resolution": "1024x1024",
                "fidelity": 0.95,
                "style_accuracy": 0.93
            }
        ),
        default_parameters=ModelParameters(
            custom_parameters={
                "quality": "standard",
                "size": "1024x1024",
                "style": "natural"
            }
        ),
        performance_metrics=PerformanceMetrics(
            average_latency=5.0,
            p95_latency=7.5,
            p99_latency=10.0,
            throughput=4.0,
            error_rate=0.02,
            success_rate=0.98,
            memory_usage={"ram": 32.0, "vram": 48.0}
        ),
        cost_metrics=CostMetrics(
            cost_per_image=0.04,
            billing_dimensions={
                "unit": "image",
                "size_multiplier": "yes"
            }
        ),
        capabilities=[
            "photorealistic image generation",
            "artistic style transfer",
            "multiple styles",
            "high resolution output",
            "accurate text rendering",
            "complex scene composition"
        ],
        limitations=[
            "Cannot edit existing images",
            "Limited animation capability",
            "May struggle with specific brand logos",
            "Limited to square aspect ratios"
        ]
    ),
    
    "qwen-vl": ModelMetadata(
        name="Qwen-VL",
        version="1.0",
        vendor=ModelVendor.ALIBABA,
        category=ModelCategory.MULTIMODAL,
        description="Advanced vision-language model for image understanding and generation",
        release_date=datetime(2023, 9, 1),
        license=ModelLicense.OPEN_SOURCE,
        input_spec=InputType(
            type="multimodal",
            format="json",
            supported_mime_types=["image/png", "image/jpeg", "text/plain"],
            context_window=8192,
            required_fields=["input_text", "input_image"]
        ),
        output_spec=OutputType(
            type="multimodal",
            format="json",
            supported_mime_types=["image/png", "text/plain"],
            quality_metrics={
                "image_quality": 0.92,
                "text_accuracy": 0.90,
                "cross_modal_coherence": 0.88
            }
        ),
        default_parameters=ModelParameters(
            temperature=0.8,
            top_p=0.95,
            max_tokens=2048,
            custom_parameters={
                "image_size": "1024x1024",
                "generation_quality": "high"
            }
        ),
        performance_metrics=PerformanceMetrics(
            average_latency=3.0,
            p95_latency=4.5,
            p99_latency=6.0,
            throughput=8.0,
            error_rate=0.03,
            success_rate=0.97,
            memory_usage={"ram": 24.0, "vram": 32.0},
            gpu_usage={"utilization": 0.85, "memory_used": 28.0}
        ),
        capabilities=[
            "image understanding",
            "image generation",
            "text-to-image generation",
            "image editing",
            "style transfer",
            "visual question answering",
            "image captioning"
        ],
        limitations=[
            "Requires significant GPU memory",
            "May have inconsistencies in complex scenes",
            "Limited animation support"
        ]
    ),
    
    "xtts-v2": ModelMetadata(
        name="XTTS-v2",
        version="2.0",
        vendor=ModelVendor.COQUI,
        category=ModelCategory.AUDIO,
        description="Advanced multilingual voice cloning model with short sample capabilities",
        release_date=datetime(2024, 6, 15),
        license=ModelLicense.OPEN_SOURCE,
        input_spec=InputType(
            type="multimodal",
            format="json",
            supported_mime_types=["audio/wav", "audio/mp3", "text/plain"],
            required_fields=["reference_audio", "text_to_speak"],
            optional_fields=["language", "speaker_id", "emotion"]
        ),
        output_spec=OutputType(
            type="audio",
            format="wav",
            supported_mime_types=["audio/wav"],
            quality_metrics={
                "naturalness": 0.92,
                "speaker_similarity": 0.90,
                "pronunciation": 0.93,
                "emotional_accuracy": 0.88
            }
        ),
        default_parameters=ModelParameters(
            custom_parameters={
                "sample_rate": 24000,
                "min_reference_length": 3,  # seconds
                "language_support": ["en", "es", "fr", "de", "it", "pt", "pl", "tr", "ru", "nl", "cs", "ar", "zh"],
                "emotion_strength": 0.8
            }
        ),
        performance_metrics=PerformanceMetrics(
            average_latency=1.2,
            p95_latency=1.8,
            p99_latency=2.5,
            throughput=15.0,
            error_rate=0.02,
            success_rate=0.98,
            memory_usage={"ram": 8.0, "vram": 12.0},
            gpu_usage={"utilization": 0.75, "memory_used": 10.0}
        ),
        capabilities=[
            "multilingual_voice_cloning",
            "emotion_control",
            "short_sample_cloning",
            "cross_language_voice_transfer",
            "real_time_inference",
            "batch_processing"
        ],
        limitations=[
            "Requires 3+ seconds of reference audio",
            "May struggle with heavy accents",
            "Limited emotional range"
        ],
        best_practices=[
            "Use high-quality reference audio",
            "Provide clear, well-pronounced samples",
            "Consider language-specific nuances"
        ]
    ),
    
    "chatterbox": ModelMetadata(
        name="Chatterbox",
        version="1.0",
        vendor=ModelVendor.CHATTERBOX,
        category=ModelCategory.AUDIO,
        description="Low-latency voice cloning model with real-time capabilities and emotional control",
        release_date=datetime(2024, 8, 1),
        license=ModelLicense.OPEN_SOURCE,
        input_spec=InputType(
            type="multimodal",
            format="json",
            supported_mime_types=["audio/wav", "audio/mp3", "text/plain"],
            required_fields=["reference_audio", "text"],
            optional_fields=["emotion", "speed", "pitch"]
        ),
        output_spec=OutputType(
            type="audio",
            format="wav",
            supported_mime_types=["audio/wav"],
            quality_metrics={
                "naturalness": 0.88,
                "latency": 0.95,
                "emotional_range": 0.92,
                "voice_stability": 0.90
            }
        ),
        default_parameters=ModelParameters(
            custom_parameters={
                "sample_rate": 22050,
                "chunk_size": 1024,
                "real_time_factor": 0.2,
                "emotion_control": True
            }
        ),
        performance_metrics=PerformanceMetrics(
            average_latency=0.8,
            p95_latency=1.2,
            p99_latency=1.5,
            throughput=20.0,
            error_rate=0.01,
            success_rate=0.99,
            memory_usage={"ram": 6.0, "vram": 8.0},
            gpu_usage={"utilization": 0.60, "memory_used": 6.0}
        ),
        capabilities=[
            "real_time_voice_cloning",
            "emotional_control",
            "low_latency",
            "streaming_output",
            "commercial_use",
            "pitch_control",
            "speed_adjustment"
        ],
        limitations=[
            "English-focused",
            "Limited multilingual support",
            "Requires stable audio input"
        ],
        best_practices=[
            "Use real-time streaming for best performance",
            "Adjust emotion parameters gradually",
            "Monitor system resources for optimal performance"
        ]
    ),
    
    "mochi-1": ModelMetadata(
        name="Mochi 1",
        version="1.0",
        vendor=ModelVendor.GENMO,
        category=ModelCategory.VIDEO,
        description="Advanced video generation model using Asymmetric Diffusion Transformer (AsymmDiT) architecture",
        release_date=datetime(2024, 7, 15),
        license=ModelLicense.OPEN_SOURCE,
        input_spec=InputType(
            type="multimodal",
            format="json",
            supported_mime_types=["audio/wav", "audio/mp3", "text/plain"],
            required_fields=["reference_audio", "text"],
            optional_fields=["speaker_embedding", "prosody_control"]
        ),
        output_spec=OutputType(
            type="video",
            format="mp4",
            supported_mime_types=["video/mp4", "video/webm"],
            quality_metrics={
                "motion_quality": 0.95,
                "prompt_adherence": 0.92,
                "human_action_realism": 0.94,
                "temporal_consistency": 0.93,
                "visual_quality": 0.91
            }
        ),
        default_parameters=ModelParameters(
            custom_parameters={
                "fps": 30,
                "resolution": "1024x1024",
                "motion_scale": 1.0,
                "asymmdit_layers": 24,
                "diffusion_steps": 50,
                "temporal_resolution": "high"
            }
        ),
        performance_metrics=PerformanceMetrics(
            average_latency=4.5,
            p95_latency=6.0,
            p99_latency=7.5,
            throughput=8.0,
            error_rate=0.03,
            success_rate=0.97,
            memory_usage={"ram": 32.0, "vram": 40.0},
            gpu_usage={"utilization": 0.90, "memory_used": 35.0}
        ),
        capabilities=[
            "high_quality_motion",
            "realistic_human_actions",
            "precise_prompt_following",
            "style_transfer",
            "camera_motion_control",
            "temporal_consistency",
            "3d_awareness"
        ],
        limitations=[
            "High GPU memory requirement",
            "Longer generation time for high quality",
            "Limited to 30-second clips at highest quality"
        ],
        best_practices=[
            "Use detailed prompts for better motion control",
            "Provide style references for consistent output",
            "Balance quality settings with generation speed"
        ]
    ),
    
    "wan-2.1": ModelMetadata(
        name="Wan 2.1",
        version="2.1",
        vendor=ModelVendor.ALIBABA,
        category=ModelCategory.VIDEO,
        description="Advanced multilingual video generation model with superior benchmark performance",
        release_date=datetime(2024, 8, 1),
        license=ModelLicense.OPEN_SOURCE,
        input_spec=InputType(
            type="multimodal",
            format="json",
            supported_mime_types=["text/plain", "image/png", "image/jpeg"],
            required_fields=["prompt", "duration"],
            optional_fields=[
                "language",
                "style_preset",
                "motion_intensity",
                "scene_composition"
            ]
        ),
        output_spec=OutputType(
            type="video",
            format="mp4",
            supported_mime_types=["video/mp4"],
            quality_metrics={
                "visual_quality": 0.94,
                "text_accuracy": 0.93,
                "motion_smoothness": 0.92,
                "multilingual_performance": 0.91,
                "scene_composition": 0.90
            }
        ),
        default_parameters=ModelParameters(
            custom_parameters={
                "fps": 30,
                "resolution": "1280x720",
                "language": "auto",
                "quality_preset": "high",
                "motion_coherence": 0.8,
                "scene_complexity": "balanced"
            }
        ),
        performance_metrics=PerformanceMetrics(
            average_latency=3.8,
            p95_latency=5.2,
            p99_latency=6.5,
            throughput=10.0,
            error_rate=0.02,
            success_rate=0.98,
            memory_usage={"ram": 24.0, "vram": 32.0},
            gpu_usage={"utilization": 0.85, "memory_used": 28.0}
        ),
        capabilities=[
            "multilingual_text_support",
            "high_benchmark_performance",
            "consistent_quality",
            "scene_composition",
            "style_presets",
            "motion_control",
            "chinese_english_text"
        ],
        limitations=[
            "May require fine-tuning for specific styles",
            "Limited to 720p in real-time mode",
            "Best performance with preset styles"
        ],
        best_practices=[
            "Use clear, detailed prompts in supported languages",
            "Leverage style presets for consistent results",
            "Consider scene complexity in prompts"
        ]
    )
}

class ModelMetadataRegistry:
    """Registry for managing model metadata"""
    
    def __init__(self):
        self.metadata: Dict[str, ModelMetadata] = MODEL_METADATA
        self.usage_stats: Dict[str, Dict[str, Any]] = {}
        
    def get_metadata(self, model_id: str) -> Optional[ModelMetadata]:
        """Get metadata for a specific model"""
        return self.metadata.get(model_id)
        
    def update_metadata(
        self,
        model_id: str,
        updates: Dict[str, Any]
    ) -> bool:
        """Update metadata for a model"""
        if model_id not in self.metadata:
            return False
            
        model_data = self.metadata[model_id]
        for key, value in updates.items():
            if hasattr(model_data, key):
                setattr(model_data, key, value)
                
        model_data.last_updated = datetime.now()
        return True
        
    def log_usage(
        self,
        model_id: str,
        usage_data: Dict[str, Any]
    ):
        """Log usage statistics for a model"""
        if model_id not in self.usage_stats:
            self.usage_stats[model_id] = {
                "total_calls": 0,
                "total_tokens": 0,
                "total_images": 0,
                "total_cost": 0.0,
                "error_count": 0,
                "latencies": []
            }
            
        stats = self.usage_stats[model_id]
        stats["total_calls"] += 1
        stats["total_tokens"] += usage_data.get("tokens", 0)
        stats["total_images"] += usage_data.get("images", 0)
        stats["total_cost"] += usage_data.get("cost", 0.0)
        stats["error_count"] += 1 if usage_data.get("error") else 0
        stats["latencies"].append(usage_data.get("latency", 0.0))
        
    def get_usage_stats(
        self,
        model_id: str,
        time_range: Optional[tuple[datetime, datetime]] = None
    ) -> Dict[str, Any]:
        """Get usage statistics for a model"""
        if model_id not in self.usage_stats:
            return {}
            
        stats = self.usage_stats[model_id]
        if not time_range:
            return stats
            
        # Filter stats by time range
        filtered_stats = {
            "total_calls": 0,
            "total_tokens": 0,
            "total_images": 0,
            "total_cost": 0.0,
            "error_count": 0,
            "latencies": []
        }
        # Implementation of time-based filtering would go here
        return filtered_stats
        
    def get_recommended_model(
        self,
        task: str,
        requirements: Dict[str, Any]
    ) -> Optional[str]:
        """Get recommended model for a specific task based on requirements"""
        matches = []
        for model_id, metadata in self.metadata.items():
            if self._matches_requirements(metadata, task, requirements):
                matches.append((model_id, self._calculate_match_score(
                    metadata,
                    requirements
                )))
                
        if not matches:
            return None
            
        # Return the model with the highest match score
        return max(matches, key=lambda x: x[1])[0]
        
    def _matches_requirements(
        self,
        metadata: ModelMetadata,
        task: str,
        requirements: Dict[str, Any]
    ) -> bool:
        """Check if model matches the given requirements"""
        if task not in metadata.capabilities:
            return False
            
        # Check performance requirements
        if "min_throughput" in requirements:
            if metadata.performance_metrics.throughput < requirements["min_throughput"]:
                return False
                
        # Check cost requirements
        if "max_cost" in requirements and metadata.cost_metrics:
            if metadata.cost_metrics.cost_per_request > requirements["max_cost"]:
                return False
                
        return True
        
    def _calculate_match_score(
        self,
        metadata: ModelMetadata,
        requirements: Dict[str, Any]
    ) -> float:
        """Calculate how well a model matches requirements"""
        score = 0.0
        
        # Score based on performance
        if "target_latency" in requirements:
            latency_score = 1.0 - (
                abs(metadata.performance_metrics.average_latency -
                    requirements["target_latency"]) /
                requirements["target_latency"]
            )
            score += latency_score * 0.3
            
        # Score based on quality metrics
        if "quality_threshold" in requirements:
            quality_score = sum(
                metadata.output_spec.quality_metrics.values()
            ) / len(metadata.output_spec.quality_metrics)
            if quality_score >= requirements["quality_threshold"]:
                score += 0.4
                
        # Score based on cost efficiency
        if "cost_importance" in requirements and metadata.cost_metrics:
            cost_score = 1.0
            if metadata.cost_metrics.cost_per_request:
                cost_score = 1.0 - (
                    metadata.cost_metrics.cost_per_request /
                    requirements.get("max_cost", float("inf"))
                )
            score += cost_score * 0.3
            
        return score
