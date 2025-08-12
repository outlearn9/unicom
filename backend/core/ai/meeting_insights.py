from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum
from pydantic import BaseModel
import torch
import numpy as np
from transformers import (
    AutoModelForSeq2SeqGeneration,
    AutoTokenizer,
    pipeline,
    MBartForConditionalGeneration,
    MBartTokenizer
)
from sentence_transformers import SentenceTransformer
import spacy
from spacy.language import Language
from spacy_langdetect import LanguageDetector
from indic_transliteration import sanscript
from indic_transliteration.sanscript import transliterate


class Language(str, Enum):
    """Supported languages"""
    ENGLISH = "en"
    HINDI = "hi"
    HINGLISH = "hi-en"
    SPANISH = "es"
    FRENCH = "fr"
    GERMAN = "de"
    JAPANESE = "ja"
    CHINESE = "zh"
    KOREAN = "ko"


class InsightType(str, Enum):
    """Types of meeting insights"""
    SUMMARY = "summary"
    ACTION_ITEMS = "action_items"
    KEY_POINTS = "key_points"
    DECISIONS = "decisions"
    QUESTIONS = "questions"
    FOLLOW_UPS = "follow_ups"
    SENTIMENT = "sentiment"


class ActionItem(BaseModel):
    """Model for action items"""
    task: str
    assignee: Optional[str]
    deadline: Optional[datetime]
    priority: Optional[int]
    context: Optional[str]
    status: str = "pending"


class MeetingQuestion(BaseModel):
    """Model for questions from the meeting"""
    question: str
    answer: Optional[str]
    context: str
    confidence: float
    source_timestamp: Optional[float]


class MeetingInsight(BaseModel):
    """Model for meeting insights"""
    type: InsightType
    content: Any
    confidence: float
    source_segments: List[Dict[str, Any]]
    language: str


class MeetingInsightsProcessor:
    """Advanced processor for meeting insights"""

    def __init__(self, use_gpu: bool = torch.cuda.is_available()):
        self.device = "cuda" if use_gpu else "cpu"
        self._initialize_models()

    def _initialize_models(self):
        """Initialize all required models"""
        # Summarization models
        self.summarizer = pipeline(
            "summarization",
            model="facebook/bart-large-cnn",
            device=self.device
        )
        
        # Translation models
        self.translator = MBartForConditionalGeneration.from_pretrained(
            "facebook/mbart-large-50-many-to-many-mmt"
        ).to(self.device)
        self.translator_tokenizer = MBartTokenizer.from_pretrained(
            "facebook/mbart-large-50-many-to-many-mmt"
        )
        
        # Question answering
        self.qa_model = pipeline(
            "question-answering",
            model="deepset/roberta-base-squad2",
            device=self.device
        )
        
        # Sentence embeddings for semantic search
        self.sentence_encoder = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Language detection and processing
        self.nlp = spacy.load("en_core_web_sm")
        Language.factory("language_detector", func=self._create_lang_detector)
        self.nlp.add_pipe('language_detector', last=True)
        
        # Load multilingual models
        self.multilingual_models = {
            "hi": spacy.load("xx_ent_wiki_sm"),  # for Hindi
            "es": spacy.load("es_core_news_sm"),  # for Spanish
            # Add more language models as needed
        }

    def _create_lang_detector(self, nlp, name):
        """Create a language detector component"""
        return LanguageDetector()

    async def process_transcript(
        self,
        transcript: List[Dict[str, Any]],
        target_language: Optional[str] = None
    ) -> Dict[str, Any]:
        """Process meeting transcript and generate insights"""
        # Detect and handle mixed language content
        processed_segments = await self._process_mixed_language(transcript)
        
        # Translate if needed
        if target_language:
            processed_segments = await self._translate_segments(
                processed_segments,
                target_language
            )
        
        # Generate insights
        insights = {
            "summary": await self._generate_summary(processed_segments),
            "action_items": await self._extract_action_items(processed_segments),
            "key_points": await self._extract_key_points(processed_segments),
            "decisions": await self._extract_decisions(processed_segments),
            "questions": await self._extract_questions(processed_segments),
            "follow_ups": await self._extract_follow_ups(processed_segments),
            "sentiment": await self._analyze_sentiment(processed_segments)
        }
        
        return {
            "processed_transcript": processed_segments,
            "insights": insights
        }

    async def _process_mixed_language(
        self,
        transcript: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Process mixed language content (e.g., Hinglish)"""
        processed_segments = []
        
        for segment in transcript:
            text = segment["text"]
            
            # Detect language
            doc = self.nlp(text)
            detected_lang = doc._.language["language"]
            
            # Handle Hinglish
            if detected_lang == "hi" and any(char in text for char in string.ascii_letters):
                # Convert Hinglish to Devanagari
                devanagari = await self._process_hinglish(text)
                segment["hinglish_original"] = text
                segment["hindi_translation"] = devanagari
                
            segment["detected_language"] = detected_lang
            processed_segments.append(segment)
        
        return processed_segments

    async def _process_hinglish(self, text: str) -> str:
        """Process Hinglish text"""
        # Split into words
        words = text.split()
        processed_words = []
        
        for word in words:
            # Check if word is in English or Hindi
            if any(char in string.ascii_letters for char in word):
                # Transliterate to Devanagari
                hindi_word = transliterate(word, sanscript.ITRANS, sanscript.DEVANAGARI)
                processed_words.append(hindi_word)
            else:
                processed_words.append(word)
        
        return " ".join(processed_words)

    async def _translate_segments(
        self,
        segments: List[Dict[str, Any]],
        target_lang: str
    ) -> List[Dict[str, Any]]:
        """Translate segments to target language"""
        translated_segments = []
        
        for segment in segments:
            source_lang = segment["detected_language"]
            if source_lang != target_lang:
                inputs = self.translator_tokenizer(
                    segment["text"],
                    return_tensors="pt",
                    padding=True
                ).to(self.device)
                
                translated = self.translator.generate(
                    **inputs,
                    forced_bos_token_id=self.translator_tokenizer.lang_code_to_id[target_lang]
                )
                
                segment["original_text"] = segment["text"]
                segment["text"] = self.translator_tokenizer.batch_decode(
                    translated,
                    skip_special_tokens=True
                )[0]
                
            translated_segments.append(segment)
        
        return translated_segments

    async def _generate_summary(
        self,
        segments: List[Dict[str, Any]]
    ) -> MeetingInsight:
        """Generate meeting summary"""
        # Combine text from segments
        full_text = " ".join(s["text"] for s in segments)
        
        # Generate summary
        summary = self.summarizer(
            full_text,
            max_length=150,
            min_length=50,
            do_sample=False
        )[0]["summary_text"]
        
        return MeetingInsight(
            type=InsightType.SUMMARY,
            content=summary,
            confidence=0.9,  # TODO: Calculate actual confidence
            source_segments=segments,
            language=segments[0]["detected_language"]
        )

    async def _extract_action_items(
        self,
        segments: List[Dict[str, Any]]
    ) -> List[ActionItem]:
        """Extract action items from transcript"""
        action_items = []
        
        for segment in segments:
            text = segment["text"]
            
            # Use NLP to identify action items
            doc = self.nlp(text)
            
            # Look for action-related patterns
            for sent in doc.sents:
                if any(action_word in sent.text.lower() for action_word in ["need to", "should", "will", "must"]):
                    # Extract task details
                    task = sent.text
                    assignee = None
                    deadline = None
                    
                    # Look for named entities (potential assignees)
                    for ent in sent.ents:
                        if ent.label_ == "PERSON":
                            assignee = ent.text
                    
                    # Look for dates
                    for ent in sent.ents:
                        if ent.label_ == "DATE":
                            # Convert to datetime
                            try:
                                deadline = datetime.strptime(ent.text, "%Y-%m-%d")
                            except:
                                pass
                    
                    action_items.append(ActionItem(
                        task=task,
                        assignee=assignee,
                        deadline=deadline,
                        context=segment["text"],
                        priority=1  # TODO: Calculate priority
                    ))
        
        return action_items

    async def query_meeting(
        self,
        question: str,
        transcript: List[Dict[str, Any]]
    ) -> List[MeetingQuestion]:
        """Query meeting content using natural language"""
        # Combine segments into context
        context = " ".join(s["text"] for s in transcript)
        
        # Get answer using QA model
        answer = self.qa_model(
            question=question,
            context=context
        )
        
        # Find source segment
        source_segment = None
        source_timestamp = None
        for segment in transcript:
            if answer["answer"] in segment["text"]:
                source_segment = segment
                source_timestamp = segment.get("start_time")
                break
        
        return [MeetingQuestion(
            question=question,
            answer=answer["answer"],
            context=source_segment["text"] if source_segment else "",
            confidence=answer["score"],
            source_timestamp=source_timestamp
        )]

    async def search_similar_content(
        self,
        query: str,
        transcript: List[Dict[str, Any]],
        threshold: float = 0.7
    ) -> List[Dict[str, Any]]:
        """Search for similar content in the meeting"""
        # Encode query
        query_embedding = self.sentence_encoder.encode(query)
        
        # Encode all segments
        segment_embeddings = self.sentence_encoder.encode(
            [s["text"] for s in transcript]
        )
        
        # Calculate similarities
        similarities = torch.nn.functional.cosine_similarity(
            torch.tensor(query_embedding).unsqueeze(0),
            torch.tensor(segment_embeddings)
        )
        
        # Get matching segments
        matches = []
        for i, similarity in enumerate(similarities):
            if similarity > threshold:
                matches.append({
                    "segment": transcript[i],
                    "similarity": similarity.item()
                })
        
        return sorted(matches, key=lambda x: x["similarity"], reverse=True)
