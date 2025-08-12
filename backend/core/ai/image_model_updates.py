from enum import Enum
from typing import Dict, Any, List, Optional, Union
from pydantic import BaseModel, Field
from datetime import datetime
import uuid

def update_model_metadata():
    """Update MODEL_METADATA with latest image generation models"""
    new_models = {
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
            capabilities=[
                "precise_text_rendering",
                "multilingual_support",
                "image_editing",
                "style_transfer",
                "layout_control",
                "text_emphasis"
            ],
            limitations=[
                "High GPU memory usage for best quality",
                "Text alignment in complex layouts",
                "Animation limitations"
            ]
        ),

        "flux-1": ModelMetadata(
            model_id="flux-1",
            name="FLUX.1",
            version="1.0",
            vendor=ModelVendor.MAGI,
            category=ModelCategory.IMAGE,
            description="High-performance image generation model focused on photorealism, detail, and speed",
            release_date=datetime(2025, 6, 15),
            license=ModelLicense.COMMERCIAL,
            input_spec=InputType(
                type="multimodal",
                format="json",
                supported_mime_types=["text/plain", "image/png", "image/jpeg"],
                required_fields=["prompt"],
                optional_fields=["detail_level", "realism_boost", "style"]
            ),
            output_spec=OutputType(
                type="image",
                format="png",
                supported_mime_types=["image/png", "image/jpeg"],
                quality_metrics={
                    "photorealism": 0.97,
                    "detail_preservation": 0.96,
                    "generation_speed": 0.95,
                    "color_accuracy": 0.94,
                    "texture_quality": 0.93
                }
            ),
            default_parameters=ModelParameters(
                custom_parameters={
                    "quality": "ultra",
                    "size": "2048x2048",
                    "detail_level": "maximum",
                    "realism_boost": 1.3,
                    "performance_mode": "balanced"
                }
            ),
            performance_metrics=PerformanceMetrics(
                average_latency=1.8,
                p95_latency=2.5,
                p99_latency=3.2,
                throughput=15.0,
                error_rate=0.01,
                success_rate=0.99,
                memory_usage={"ram": 20.0, "vram": 32.0},
                gpu_usage={"utilization": 0.85, "memory_used": 28.0}
            ),
            capabilities=[
                "photorealistic_generation",
                "ultra_high_detail",
                "fast_generation",
                "advanced_lighting",
                "texture_preservation",
                "color_accuracy"
            ],
            limitations=[
                "Higher resource requirements for ultra quality",
                "Limited to static images",
                "Style transfer trade-offs with realism"
            ]
        ),

        "sd-3": ModelMetadata(
            model_id="sd-3",
            name="Stable Diffusion 3",
            version="3.0",
            vendor=ModelVendor.STABILITY_AI,
            category=ModelCategory.IMAGE,
            description="Versatile open-source image generation model with wide ecosystem support",
            release_date=datetime(2025, 5, 1),
            license=ModelLicense.OPEN_SOURCE,
            input_spec=InputType(
                type="multimodal",
                format="json",
                supported_mime_types=["text/plain", "image/png", "image/jpeg"],
                required_fields=["prompt"],
                optional_fields=["negative_prompt", "steps", "cfg_scale", "seed"]
            ),
            output_spec=OutputType(
                type="image",
                format="png",
                supported_mime_types=["image/png", "image/jpeg"],
                quality_metrics={
                    "image_quality": 0.92,
                    "prompt_adherence": 0.91,
                    "style_versatility": 0.95,
                    "composition": 0.90,
                    "ecosystem_compatibility": 0.98
                }
            ),
            default_parameters=ModelParameters(
                custom_parameters={
                    "steps": 30,
                    "cfg_scale": 7.0,
                    "size": "1024x1024",
                    "sampler": "euler_a",
                    "denoise_strength": 0.7
                }
            ),
            performance_metrics=PerformanceMetrics(
                average_latency=2.5,
                p95_latency=3.8,
                p99_latency=4.5,
                throughput=12.0,
                error_rate=0.02,
                success_rate=0.98,
                memory_usage={"ram": 12.0, "vram": 16.0},
                gpu_usage={"utilization": 0.75, "memory_used": 14.0}
            ),
            capabilities=[
                "wide_style_support",
                "extensive_ecosystem",
                "controlnet_compatibility",
                "inpainting",
                "outpainting",
                "img2img",
                "upscaling"
            ],
            limitations=[
                "Balanced quality vs speed trade-off",
                "Resource scaling with size",
                "Complex prompt requirements"
            ]
        ),

        "hidream-i1": ModelMetadata(
            model_id="hidream-i1",
            name="HiDream-I1",
            version="1.0",
            vendor=ModelVendor.HUNYUAN,
            category=ModelCategory.IMAGE,
            description="State-of-the-art creative image generation model with exceptional quality",
            release_date=datetime(2025, 7, 15),
            license=ModelLicense.COMMERCIAL,
            input_spec=InputType(
                type="multimodal",
                format="json",
                supported_mime_types=["text/plain", "image/png", "image/jpeg"],
                required_fields=["prompt"],
                optional_fields=["creative_mode", "quality_level", "style_guidance"]
            ),
            output_spec=OutputType(
                type="image",
                format="png",
                supported_mime_types=["image/png", "image/jpeg"],
                quality_metrics={
                    "image_quality": 0.98,
                    "creative_expression": 0.96,
                    "detail_richness": 0.97,
                    "artistic_coherence": 0.95,
                    "style_diversity": 0.94
                }
            ),
            default_parameters=ModelParameters(
                custom_parameters={
                    "quality": "masterpiece",
                    "size": "2048x2048",
                    "creative_mode": "enhanced",
                    "detail_preservation": 1.3,
                    "style_fusion": 0.8
                }
            ),
            performance_metrics=PerformanceMetrics(
                average_latency=3.2,
                p95_latency=4.5,
                p99_latency=5.8,
                throughput=10.0,
                error_rate=0.01,
                success_rate=0.99,
                memory_usage={"ram": 24.0, "vram": 40.0},
                gpu_usage={"utilization": 0.90, "memory_used": 36.0}
            ),
            capabilities=[
                "masterpiece_quality",
                "creative_enhancement",
                "style_fusion",
                "detail_preservation",
                "artistic_coherence",
                "advanced_composition"
            ],
            limitations=[
                "Higher resource requirements",
                "Longer generation times for best quality",
                "Limited real-time capabilities"
            ]
        )
    }

    # Update the global MODEL_METADATA dictionary
    MODEL_METADATA.update(new_models)
