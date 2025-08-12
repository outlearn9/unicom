from typing import Dict, Any, Optional
from .model_selector import ModelSelector, VideoGenerationTask, VideoQualityPriority

class VideoGenerator:
    """Advanced video generation with intelligent model selection"""
    
    def __init__(self, model_selector: ModelSelector):
        self.model_selector = model_selector
        
    def generate_video(
        self,
        task: VideoGenerationTask,
        prompt: str,
        requirements: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate video using the most appropriate model for the task"""
        
        # Add basic requirements
        base_requirements = {
            "quality_priority": requirements.get("quality_priority", VideoQualityPriority.VISUAL_QUALITY),
            "max_memory": requirements.get("max_memory", None)
        }
        
        # Select the best model and parameters
        model, params = self.model_selector.select_model_for_task(task, base_requirements)
        
        # Build generation parameters
        generation_params = {
            "prompt": prompt,
            "duration": requirements.get("duration", 10.0),
            **params  # Include optimal parameters from model selector
        }
        
        # Add task-specific parameters
        if task == VideoGenerationTask.CHARACTER_GENERATION:
            generation_params.update({
                "character_description": requirements.get("character_description", ""),
                "motion_scale": params.get("motion_scale", 1.2),
                "temporal_resolution": params.get("temporal_resolution", "high"),
                "diffusion_steps": params.get("diffusion_steps", 50)
            })
            
        elif task == VideoGenerationTask.VIDEO_EXTENSION:
            generation_params.update({
                "source_video": requirements.get("source_video", ""),
                "extension_duration": requirements.get("extension_duration", 5.0),
                "temporal_consistency": params.get("temporal_consistency", "high"),
                "scene_transition_smoothing": params.get("scene_transition_smoothing", 0.8)
            })
            
        elif task == VideoGenerationTask.MOTION_CONTROL:
            generation_params.update({
                "motion_sequence": requirements.get("motion_sequence", []),
                "motion_control_precision": params.get("motion_control_precision", "high"),
                "interpolation_frames": params.get("interpolation_frames", 60),
                "camera_path": requirements.get("camera_path", None)
            })
            
        # Generate video with selected model
        try:
            result = self._execute_generation(model, generation_params)
            
            # Log success metrics
            self.model_selector.metadata_registry.log_usage(model.model_id, {
                "task": task.value,
                "success": True,
                "generation_time": result["generation_time"],
                "quality_metrics": result.get("quality_metrics", {}),
                "memory_used": result.get("memory_used", 0.0)
            })
            
            return {
                "video_path": result["video_path"],
                "model_used": model.name,
                "generation_params": generation_params,
                "quality_metrics": result.get("quality_metrics", {}),
                "performance_metrics": {
                    "generation_time": result["generation_time"],
                    "memory_used": result.get("memory_used", 0.0)
                }
            }
            
        except Exception as e:
            # Log failure
            self.model_selector.metadata_registry.log_usage(model.model_id, {
                "task": task.value,
                "success": False,
                "error": str(e)
            })
            
            # Try fallback if allowed
            if requirements.get("allow_fallback", True):
                return self._try_fallback_generation(
                    task,
                    prompt,
                    requirements,
                    failed_model_id=model.model_id
                )
            else:
                raise
                
    def _try_fallback_generation(
        self,
        task: VideoGenerationTask,
        prompt: str,
        requirements: Dict[str, Any],
        failed_model_id: str
    ) -> Dict[str, Any]:
        """Try generation with fallback model"""
        
        # Copy requirements and exclude failed model
        fallback_requirements = requirements.copy()
        fallback_requirements["exclude_models"] = [failed_model_id]
        
        # Adjust quality expectations
        if "quality_priority" in requirements:
            current_priority = requirements["quality_priority"]
            if current_priority == VideoQualityPriority.MOTION_QUALITY:
                fallback_requirements["quality_priority"] = VideoQualityPriority.VISUAL_QUALITY
            elif current_priority == VideoQualityPriority.VISUAL_QUALITY:
                fallback_requirements["quality_priority"] = VideoQualityPriority.REAL_TIME_PERFORMANCE
            elif current_priority == VideoQualityPriority.PROMPT_ADHERENCE:
                fallback_requirements["quality_priority"] = VideoQualityPriority.TEMPORAL_CONSISTENCY
                
        return self.generate_video(task, prompt, fallback_requirements)
        
    def _execute_generation(
        self,
        model: Any,
        params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute video generation with specified model and parameters"""
        # This would be implemented to handle actual model execution
        # Implementation details would depend on the specific models and runtime environment
        raise NotImplementedError("Model execution not implemented")
