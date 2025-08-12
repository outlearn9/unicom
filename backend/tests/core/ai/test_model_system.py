"""
Tests for model metadata and selection system.
"""

import pytest
from datetime import datetime
from typing import Dict, Any

from ....core.ai.model_metadata import (
    ModelMetadata, ModelVendor, ModelCategory, ModelLicense,
    InputType, OutputType, ModelParameters, PerformanceMetrics,
    MODEL_METADATA
)
from ....core.ai.model_selector import ModelSelector
from ....core.ai.latest_models import register_latest_models
from ....core.ai.text_models import NEW_TEXT_MODELS
from ....core.ai.image_models import NEW_IMAGE_MODELS

class TestModelMetadata:
    @pytest.fixture
    def setup(self):
        """Setup test environment with fresh model registry"""
        self.original_metadata = MODEL_METADATA.copy()
        MODEL_METADATA.clear()
        yield
        MODEL_METADATA.clear()
        MODEL_METADATA.update(self.original_metadata)

    def test_model_registration(self):
        """Test model registration process"""
        # Register new models
        register_latest_models()
        
        # Verify text models
        for model_id, metadata in NEW_TEXT_MODELS.items():
            assert model_id in MODEL_METADATA
            assert MODEL_METADATA[model_id].name == metadata.name
            assert MODEL_METADATA[model_id].version == metadata.version
            
        # Verify image models
        for model_id, metadata in NEW_IMAGE_MODELS.items():
            assert model_id in MODEL_METADATA
            assert MODEL_METADATA[model_id].name == metadata.name
            assert MODEL_METADATA[model_id].version == metadata.version

    def test_model_capabilities(self):
        """Test model capabilities and metadata accuracy"""
        register_latest_models()
        
        # Test Qwen 3 capabilities
        qwen = MODEL_METADATA["qwen-3"]
        assert qwen.category == ModelCategory.TEXT
        assert "long_context_understanding" in qwen.capabilities
        assert qwen.output_spec.quality_metrics["summarization_quality"] >= 0.95
        
        # Test FLUX.1 capabilities
        flux = MODEL_METADATA["flux-1"]
        assert flux.category == ModelCategory.IMAGE
        assert "photorealistic_generation" in flux.capabilities
        assert flux.output_spec.quality_metrics["photorealism"] >= 0.95

    @pytest.mark.asyncio
    async def test_model_selection(self):
        """Test model selection based on requirements"""
        register_latest_models()
        selector = ModelSelector()
        
        # Test text model selection
        text_requirements = {
            "task": "summarization",
            "quality_threshold": 0.95,
            "max_latency": 2.0
        }
        text_model = await selector.select_model_for_task(
            category=ModelCategory.TEXT,
            requirements=text_requirements
        )
        assert text_model.model_id == "qwen-3"
        
        # Test image model selection
        image_requirements = {
            "task": "photorealistic",
            "quality_threshold": 0.95,
            "real_time": True
        }
        image_model = await selector.select_model_for_task(
            category=ModelCategory.IMAGE,
            requirements=image_requirements
        )
        assert image_model.model_id == "flux-1"

    def test_performance_metrics(self):
        """Test performance metrics tracking"""
        register_latest_models()
        
        for model_id, metadata in MODEL_METADATA.items():
            metrics = metadata.performance_metrics
            
            # Basic metric validation
            assert 0 < metrics.average_latency < metrics.p95_latency
            assert metrics.p95_latency < metrics.p99_latency
            assert 0 <= metrics.error_rate <= 1
            assert 0 <= metrics.success_rate <= 1
            assert metrics.success_rate + metrics.error_rate <= 1.01  # Allow for rounding
            
            # Resource usage validation
            assert "ram" in metrics.memory_usage
            assert "vram" in metrics.memory_usage
            if metrics.gpu_usage:
                assert 0 <= metrics.gpu_usage["utilization"] <= 1

    def test_model_compatibility(self):
        """Test model compatibility checks"""
        register_latest_models()
        
        for model_id, metadata in MODEL_METADATA.items():
            # Input/Output format validation
            assert metadata.input_spec.type in ["text", "multimodal", "image"]
            assert metadata.input_spec.format in ["string", "json"]
            assert len(metadata.input_spec.supported_mime_types) > 0
            
            # Parameter validation
            if metadata.default_parameters.temperature:
                assert 0 <= metadata.default_parameters.temperature <= 1
            if metadata.default_parameters.top_p:
                assert 0 <= metadata.default_parameters.top_p <= 1

    @pytest.mark.asyncio
    async def test_resource_constraints(self):
        """Test model selection with resource constraints"""
        register_latest_models()
        selector = ModelSelector()
        
        # Test low-resource scenario
        constraints = {
            "max_vram": 8.0,
            "max_latency": 1.0,
            "category": ModelCategory.TEXT
        }
        model = await selector.select_model_for_task(
            category=constraints["category"],
            requirements=constraints
        )
        assert model.model_id == "mistral-2"
        assert model.performance_metrics.memory_usage["vram"] <= constraints["max_vram"]
        
        # Test high-performance scenario
        constraints = {
            "min_quality": 0.95,
            "category": ModelCategory.IMAGE,
            "max_vram": 32.0
        }
        model = await selector.select_model_for_task(
            category=constraints["category"],
            requirements=constraints
        )
        assert model.model_id in ["hidream-i1", "flux-1"]
        assert any(v >= 0.95 for v in model.output_spec.quality_metrics.values())
