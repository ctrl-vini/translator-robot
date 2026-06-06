import os

# Root diretory from the project
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Folder where static files (HTML, CSS, JS) are stored
STATIC_DIR = os.path.join(BASE_DIR, "static")

# Folder where generated audio files (MP3) are stored
AUDIO_DIR = os.path.join(STATIC_DIR, "audios")

# Folder where HTML templates are stored (can be the same as BASE_DIR or a subfolder)
TEMPLATES_DIR = BASE_DIR

# Server configurations
HOST = "0.0.0.0"
PORT = 8000

# Lang model configuration
OLLAMA_MODEL = "llama3"

# Audio configurations
SAMPLING_RATE = 8000           # in Hz (8kHz is enough for voice recognition and TTS)
BIT_DEPTH = 2                  # bytes (16-bit PCM)
TTS_LANGUAGE = "en"            # language for text-to-speech (can be "en", "pt", etc. depending on the TTS engine)
VOICE_LANGUAGE = "pt-BR"       # language for voice recognition (can be "pt-BR", "en-US", etc.)
AUDIO_FILE = "translation.mp3" # file name for the generated audio translation

# Ensure the static directory exists
os.makedirs(STATIC_DIR, exist_ok=True)
