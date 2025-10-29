"""
Speech processing module using Vosk for offline speech recognition
Analyzes pronunciation accuracy for English learners
"""

import json
import wave
import os
from typing import Dict, List, Any, Optional
import numpy as np

# Vosk imports
from vosk import Model, KaldiRecognizer

# Audio processing
import soundfile as sf

# WER calculation
from jiwer import wer


class SpeechProcessor:
    """Process audio files and analyze pronunciation accuracy"""

    def __init__(self, model_path: str = "models/vosk-en-us"):
        """
        Initialize speech processor with Vosk model

        Args:
            model_path: Path to Vosk model directory

        Raises:
            FileNotFoundError: If model path doesn't exist
        """
        if not os.path.exists(model_path):
            raise FileNotFoundError(
                f"Vosk model not found at {model_path}. "
                "Please download a model from https://alphacephei.com/vosk/models"
            )

        print(f"Loading Vosk model from {model_path}...")
        self.model = Model(model_path)
        print("Model loaded successfully!")

        # Supported sample rates
        self.supported_sample_rates = [8000, 16000, 32000, 48000]

    def process_audio(
        self,
        audio_path: str,
        target_sentence: str
    ) -> Dict[str, Any]:
        """
        Process audio file and analyze pronunciation

        Args:
            audio_path: Path to audio file
            target_sentence: Expected sentence text

        Returns:
            Dictionary containing:
                - recognized_text: Full transcription
                - recognized_words: List of word analysis
                - wer: Word Error Rate (0-1)
                - score: Accuracy score (0-100)
                - target_sentence: Original target
        """
        # Load and preprocess audio
        audio_data, sample_rate = self._load_audio(audio_path)

        # Perform speech recognition
        recognition_result = self._recognize_speech(audio_data, sample_rate)

        # Analyze pronunciation accuracy
        analysis = self._analyze_pronunciation(
            recognition_result,
            target_sentence
        )

        return analysis

    def _load_audio(self, audio_path: str) -> tuple:
        """
        Load audio file and convert to appropriate format

        Args:
            audio_path: Path to audio file

        Returns:
            Tuple of (audio_data, sample_rate)
        """
        # Read audio file
        audio_data, sample_rate = sf.read(audio_path)

        # Convert stereo to mono if necessary
        if len(audio_data.shape) > 1:
            audio_data = np.mean(audio_data, axis=1)

        # Convert to 16-bit PCM
        if audio_data.dtype != np.int16:
            audio_data = (audio_data * 32767).astype(np.int16)

        # Resample if needed (Vosk prefers 16kHz)
        if sample_rate not in self.supported_sample_rates:
            # Use 16kHz as default
            target_rate = 16000
            print(f"Resampling from {sample_rate}Hz to {target_rate}Hz")
            # Simple resampling (for production, use scipy.signal.resample)
            ratio = target_rate / sample_rate
            new_length = int(len(audio_data) * ratio)
            audio_data = np.interp(
                np.linspace(0, len(audio_data), new_length),
                np.arange(len(audio_data)),
                audio_data
            ).astype(np.int16)
            sample_rate = target_rate

        return audio_data, sample_rate

    def _recognize_speech(
        self,
        audio_data: np.ndarray,
        sample_rate: int
    ) -> Dict[str, Any]:
        """
        Perform speech recognition using Vosk

        Args:
            audio_data: Audio samples as numpy array
            sample_rate: Sample rate in Hz

        Returns:
            Recognition result dictionary
        """
        # Create recognizer
        recognizer = KaldiRecognizer(self.model, sample_rate)
        recognizer.SetWords(True)  # Enable word-level timestamps

        # Convert numpy array to bytes
        audio_bytes = audio_data.tobytes()

        # Process audio
        recognizer.AcceptWaveform(audio_bytes)

        # Get final result
        result = json.loads(recognizer.FinalResult())

        return result

    def _analyze_pronunciation(
        self,
        recognition_result: Dict[str, Any],
        target_sentence: str
    ) -> Dict[str, Any]:
        """
        Analyze pronunciation accuracy by comparing recognized text with target

        Args:
            recognition_result: Vosk recognition output
            target_sentence: Expected sentence

        Returns:
            Analysis dictionary with scores and word-level details
        """
        # Extract recognized text
        recognized_text = recognition_result.get('text', '').strip()

        # Extract word-level information
        recognized_words_raw = recognition_result.get('result', [])

        # Prepare target words (lowercase, no punctuation)
        target_words = self._normalize_text(target_sentence).split()

        # Prepare recognized words
        recognized_words_text = self._normalize_text(recognized_text).split()

        # Calculate WER (Word Error Rate)
        if target_sentence.strip():
            wer_score = wer(target_sentence, recognized_text)
        else:
            wer_score = 1.0

        # Calculate accuracy score (0-100)
        score = max(0, (1 - wer_score) * 100)

        # Match recognized words with target words
        word_analysis = self._match_words(
            recognized_words_raw,
            target_words,
            recognized_words_text
        )

        return {
            'recognized_text': recognized_text,
            'recognized_words': word_analysis,
            'wer': round(wer_score, 3),
            'score': round(score, 1),
            'target_sentence': target_sentence,
            'word_count': len(target_words)
        }

    def _match_words(
        self,
        recognized_words_raw: List[Dict],
        target_words: List[str],
        recognized_words_text: List[str]
    ) -> List[Dict[str, Any]]:
        """
        Match recognized words with target words and extract details

        Args:
            recognized_words_raw: Raw word data from Vosk
            target_words: Expected words
            recognized_words_text: Recognized words as text list

        Returns:
            List of word analysis dictionaries
        """
        word_analysis = []

        for word_data in recognized_words_raw:
            word = word_data.get('word', '')
            confidence = word_data.get('conf', 0.0)
            start = word_data.get('start', 0.0)
            end = word_data.get('end', 0.0)

            # Check if word matches target
            matched = word.lower() in [w.lower() for w in target_words]

            word_analysis.append({
                'word': word,
                'confidence': round(confidence, 3),
                'start': round(start, 2),
                'end': round(end, 2),
                'matched': matched
            })

        return word_analysis

    def _normalize_text(self, text: str) -> str:
        """
        Normalize text for comparison (lowercase, remove punctuation)

        Args:
            text: Input text

        Returns:
            Normalized text
        """
        # Convert to lowercase
        text = text.lower()

        # Remove punctuation
        punctuation = '.,!?;:\'"()-'
        for p in punctuation:
            text = text.replace(p, '')

        # Remove extra spaces
        text = ' '.join(text.split())

        return text

    def cleanup(self, audio_path: str) -> None:
        """
        Remove temporary audio file

        Args:
            audio_path: Path to audio file to delete
        """
        try:
            if os.path.exists(audio_path):
                os.remove(audio_path)
        except Exception as e:
            print(f"Warning: Could not delete {audio_path}: {e}")
