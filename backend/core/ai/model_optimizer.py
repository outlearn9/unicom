from typing import Optional, Dict, Any
import torch
from pathlib import Path
import onnx
import onnxruntime as ort
from transformers import AutoTokenizer, AutoModelForCausalLM
import tensorrt as trt
from optimum.onnx import OnnxConfig
from auto_gptq import AutoGPTQForCausalLM
from .model_selection import ModelType, ModelDeployment


class ModelOptimizer:
    """Handles model optimization and deployment"""

    def __init__(self, device: str = "cuda" if torch.cuda.is_available() else "cpu"):
        self.device = device
        self._setup_optimizers()

    def _setup_optimizers(self):
        """Initialize optimization tools"""
        if self.device == "cuda":
            # TensorRT setup
            self.trt_logger = trt.Logger(trt.Logger.WARNING)
            self.trt_builder = trt.Builder(self.trt_logger)
            self.trt_config = self.trt_builder.create_builder_config()
            
            # Set up CUDA graphs for repeated operations
            torch.cuda.init()

    async def optimize_model(
        self,
        model_type: ModelType,
        deployment: ModelDeployment,
        quantize: bool = True,
        optimize_for_inference: bool = True
    ) -> Any:
        """Optimize model based on deployment strategy"""
        if deployment == ModelDeployment.VLLM:
            return await self._optimize_for_vllm(model_type)
        elif deployment == ModelDeployment.ONNX:
            return await self._optimize_for_onnx(model_type, quantize)
        elif deployment == ModelDeployment.TENSORRT:
            return await self._optimize_for_tensorrt(model_type)
        elif deployment == ModelDeployment.PYTORCH:
            return await self._optimize_for_pytorch(model_type, quantize)
        else:
            return await self._optimize_for_local(model_type, quantize)

    async def _optimize_for_vllm(self, model_type: ModelType) -> Any:
        """Optimize using vLLM for inference"""
        from vllm import LLM
        
        # Load model with vLLM
        llm = LLM(
            model=model_type.value,
            tensor_parallel_size=torch.cuda.device_count(),
            gpu_memory_utilization=0.8
        )
        return llm

    async def _optimize_for_onnx(
        self,
        model_type: ModelType,
        quantize: bool = True
    ) -> Any:
        """Convert and optimize model for ONNX runtime"""
        # Load model
        model = AutoModelForCausalLM.from_pretrained(model_type.value)
        tokenizer = AutoTokenizer.from_pretrained(model_type.value)
        
        # Create ONNX config
        config = OnnxConfig.from_pretrained(model_type.value)
        
        # Export to ONNX
        onnx_path = Path(f"models/onnx/{model_type.value.replace('/', '_')}.onnx")
        onnx_path.parent.mkdir(parents=True, exist_ok=True)
        
        dummy_input = tokenizer("Hello, world!", return_tensors="pt")
        torch.onnx.export(
            model,
            (dummy_input.input_ids,),
            onnx_path,
            input_names=["input_ids"],
            output_names=["logits"],
            dynamic_axes={
                "input_ids": {0: "batch_size", 1: "sequence_length"},
                "logits": {0: "batch_size", 1: "sequence_length"}
            },
            opset_version=12
        )
        
        if quantize:
            # Quantize ONNX model
            from onnxruntime.quantization import quantize_dynamic
            quantized_path = onnx_path.with_suffix(".quant.onnx")
            quantize_dynamic(
                onnx_path,
                quantized_path,
                weight_type=torch.qint8
            )
            onnx_path = quantized_path
        
        # Create ONNX runtime session
        session = ort.InferenceSession(
            onnx_path,
            providers=["CUDAExecutionProvider" if self.device == "cuda" else "CPUExecutionProvider"]
        )
        return session

    async def _optimize_for_tensorrt(self, model_type: ModelType) -> Any:
        """Optimize model using TensorRT"""
        if self.device != "cuda":
            raise ValueError("TensorRT optimization requires CUDA device")
            
        # Convert to ONNX first
        onnx_model = await self._optimize_for_onnx(model_type, quantize=False)
        
        # Create TensorRT engine
        trt_path = Path(f"models/tensorrt/{model_type.value.replace('/', '_')}.engine")
        trt_path.parent.mkdir(parents=True, exist_ok=True)
        
        network = self.trt_builder.create_network(
            1 << int(trt.NetworkDefinitionCreationFlag.EXPLICIT_BATCH)
        )
        parser = trt.OnnxParser(network, self.trt_logger)
        parser.parse(onnx_model)
        
        # Build engine
        self.trt_config.max_workspace_size = 1 << 30  # 1GB
        engine = self.trt_builder.build_engine(network, self.trt_config)
        
        # Save engine
        with open(trt_path, "wb") as f:
            f.write(engine.serialize())
            
        return engine

    async def _optimize_for_pytorch(
        self,
        model_type: ModelType,
        quantize: bool = True
    ) -> Any:
        """Optimize PyTorch model"""
        if quantize:
            # Use AutoGPTQ for quantization
            model = AutoGPTQForCausalLM.from_pretrained(
                model_type.value,
                quantize_config={
                    "bits": 4,
                    "group_size": 128,
                    "desc_act": True
                }
            )
        else:
            model = AutoModelForCausalLM.from_pretrained(model_type.value)
            
        # Optimize with torch.compile
        if torch.__version__ >= "2.0.0":
            model = torch.compile(model)
            
        # Move to device
        model = model.to(self.device)
        
        # Enable flash attention if available
        if hasattr(model.config, "use_flash_attention"):
            model.config.use_flash_attention = True
            
        return model

    async def _optimize_for_local(
        self,
        model_type: ModelType,
        quantize: bool = True
    ) -> Any:
        """Basic local optimization"""
        if quantize:
            # Load in 8-bit
            model = AutoModelForCausalLM.from_pretrained(
                model_type.value,
                load_in_8bit=True,
                device_map="auto"
            )
        else:
            model = AutoModelForCausalLM.from_pretrained(
                model_type.value,
                device_map="auto"
            )
            
        return model
