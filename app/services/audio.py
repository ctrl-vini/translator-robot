import os

from gtts import gTTS
import speech_recognition as sr

from app import config


def generate_audio(text: str) -> str:
    """Generate an audio file from the translated text and return its URL."""
    path = os.path.join(config.AUDIO_DIR, f"{config.AUDIO_FILE}-{hash(text) % 1000000}.mp3")
    tts = gTTS(text=text, lang=config.TTS_LANGUAGE)
    tts.save(path)
    return f"/static/audios/{os.path.basename(path)}"


def recognize_speech(audio_bytes: bytes) -> str:
    """Convert raw PCM bytes (16-bit) to text via speech recognition."""
    recognizer = sr.Recognizer()
    audio_data = sr.AudioData(
        audio_bytes,
        config.SAMPLING_RATE,
        config.BIT_DEPTH,
    )
    return recognizer.recognize_google(audio_data, language=config.VOICE_LANGUAGE)
