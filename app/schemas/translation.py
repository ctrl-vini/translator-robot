from pydantic import BaseModel


class ReceivedText(BaseModel):
    pt_text: str


class TranslatedResponse(BaseModel):
    en_text: str
    audio_url: str
