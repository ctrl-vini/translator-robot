from fastapi import APIRouter, Request
import speech_recognition as sr

from app.schemas.translation import ReceivedText
from app.services.audio import recognize_speech
from app.services.translation import translate_and_notify, translation_history

router = APIRouter(tags=["translation"])


@router.get("/history")
async def get_history():
    """Endpoint to retrieve the last 10 translations from the in-memory history."""
    return translation_history[-10:]


@router.post("/translate-speech")
async def translate_speech(data: ReceivedText):
    """Endpoint to translate text."""
    return await translate_and_notify(data.pt_text, "Texto")


@router.post("/translate-audio")
async def translate_audio(request: Request):
    """Endpoint to translate audio."""
    try:
        audio_bytes = await request.body()
        print(f"\n[🎙️] Áudio recebido ({len(audio_bytes)} bytes). Iniciando reconhecimento...")

        pt_text = recognize_speech(audio_bytes)
        print(f"[✅] Voz detectada: '{pt_text}'")

        return await translate_and_notify(pt_text, "Voz")

    except sr.UnknownValueError:
        print("[ERRO] Áudio inaudível ou fala não reconhecida.")
        return {"en_text": "Nao entendi."}
    except Exception as e:
        print(f"[ERRO] Falha no processamento de áudio: {e}")
        return {"en_text": "Erro no servidor de voz"}
