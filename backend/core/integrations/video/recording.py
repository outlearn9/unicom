from typing import List, Dict, Any, Optional, Literal
from datetime import datetime
from enum import Enum
from pydantic import BaseModel
import asyncio
import aiohttp
import json
import vosk  # Free offline speech recognition
import librosa  # Free audio processing
import transformers  # Free Hugging Face models
from transformers import (
    pipeline,
    MBartForConditionalGeneration,
    MBartTokenizer,
    T5ForConditionalGeneration,
    T5Tokenizer,
    BartForConditionalGeneration,
    BartTokenizer
)
import torch
from keybert import KeyBERT  # Free keyword extraction
import yake  # Free keyword extraction alternative
import rake_nltk  # Free keyword extraction alternative
import spacy  # Free NLP
import whisper  # Optional: For premium/local tier
from langchain.chat_models import ChatOpenAI  # Optional: For premium tier
from .service_config import (
    TranscriptionService,
    TranslationService,
    SummarizationService,
    KeywordExtractionService,
    UserServicePreferences
)
from .recording_config import RetentionPeriod, RecordingPreferences
import os
import shutil
from datetime import timedelta


class RecordingMetadata(BaseModel):
    """Model for recording metadata"""
    id: str
    subject: str
    start_time: datetime
    end_time: Optional[datetime]
    attendees: List[Dict[str, Any]]
    video_path: str
    transcript_path: Optional[str]
    retention_period: RetentionPeriod
    created_at: datetime = datetime.now()


class TranscriptSegment(BaseModel):
    """Model for a segment of transcribed text"""
    start_time: float
    end_time: float
    text: str
    speaker: Optional[str] = None
    language: str
    confidence: float


class TranscriptSummary(BaseModel):
    """Model for meeting summary"""
    summary: str
    key_points: List[str]
    action_items: List[Dict[str, Any]]
    decisions: List[str]
    follow_ups: List[Dict[str, Any]]


class ServiceTier(str, Enum):
    FREE = "free"
    PREMIUM = "premium"


class RecordingProcessor:
    """Service for processing meeting recordings with tiered features"""

    def __init__(
        self,
        preferences: UserServicePreferences,
        tier: ServiceTier = ServiceTier.FREE,
        whisper_model: Optional[str] = None,
        openai_api_key: Optional[str] = None,
        azure_key: Optional[str] = None
    ):
        """Initialize with user preferences and optional premium credentials"""
        self.preferences = preferences
        self.tier = tier
        
        # Initialize transcription services
        self.vosk_model = vosk.Model("models/vosk-model-small-en")
        if preferences.transcription == TranscriptionService.WHISPER_LOCAL:
            self.whisper_local = whisper.load_model("base")
        
        # Initialize translation services
        if preferences.translation == TranslationService.MBART:
            self.translator = MBartForConditionalGeneration.from_pretrained("facebook/mbart-large-50-many-to-many-mmt")
            self.translator_tokenizer = MBartTokenizer.from_pretrained("facebook/mbart-large-50-many-to-many-mmt")
        elif preferences.translation == TranslationService.OPUS_MT:
            self.translator = pipeline("translation", model="Helsinki-NLP/opus-mt-en-ROMANCE")
        
        # Initialize summarization services
        if preferences.summarization == SummarizationService.T5:
            self.summarizer = T5ForConditionalGeneration.from_pretrained("t5-small")
            self.summarizer_tokenizer = T5Tokenizer.from_pretrained("t5-small")
        elif preferences.summarization == SummarizationService.BART:
            self.summarizer = BartForConditionalGeneration.from_pretrained("facebook/bart-large-cnn")
            self.summarizer_tokenizer = BartTokenizer.from_pretrained("facebook/bart-large-cnn")
        
        # Initialize keyword extraction services
        if preferences.keyword_extraction == KeywordExtractionService.KEYBERT:
            self.keyword_model = KeyBERT()
        elif preferences.keyword_extraction == KeywordExtractionService.YAKE:
            self.keyword_model = yake.KeywordExtractor()
        elif preferences.keyword_extraction == KeywordExtractionService.RAKE:
            self.keyword_model = rake_nltk.Rake()

        # Initialize general NLP
        self.nlp = spacy.load("en_core_web_sm")
        
        # Initialize premium services if credentials provided
        if tier == ServiceTier.PREMIUM:
            if preferences.transcription == TranscriptionService.WHISPER_API and openai_api_key:
                self.openai_api_key = openai_api_key
            if preferences.translation == TranslationService.AZURE and azure_key:
                self.azure_key = azure_key
            if preferences.summarization == SummarizationService.GPT and openai_api_key:
                self.llm = ChatOpenAI(
                    model_name="gpt-4",
                    temperature=0,
                    api_key=openai_api_key
                )

        # Initialize summarization chain
        self.summary_prompt = PromptTemplate(
            input_variables=["text"],
            template="""
            Analyze the following meeting transcript and provide:
            1. A concise summary of the meeting
            2. Key discussion points
            3. Action items with assignees and deadlines
            4. Decisions made
            5. Required follow-ups with owners

            Transcript:
            {text}

            Format your response in JSON with the following structure:
            {
                "summary": "meeting summary",
                "key_points": ["point 1", "point 2"],
                "action_items": [{"task": "task description", "assignee": "name", "deadline": "date"}],
                "decisions": ["decision 1", "decision 2"],
                "follow_ups": [{"item": "follow-up item", "owner": "name"}]
            }
            """
        )
        self.summarize_chain = load_summarize_chain(
            llm=self.llm,
            chain_type="stuff",
            prompt=self.summary_prompt
        )

    async def transcribe_audio(
        self,
        audio_path: str,
        source_language: Optional[str] = None
    ) -> List[TranscriptSegment]:
        """
        Transcribe audio file to text with timestamps
        Uses Vosk for free tier, Whisper for premium
        """
        if self.tier == ServiceTier.PREMIUM and hasattr(self, 'whisper_model'):
            # Use Whisper for premium tier
            result = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: self.whisper_model.transcribe(
                    audio_path,
                    language=source_language,
                    task="transcribe",
                    verbose=False
                )
            )
            segments = []
            for segment in result["segments"]:
                segments.append(TranscriptSegment(
                    start_time=segment["start"],
                    end_time=segment["end"],
                    text=segment["text"],
                    language=result["language"],
                    confidence=segment["confidence"]
                ))
            return segments
        else:
            # Use Vosk for free tier
            # Load audio with librosa
            audio, sr = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: librosa.load(audio_path, sr=16000)
            )
            
            # Process with Vosk in chunks
            rec = vosk.KaldiRecognizer(self.vosk_model, 16000)
            rec.SetWords(True)
            
            segments = []
            chunk_size = int(sr * 0.1)  # 100ms chunks
            for i in range(0, len(audio), chunk_size):
                chunk = audio[i:i + chunk_size]
                if rec.AcceptWaveform(chunk):
                    result = json.loads(rec.Result())
                    if result.get("result"):
                        words = result["result"]
                        text = " ".join(w["word"] for w in words)
                        segments.append(TranscriptSegment(
                            start_time=i/sr,
                            end_time=(i + len(chunk))/sr,
                            text=text,
                            language=source_language or "en",
                            confidence=sum(w["conf"] for w in words) / len(words)
                        ))
            
            return segments

        segments = []
        for segment in result["segments"]:
            segments.append(TranscriptSegment(
                start_time=segment["start"],
                end_time=segment["end"],
                text=segment["text"],
                language=result["language"],
                confidence=segment["confidence"]
            ))

        return segments

    async def translate_transcript(
        self,
        segments: List[TranscriptSegment],
        target_language: str
    ) -> List[TranscriptSegment]:
        """
        Translate transcript segments to target language
        Uses M-BART for free tier, Azure for premium
        """
        if self.tier == ServiceTier.PREMIUM and self.azure_key:
            # Use Azure Translator for premium tier
            endpoint = "https://api.cognitive.microsofttranslator.com"
            subscription_key = self.azure_key
            region = "your-azure-region"

        headers = {
            "Ocp-Apim-Subscription-Key": subscription_key,
            "Ocp-Apim-Subscription-Region": region,
            "Content-Type": "application/json"
        }

        async with aiohttp.ClientSession() as session:
            for segment in segments:
                params = {
                    "api-version": "3.0",
                    "to": target_language
                }
                
                body = [{
                    "text": segment.text
                }]

                async with session.post(
                    f"{endpoint}/translate",
                    params=params,
                    headers=headers,
                    json=body
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        translated_segments.append(TranscriptSegment(
                            start_time=segment.start_time,
                            end_time=segment.end_time,
                            text=result[0]["translations"][0]["text"],
                            language=target_language,
                            confidence=segment.confidence
                        ))
                    else:
                        # Fall back to original text on translation error
                        translated_segments.append(segment)

        return translated_segments

    async def analyze_transcript(
        self,
        segments: List[TranscriptSegment]
    ) -> TranscriptSummary:
        """
        Generate meeting summary and extract action items
        Uses spaCy & T5 for free tier, GPT-4 for premium
        """
        # Combine all segments into one text
        full_text = " ".join(s.text for s in segments)
        
        if self.tier == ServiceTier.PREMIUM and hasattr(self, 'llm'):
            # Use GPT-4 for premium analysis
            doc = Document(page_content=full_text)
            summary_output = await self.summarize_chain.arun([doc])
            try:
                result = json.loads(summary_output)
                return TranscriptSummary(**result)
            except:
                pass  # Fall back to free tier analysis
        
        # Free tier analysis using spaCy & T5
        try:
            # Generate summary using T5
            inputs = self.summarizer_tokenizer.encode(
                "summarize: " + full_text,
                return_tensors="pt",
                max_length=1024,
                truncation=True
            )
            summary_ids = self.summarizer.generate(
                inputs,
                max_length=150,
                min_length=40,
                length_penalty=2.0,
                num_beams=4
            )
            summary = self.summarizer_tokenizer.decode(
                summary_ids[0],
                skip_special_tokens=True
            )

            # Extract key points using KeyBERT
            keywords = self.keyword_model.extract_keywords(
                full_text,
                keyphrase_ngram_range=(1, 2),
                stop_words="english",
                top_n=5
            )
            key_points = [k[0] for k in keywords]

            # Use spaCy for action items and decisions
            doc = self.nlp(full_text)
            action_items = []
            decisions = []
            follow_ups = []

            for sent in doc.sents:
                # Detect action items (sentences with action verbs and future tense)
                if any(token.dep_ == "ROOT" and token.pos_ == "VERB" for token in sent):
                    if any(token.text.lower() in ["will", "shall", "going to"] for token in sent):
                        # Try to find assignee
                        assignee = None
                        for ent in sent.ents:
                            if ent.label_ == "PERSON":
                                assignee = ent.text
                                break
                        
                        action_items.append({
                            "task": sent.text,
                            "assignee": assignee,
                            "deadline": None  # Free tier doesn't extract dates
                        })

                # Detect decisions (sentences with decision-related words)
                if any(w in sent.text.lower() for w in ["decided", "agreed", "concluded", "resolved"]):
                    decisions.append(sent.text)

                # Detect follow-ups
                if any(w in sent.text.lower() for w in ["follow up", "followup", "follow-up", "track"]):
                    owner = None
                    for ent in sent.ents:
                        if ent.label_ == "PERSON":
                            owner = ent.text
                            break
                    
                    follow_ups.append({
                        "item": sent.text,
                        "owner": owner
                    })

            return TranscriptSummary(
                summary=summary,
                key_points=key_points,
                action_items=action_items,
                decisions=decisions,
                follow_ups=follow_ups
            )

        except Exception as e:
            return TranscriptSummary(
                summary="Error analyzing transcript",
                key_points=[],
                action_items=[],
                decisions=[],
                follow_ups=[]
            )

    async def detect_speakers(
        self,
        segments: List[TranscriptSegment],
        speaker_names: Optional[List[str]] = None
    ) -> List[TranscriptSegment]:
        """
        Detect and label speakers in transcript
        Uses Azure Speaker Recognition API
        """
        # In production, implement speaker diarization
        # For now, return segments unchanged
        return segments
