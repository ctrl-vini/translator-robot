from datetime import datetime

import ollama

from app import config
from app.core.websocket_manager import wsManager
from app.services.audio import generate_audio

# in memory storage for translation history (could be replaced with a database in the future)
translation_history: list[dict] = []


def translate_text(pt_text: str) -> str:
    """Translate Portuguese text to English using the Ollama model and return only the translation."""
    prompt = f"Translate to English. Provide ONLY the translation: {pt_text}"
    response = ollama.generate(model=config.OLLAMA_MODEL, prompt=prompt)
    return response["response"].strip()


async def translate_and_notify(pt_text: str, origin: str) -> dict:
    """Process the translation and notify all connected clients in real-time via WebSocket."""
    try:
        print(f"\n[IA] Processando tradução para: '{pt_text}' (origem: {origin})")

        pt_text = translate_text(pt_text)
        audio_url = generate_audio(pt_text)

        new_item = {
            "time": datetime.now().strftime("%H:%M:%S"),
            "pt_text": pt_text,
            "en_text": pt_text,
            "audio_url": audio_url,
        }
        translation_history.append(new_item)

        # Broadcast the new translation to all connected WebSocket clients
        await wsManager.broadcast(new_item)

        print(f"[IA] Traduzido: {pt_text}")
        return {"pt_text": pt_text, "audio_url": audio_url}

    except Exception as e:
        print(f"[ERROR] Failure in translation by Ollama: {e}")
        return {"error": str(e), "pt_text": "Error in translation!"}
