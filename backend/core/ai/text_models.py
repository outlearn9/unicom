"""
Module for registering the latest open source language models.
Contains metadata for recently released models as of August 2025.
"""

from .model_metadata import (
    ModelMetadata, ModelVendor, ModelCategory, ModelLicense,
    InputType, OutputType, ModelParameters, PerformanceMetrics,
    MODEL_METADATA
)
from datetime import datetime

# Latest Open Source Language Models - August 2025
NEW_TEXT_MODELS = {
    "qwen-3": ModelMetadata(
        model_id="qwen-3",
        name="Qwen 3",
        version="3.0",
        vendor=ModelVendor.ALIBABA,
        category=ModelCategory.TEXT,
        description="Leading open-source language model excelling in summarization, coding, and long-context tasks",
        release_date=datetime(2025, 6, 1),
        license=ModelLicense.OPEN_SOURCE,
        input_spec=InputType(
            type="text",
            format="string",
            max_length=128000,  # 128k context window
            supported_mime_types=["text/plain", "text/markdown", "text/x-python"],
            required_fields=["prompt"],
            optional_fields=["system_message", "temperature", "max_tokens"]
        ),
        output_spec=OutputType(
            type="text",
            format="string",
            max_length=32000,
            quality_metrics={
                "summarization_quality": 0.96,
                "coding_accuracy": 0.94,
                "context_retention": 0.95,
                "logical_coherence": 0.93,
                "technical_precision": 0.92
            }
        ),
        default_parameters=ModelParameters(
            temperature=0.7,
            top_p=0.95,
            max_tokens=4096,
            custom_parameters={
                "context_compression": True,
                "stream_mode": True,
                "code_optimization": True
            }
        ),
        performance_metrics=PerformanceMetrics(
            average_latency=1.2,
            p95_latency=2.0,
            p99_latency=2.8,
            throughput=25.0,
            error_rate=0.01,
            success_rate=0.99,
            memory_usage={"ram": 16.0, "vram": 24.0},
            gpu_usage={"utilization": 0.75, "memory_used": 20.0}
        ),
        capabilities=[
            "long_context_understanding",
            "code_generation",
            "technical_summarization",
            "multilingual_support",
            "context_compression",
            "streaming_output"
        ],
        limitations=[
            "Higher memory requirements for long contexts",
            "Training cutoff early 2025",
            "Complex deployment setup for full features"
        ]
    ),

    "llama-3": ModelMetadata(
        model_id="llama-3",
        name="Llama 3",
        version="3.0",
        vendor=ModelVendor.META,
        category=ModelCategory.TEXT,
        description="High-performance open source language model optimized for speed and usability",
        release_date=datetime(2025, 5, 15),
        license=ModelLicense.OPEN_SOURCE,
        input_spec=InputType(
            type="text",
            format="string",
            max_length=64000,
            supported_mime_types=["text/plain", "text/markdown"],
            required_fields=["prompt"],
            optional_fields=["system_prompt", "temperature", "top_p"]
        ),
        output_spec=OutputType(
            type="text",
            format="string",
            max_length=16000,
            quality_metrics={
                "response_quality": 0.93,
                "instruction_following": 0.94,
                "reasoning_ability": 0.92,
                "factual_accuracy": 0.91,
                "performance_efficiency": 0.96
            }
        ),
        default_parameters=ModelParameters(
            temperature=0.7,
            top_p=0.9,
            max_tokens=2048,
            custom_parameters={
                "rope_scaling": True,
                "flash_attention": True,
                "kv_cache_optimization": True
            }
        ),
        performance_metrics=PerformanceMetrics(
            average_latency=0.8,
            p95_latency=1.5,
            p99_latency=2.2,
            throughput=35.0,
            error_rate=0.01,
            success_rate=0.99,
            memory_usage={"ram": 12.0, "vram": 16.0},
            gpu_usage={"utilization": 0.70, "memory_used": 14.0}
        ),
        capabilities=[
            "fast_inference",
            "efficient_memory_usage",
            "strong_reasoning",
            "instruction_following",
            "optimized_deployment"
        ],
        limitations=[
            "Shorter context compared to Qwen",
            "Limited specialized domain knowledge",
            "Basic streaming implementation"
        ]
    ),

    "gemma-3": ModelMetadata(
        model_id="gemma-3",
        name="Gemma 3",
        version="3.0",
        vendor=ModelVendor.GOOGLE,
        category=ModelCategory.TEXT,
        description="Scalable open source language model optimized for long-form content and cost-effective deployment",
        release_date=datetime(2025, 7, 1),
        license=ModelLicense.OPEN_SOURCE,
        input_spec=InputType(
            type="text",
            format="string",
            max_length=96000,
            supported_mime_types=["text/plain", "text/markdown"],
            required_fields=["prompt"],
            optional_fields=["context", "parameters", "format"]
        ),
        output_spec=OutputType(
            type="text",
            format="string",
            max_length=24000,
            quality_metrics={
                "long_form_quality": 0.94,
                "cost_efficiency": 0.96,
                "scalability": 0.95,
                "consistency": 0.93,
                "resource_efficiency": 0.94
            }
        ),
        default_parameters=ModelParameters(
            temperature=0.8,
            top_p=0.92,
            max_tokens=8192,
            custom_parameters={
                "dynamic_batching": True,
                "resource_scaling": True,
                "efficiency_mode": "balanced"
            }
        ),
        performance_metrics=PerformanceMetrics(
            average_latency=1.0,
            p95_latency=1.8,
            p99_latency=2.5,
            throughput=30.0,
            error_rate=0.01,
            success_rate=0.99,
            memory_usage={"ram": 14.0, "vram": 20.0},
            gpu_usage={"utilization": 0.65, "memory_used": 16.0}
        ),
        capabilities=[
            "long_form_generation",
            "efficient_scaling",
            "cost_effective_deployment",
            "resource_optimization",
            "consistent_output"
        ],
        limitations=[
            "Moderate specialized knowledge",
            "Trade-off between speed and quality",
            "Complex configuration for optimal performance"
        ]
    ),

    "mistral-2": ModelMetadata(
        model_id="mistral-2",
        name="Mistral",
        version="2.0",
        vendor=ModelVendor.MISTRAL,
        category=ModelCategory.TEXT,
        description="Efficient language model specialized in technical summarization and resource-constrained applications",
        release_date=datetime(2025, 4, 15),
        license=ModelLicense.OPEN_SOURCE,
        input_spec=InputType(
            type="text",
            format="string",
            max_length=32000,
            supported_mime_types=["text/plain", "text/markdown"],
            required_fields=["prompt"],
            optional_fields=["format", "length", "style"]
        ),
        output_spec=OutputType(
            type="text",
            format="string",
            max_length=8000,
            quality_metrics={
                "technical_accuracy": 0.95,
                "conciseness": 0.96,
                "resource_efficiency": 0.97,
                "short_form_quality": 0.94,
                "inference_speed": 0.93
            }
        ),
        default_parameters=ModelParameters(
            temperature=0.7,
            top_p=0.85,
            max_tokens=1024,
            custom_parameters={
                "low_memory_mode": True,
                "quantization": "int8",
                "efficiency_tuning": True
            }
        ),
        performance_metrics=PerformanceMetrics(
            average_latency=0.5,
            p95_latency=1.0,
            p99_latency=1.5,
            throughput=45.0,
            error_rate=0.01,
            success_rate=0.99,
            memory_usage={"ram": 8.0, "vram": 12.0},
            gpu_usage={"utilization": 0.60, "memory_used": 10.0}
        ),
        capabilities=[
            "technical_summarization",
            "efficient_inference",
            "low_resource_operation",
            "fast_response",
            "concise_output"
        ],
        limitations=[
            "Limited context window",
            "Focus on technical content",
            "Trade-off for longer generation"
        ]
    )
}

def register_latest_models():
    """Register all new text models in the global MODEL_METADATA registry"""
    MODEL_METADATA.update(NEW_TEXT_MODELS)

# Register the new models when this module is imported
register_latest_models()
