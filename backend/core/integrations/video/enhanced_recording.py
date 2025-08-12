from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum
from pydantic import BaseModel
import asyncio
import os
from pathlib import Path
import torch
import torchaudio
import numpy as np


class AudioQuality(str, Enum):
    """Audio quality presets"""
    HIGH = "high"      # 48kHz, 32-bit
    MEDIUM = "medium"  # 44.1kHz, 24-bit
    LOW = "low"       # 16kHz, 16-bit


class TranscriptionEngine(str, Enum):
    """Available transcription engines"""
    WHISPER = "whisper"
    VOSK = "vosk"
    WAV2VEC2 = "wav2vec2"
    SPEECHBRAIN = "speechbrain"


class KeywordEngine(str, Enum):
    """Available keyword extraction engines"""
    KEYBERT = "keybert"
    YAKE = "yake"
    RAKE = "rake"
    SPACY = "spacy"


class SpeakerInfo(BaseModel):
    """Information about a speaker"""
    id: str
    name: Optional[str]
    speaking_time: float
    segments: List[Dict[str, Any]]
    confidence: float


class TranscriptSegment(BaseModel):
    """A segment of transcribed text"""
    start_time: float
    end_time: float
    text: str
    speaker: Optional[str]
    confidence: float
    language: str


class RecordingMetadata(BaseModel):
    """Metadata for a recording"""
    duration: float
    sample_rate: int
    channels: int
    format: str
    bit_depth: int
    file_size: int
    creation_date: datetime
    modification_date: datetime


class EnhancedRecordingProcessor:
    """Enhanced processor for meeting recordings"""

    def __init__(
        self,
        transcription_engine: TranscriptionEngine = TranscriptionEngine.WHISPER,
        keyword_engine: KeywordEngine = KeywordEngine.KEYBERT,
        audio_quality: AudioQuality = AudioQuality.HIGH,
        cache_dir: Optional[str] = None
    ):
        self.transcription_engine = transcription_engine
        self.keyword_engine = keyword_engine
        self.audio_quality = audio_quality
        self.cache_dir = Path(cache_dir) if cache_dir else Path.home() / ".recording_cache"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self._initialize_engines()

    def _initialize_engines(self):
        """Initialize all processing engines"""
        # Initialize transcription engine
        if self.transcription_engine == TranscriptionEngine.WHISPER:
            import whisper
            self.transcriber = whisper.load_model("base")
        elif self.transcription_engine == TranscriptionEngine.VOSK:
            import vosk
            self.transcriber = vosk.Model("models/vosk-model-small-en")
        elif self.transcription_engine == TranscriptionEngine.WAV2VEC2:
            from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
            self.transcriber = Wav2Vec2ForCTC.from_pretrained("facebook/wav2vec2-base-960h")
            self.processor = Wav2Vec2Processor.from_pretrained("facebook/wav2vec2-base-960h")
        elif self.transcription_engine == TranscriptionEngine.SPEECHBRAIN:
            from speechbrain.pretrained import EncoderDecoderASR
            self.transcriber = EncoderDecoderASR.from_hparams(
                source="speechbrain/asr-transformer-transformerlm-librispeech"
            )

        # Initialize speaker diarization
        from pyannote.audio import Pipeline
        self.diarization = Pipeline.from_pretrained("pyannote/speaker-diarization")

        # Initialize voice analysis
        from resemblyzer import VoiceEncoder
        self.voice_encoder = VoiceEncoder()

        # Initialize keyword extraction
        if self.keyword_engine == KeywordEngine.KEYBERT:
            from keybert import KeyBERT
            self.keyword_extractor = KeyBERT()
        elif self.keyword_engine == KeywordEngine.YAKE:
            import yake
            self.keyword_extractor = yake.KeywordExtractor()
        elif self.keyword_engine == KeywordEngine.RAKE:
            import rake_nltk
            self.keyword_extractor = rake_nltk.Rake()
        else:
            import spacy
            self.keyword_extractor = spacy.load("en_core_web_sm")

    async def process_recording(
        self,
        audio_path: str,
        output_dir: Optional[str] = None,
        speaker_names: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Process a meeting recording"""
        # Create output directory
        output_dir = Path(output_dir) if output_dir else self.cache_dir / "processed"
        output_dir.mkdir(parents=True, exist_ok=True)

        # Load and preprocess audio
        audio, metadata = await self._load_and_preprocess_audio(audio_path)
        
        # Perform speaker diarization
        speakers = await self._perform_diarization(audio)
        
        # Transcribe audio
        transcription = await self._transcribe_audio(audio, speakers)
        
        # Extract keywords and topics
        keywords = await self._extract_keywords(transcription)
        
        # Analyze voices
        voice_analysis = await self._analyze_voices(audio, speakers)
        
        # Generate summary
        summary = await self._generate_summary(transcription)
        
        # Save processed data
        output = {
            "metadata": metadata,
            "transcription": transcription,
            "speakers": speakers,
            "keywords": keywords,
            "voice_analysis": voice_analysis,
            "summary": summary
        }
        
        await self._save_processed_data(output, output_dir)
        return output

    async def _load_and_preprocess_audio(
        self,
        audio_path: str
    ) -> tuple[torch.Tensor, RecordingMetadata]:
        """Load and preprocess audio file"""
        # Load audio
        waveform, sample_rate = torchaudio.load(audio_path)
        
        # Get metadata
        file_stats = os.stat(audio_path)
        metadata = RecordingMetadata(
            duration=waveform.size(1) / sample_rate,
            sample_rate=sample_rate,
            channels=waveform.size(0),
            format=audio_path.split(".")[-1],
            bit_depth=16,  # TODO: Detect actual bit depth
            file_size=file_stats.st_size,
            creation_date=datetime.fromtimestamp(file_stats.st_ctime),
            modification_date=datetime.fromtimestamp(file_stats.st_mtime)
        )
        
        # Preprocess based on quality settings
        if self.audio_quality == AudioQuality.HIGH:
            target_sr = 48000
            target_depth = 32
        elif self.audio_quality == AudioQuality.MEDIUM:
            target_sr = 44100
            target_depth = 24
        else:
            target_sr = 16000
            target_depth = 16
        
        # Resample if needed
        if sample_rate != target_sr:
            resampler = torchaudio.transforms.Resample(sample_rate, target_sr)
            waveform = resampler(waveform)
        
        return waveform, metadata

    async def _perform_diarization(
        self,
        audio: torch.Tensor
    ) -> List[SpeakerInfo]:
        """Perform speaker diarization"""
        # Run diarization
        diarization = self.diarization(audio)
        
        # Process results
        speakers = {}
        for turn, _, speaker in diarization.itertracks(yield_label=True):
            if speaker not in speakers:
                speakers[speaker] = {
                    "id": speaker,
                    "speaking_time": 0,
                    "segments": [],
                    "confidence": 1.0
                }
            
            speakers[speaker]["speaking_time"] += turn.end - turn.start
            speakers[speaker]["segments"].append({
                "start": turn.start,
                "end": turn.end
            })
        
        return [SpeakerInfo(**info) for info in speakers.values()]

    async def _transcribe_audio(
        self,
        audio: torch.Tensor,
        speakers: List[SpeakerInfo]
    ) -> List[TranscriptSegment]:
        """Transcribe audio with speaker attribution"""
        transcription = []
        
        if self.transcription_engine == TranscriptionEngine.WHISPER:
            result = self.transcriber.transcribe(audio)
            for segment in result["segments"]:
                # Find corresponding speaker
                speaker = self._find_speaker_for_segment(
                    segment["start"],
                    segment["end"],
                    speakers
                )
                
                transcription.append(TranscriptSegment(
                    start_time=segment["start"],
                    end_time=segment["end"],
                    text=segment["text"],
                    speaker=speaker.id if speaker else None,
                    confidence=segment.get("confidence", 0.0),
                    language=result.get("language", "en")
                ))
        
        # Handle other engines similarly...
        
        return transcription

    async def _extract_keywords(
        self,
        transcription: List[TranscriptSegment]
    ) -> List[Dict[str, Any]]:
        """Extract keywords and topics"""
        full_text = " ".join(segment.text for segment in transcription)
        
        if self.keyword_engine == KeywordEngine.KEYBERT:
            keywords = self.keyword_extractor.extract_keywords(full_text)
            return [{"keyword": k, "score": s} for k, s in keywords]
        elif self.keyword_engine == KeywordEngine.YAKE:
            keywords = self.keyword_extractor.extract_keywords(full_text)
            return [{"keyword": k, "score": s} for k, s in keywords]
        # Handle other engines...
        
        return []

    async def _analyze_voices(
        self,
        audio: torch.Tensor,
        speakers: List[SpeakerInfo]
    ) -> Dict[str, Any]:
        """Analyze voice characteristics"""
        analysis = {}
        
        for speaker in speakers:
            # Extract speaker segments
            speaker_audio = self._extract_speaker_audio(audio, speaker.segments)
            
            # Generate voice embedding
            embedding = self.voice_encoder.embed_utterance(speaker_audio)
            
            analysis[speaker.id] = {
                "embedding": embedding.tolist(),
                "pitch": self._analyze_pitch(speaker_audio),
                "energy": self._analyze_energy(speaker_audio),
                "speaking_rate": self._analyze_speaking_rate(speaker_audio)
            }
        
        return analysis

    def _find_speaker_for_segment(
        self,
        start: float,
        end: float,
        speakers: List[SpeakerInfo]
    ) -> Optional[SpeakerInfo]:
        """Find which speaker was talking during a segment"""
        for speaker in speakers:
            for segment in speaker.segments:
                if (segment["start"] <= start <= segment["end"] or
                    segment["start"] <= end <= segment["end"]):
                    return speaker
        return None

    async def _save_processed_data(
        self,
        data: Dict[str, Any],
        output_dir: Path
    ):
        """Save processed data to files"""
        # Save transcription
        transcript_path = output_dir / "transcript.json"
        with open(transcript_path, "w") as f:
            json.dump([t.dict() for t in data["transcription"]], f, indent=2)
        
        # Save other data
        metadata_path = output_dir / "metadata.json"
        with open(metadata_path, "w") as f:
            json.dump({
                "metadata": data["metadata"].dict(),
                "speakers": [s.dict() for s in data["speakers"]],
                "keywords": data["keywords"],
                "voice_analysis": data["voice_analysis"],
                "summary": data["summary"]
            }, f, indent=2)
