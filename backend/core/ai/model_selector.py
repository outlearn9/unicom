from typing import Dict, Any, List, Optional, Tuple
from enum import Enum
from .model_metadata import ModelMetadata, ModelCategory

class VideoGenerationTask(str, Enum):
    """Specific video generation tasks"""
    GENERAL_PURPOSE = "general_purpose"
    CHARACTER_GENERATION = "character_generation"
    TEXT_TO_VIDEO = "text_to_video"
    IMAGE_TO_VIDEO = "image_to_video"
    VIDEO_EDITING = "video_editing"
    VIDEO_EXTENSION = "video_extension"
    KEYFRAME_ANIMATION = "keyframe_animation"
    MOTION_CONTROL = "motion_control"
    TIMING_CONTROL = "timing_control"

class VideoQualityPriority(str, Enum):
    """Quality priorities for video generation"""
    MOTION_QUALITY = "motion_quality"
    VISUAL_QUALITY = "visual_quality"
    TEMPORAL_CONSISTENCY = "temporal_consistency"
    PROMPT_ADHERENCE = "prompt_adherence"
    REAL_TIME_PERFORMANCE = "real_time_performance"

class ModelSelector:
    """Intelligent model selection based on task requirements"""
    
    def __init__(self, metadata_registry):
        self.metadata_registry = metadata_registry
        
    def select_model_for_task(
        self,
        task: VideoGenerationTask,
        requirements: Dict[str, Any]
    ) -> Tuple[ModelMetadata, Dict[str, Any]]:
        """Select the best model for a specific video generation task"""
        
        # Get all available video models
        video_models = {
            model_id: metadata for model_id, metadata in 
            self.metadata_registry.metadata.items()
            if metadata.category == ModelCategory.VIDEO
        }
        
        # Score models based on task and requirements
        model_scores = {}
        for model_id, metadata in video_models.items():
            score = self._calculate_task_score(metadata, task, requirements)
            model_scores[model_id] = score
            
        # Select best model
        best_model_id = max(model_scores.items(), key=lambda x: x[1])[0]
        best_model = video_models[best_model_id]
        
        # Get optimal parameters for the selected model
        optimal_params = self._get_optimal_parameters(best_model, task, requirements)
        
        return best_model, optimal_params
        
    def _calculate_task_score(
        self,
        metadata: ModelMetadata,
        task: VideoGenerationTask,
        requirements: Dict[str, Any]
    ) -> float:
        """Calculate how well a model suits a specific task"""
        score = 0.0
        
        # Task-specific scoring
        if task == VideoGenerationTask.CHARACTER_GENERATION:
            if "realistic_human_actions" in metadata.capabilities:
                score += 0.4
            if "high_quality_motion" in metadata.capabilities:
                score += 0.3
                
        elif task == VideoGenerationTask.TEXT_TO_VIDEO:
            if "precise_prompt_following" in metadata.capabilities:
                score += 0.3
            if "multilingual_text_support" in metadata.capabilities:
                score += 0.2
                
        elif task == VideoGenerationTask.VIDEO_EXTENSION:
            if "temporal_consistency" in metadata.capabilities:
                score += 0.3
            if "scene_composition" in metadata.capabilities:
                score += 0.2
                
        elif task == VideoGenerationTask.MOTION_CONTROL:
            if "motion_control" in metadata.capabilities:
                score += 0.4
            if "camera_motion_control" in metadata.capabilities:
                score += 0.3
                
        # Quality priorities scoring
        quality_priority = requirements.get("quality_priority")
        if quality_priority:
            score += self._calculate_quality_score(metadata, quality_priority)
            
        # Resource constraints scoring
        if "max_memory" in requirements:
            memory_score = self._check_memory_constraints(
                metadata,
                requirements["max_memory"]
            )
            score *= memory_score  # Reduce score if memory constraints not met
            
        return score
        
    def _calculate_quality_score(
        self,
        metadata: ModelMetadata,
        priority: VideoQualityPriority
    ) -> float:
        """Calculate quality score based on priority"""
        if priority == VideoQualityPriority.MOTION_QUALITY:
            return metadata.output_spec.quality_metrics.get("motion_quality", 0.0) * 0.3
            
        elif priority == VideoQualityPriority.VISUAL_QUALITY:
            return metadata.output_spec.quality_metrics.get("visual_quality", 0.0) * 0.3
            
        elif priority == VideoQualityPriority.TEMPORAL_CONSISTENCY:
            return metadata.output_spec.quality_metrics.get("temporal_consistency", 0.0) * 0.3
            
        elif priority == VideoQualityPriority.PROMPT_ADHERENCE:
            return metadata.output_spec.quality_metrics.get("prompt_adherence", 0.0) * 0.3
            
        elif priority == VideoQualityPriority.REAL_TIME_PERFORMANCE:
            latency = metadata.performance_metrics.average_latency
            return (1.0 / latency) * 0.3 if latency > 0 else 0.0
            
        return 0.0
        
    def _get_optimal_parameters(
        self,
        model: ModelMetadata,
        task: VideoGenerationTask,
        requirements: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Get optimal parameters for the selected model"""
        params = model.default_parameters.custom_parameters.copy()
        
        # Task-specific parameter optimization
        if task == VideoGenerationTask.CHARACTER_GENERATION:
            params.update({
                "motion_scale": 1.2,  # Enhance motion quality
                "temporal_resolution": "high",
                "diffusion_steps": 50
            })
            
        elif task == VideoGenerationTask.VIDEO_EXTENSION:
            params.update({
                "temporal_consistency": "high",
                "scene_transition_smoothing": 0.8
            })
            
        elif task == VideoGenerationTask.MOTION_CONTROL:
            params.update({
                "motion_control_precision": "high",
                "interpolation_frames": 60
            })
            
        # Quality-based parameter optimization
        quality_priority = requirements.get("quality_priority")
        if quality_priority == VideoQualityPriority.REAL_TIME_PERFORMANCE:
            params.update({
                "diffusion_steps": 30,
                "resolution": "720p",
                "quality_preset": "balanced"
            })
        elif quality_priority == VideoQualityPriority.MOTION_QUALITY:
            params.update({
                "motion_scale": 1.5,
                "temporal_resolution": "max",
                "interpolation_frames": 60
            })
            
        # Resource constraint optimization
        if "max_memory" in requirements:
            params = self._optimize_for_memory(params, requirements["max_memory"])
            
        return params
        
    def _check_memory_constraints(
        self,
        metadata: ModelMetadata,
        max_memory: float
    ) -> float:
        """Check if model meets memory constraints"""
        model_memory = metadata.performance_metrics.memory_usage.get("vram", 0.0)
        if model_memory > max_memory:
            return 0.0
        return 1.0 - (model_memory / max_memory)
        
    def _optimize_for_memory(
        self,
        params: Dict[str, Any],
        max_memory: float
    ) -> Dict[str, Any]:
        """Optimize parameters for memory constraints"""
        if max_memory < 16.0:  # Less than 16GB VRAM
            params.update({
                "resolution": "720p",
                "batch_size": 1,
                "diffusion_steps": 30
            })
        elif max_memory < 24.0:  # Less than 24GB VRAM
            params.update({
                "resolution": "1080p",
                "batch_size": 2,
                "diffusion_steps": 40
            })
            
        return params
