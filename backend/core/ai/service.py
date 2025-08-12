from typing import List, Dict, Any, Optional
from enum import Enum
from pydantic import BaseModel
import openai
from transformers import pipeline
import spacy
from langchain.llms import OpenAI
from langchain.chat_models import ChatOpenAI
from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
from langchain.memory import ConversationBufferMemory
from .llm_manager import LLMManager, ModelType, ModelResponse


class AIModel(str, Enum):
    # Commercial Models
    GPT4 = "gpt-4"
    GPT35 = "gpt-3.5-turbo"
    
    # Open Source Text Models
    GEMMA_2B = "google/gemma-2b"
    GEMMA_7B = "google/gemma-7b"
    MISTRAL_7B = "mistralai/Mistral-7B-v0.1"
    MISTRAL_SMALL = "mistralai/Mistral-3.2B"
    MAGISTRAL_SMALL = "magistral/magistral-small-1.1"
    COMMAND_R = "command-r-plus"
    FALCON_2 = "tiiuae/falcon-2"
    
    # Specialized Models
    QWEN_3 = "Qwen/Qwen3"
    QWEN_25_VL = "Qwen/Qwen2.5-VL"
    QWEN_OMNI = "Qwen/Qwen-omni"
    VOXTRAL_SMALL = "voxtral/voxtral-small"
    LLAMA_SCOUT = "llama-4-scout"
    GROK_15 = "xai/grok-1.5"
    
    # Task-Specific Models
    FLAN_T5 = "flan-t5"
    BART = "bart"
    BERT = "bert"


class AITask(str, Enum):
    SUMMARIZATION = "summarization"
    GENERATION = "generation"
    CLASSIFICATION = "classification"
    TRANSLATION = "translation"
    ANALYSIS = "analysis"
    QA = "qa"


class AIRequest(BaseModel):
    """Base model for AI requests"""
    model: AIModel
    task: AITask
    input_text: str
    parameters: Optional[Dict[str, Any]] = None


class AIResponse(BaseModel):
    """Base model for AI responses"""
    output: Any
    confidence: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None


class AIService:
    """Core AI service for handling various AI tasks"""

    def __init__(self, openai_api_key: Optional[str] = None):
        self.openai_api_key = openai_api_key
        self.llm_manager = LLMManager()
        self._initialize_models()

    def _initialize_models(self):
        """Initialize various AI models"""
        # Initialize local models
        self.summarizer = pipeline("summarization", model="facebook/bart-large-cnn")
        self.classifier = pipeline("text-classification", model="distilbert-base-uncased")
        self.generator = pipeline("text-generation", model="gpt2")
        self.nlp = spacy.load("en_core_web_sm")

        # Initialize default open-source model (Gemma-2B)
        asyncio.create_task(self.llm_manager.load_model(ModelType.GEMMA_2B))

        # Initialize OpenAI if API key provided (for fallback)
        if self.openai_api_key:
            openai.api_key = self.openai_api_key
            self.chat_model = ChatOpenAI(
                model_name="gpt-4",
                temperature=0.7,
                api_key=self.openai_api_key
            )

    async def process_request(self, request: AIRequest) -> AIResponse:
        """Process an AI request based on the task and model"""
        if request.model in [AIModel.GPT4, AIModel.GPT35] and not self.openai_api_key:
            raise ValueError("OpenAI API key required for GPT models")

        if request.task == AITask.SUMMARIZATION:
            return await self._handle_summarization(request)
        elif request.task == AITask.GENERATION:
            return await self._handle_generation(request)
        elif request.task == AITask.CLASSIFICATION:
            return await self._handle_classification(request)
        elif request.task == AITask.ANALYSIS:
            return await self._handle_analysis(request)
        elif request.task == AITask.QA:
            return await self._handle_qa(request)
        
        raise ValueError(f"Unsupported task: {request.task}")

    async def _handle_summarization(self, request: AIRequest) -> AIResponse:
        """Handle text summarization requests"""
        if request.model in [AIModel.GPT4, AIModel.GPT35]:
            response = await openai.ChatCompletion.acreate(
                model=request.model,
                messages=[
                    {"role": "system", "content": "Summarize the following text concisely:"},
                    {"role": "user", "content": request.input_text}
                ]
            )
            return AIResponse(
                output=response.choices[0].message.content,
                metadata={"model": request.model}
            )
        else:
            summary = self.summarizer(request.input_text, max_length=130, min_length=30)
            return AIResponse(
                output=summary[0]["summary_text"],
                confidence=summary[0].get("score"),
                metadata={"model": "bart-large-cnn"}
            )

    async def _handle_generation(self, request: AIRequest) -> AIResponse:
        """Handle text generation requests"""
        if request.model in [AIModel.GPT4, AIModel.GPT35]:
            response = await openai.ChatCompletion.acreate(
                model=request.model,
                messages=[
                    {"role": "system", "content": "Generate text based on the following prompt:"},
                    {"role": "user", "content": request.input_text}
                ]
            )
            return AIResponse(
                output=response.choices[0].message.content,
                metadata={"model": request.model}
            )
        else:
            generated = self.generator(request.input_text, max_length=100)
            return AIResponse(
                output=generated[0]["generated_text"],
                metadata={"model": "gpt2"}
            )

    async def _handle_classification(self, request: AIRequest) -> AIResponse:
        """Handle text classification requests"""
        result = self.classifier(request.input_text)
        return AIResponse(
            output=result[0]["label"],
            confidence=result[0]["score"],
            metadata={"model": "distilbert"}
        )

    async def _handle_analysis(self, request: AIRequest) -> AIResponse:
        """Handle text analysis requests"""
        doc = self.nlp(request.input_text)
        analysis = {
            "entities": [(ent.text, ent.label_) for ent in doc.ents],
            "key_phrases": [chunk.text for chunk in doc.noun_chunks],
            "sentiment": doc.sentiment
        }
        return AIResponse(
            output=analysis,
            metadata={"model": "spacy"}
        )

    async def _handle_qa(self, request: AIRequest) -> AIResponse:
        """Handle question-answering requests"""
        if not self.openai_api_key:
            raise ValueError("OpenAI API key required for QA tasks")

        response = await openai.ChatCompletion.acreate(
            model=request.model,
            messages=[
                {"role": "system", "content": "Answer the following question:"},
                {"role": "user", "content": request.input_text}
            ]
        )
        return AIResponse(
            output=response.choices[0].message.content,
            metadata={"model": request.model}
        )
