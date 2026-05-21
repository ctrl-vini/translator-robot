import ollama
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import os
import socket
from datetime import datetime
from gtts import gTTS
import speech_recognition as sr

app = FastAPI()

if not os.path.exists("static"):
    os.makedirs("static")

app.mount("/static", StaticFiles(directory="static"), name="static")

historico_traducoes = []

# --- GERENCIADOR WEBSOCKET ---
class GerenciadorWS:
    def __init__(self):
        self.clientes: list[WebSocket] = []

    async def conectar(self, ws: WebSocket):
        await ws.accept()
        self.clientes.append(ws)

    def desconectar(self, ws: WebSocket):
        if ws in self.clientes:
            self.clientes.remove(ws)

    async def broadcast(self, dados: dict):
        """Envia para todos os clientes conectados."""
        desconectados = []
        for cliente in self.clientes:
            try:
                await cliente.send_json(dados)
            except Exception:
                desconectados.append(cliente)
        for c in desconectados:
            self.clientes.remove(c)

gerenciador = GerenciadorWS()

class TextoRecebido(BaseModel):
    texto_pt: str

# --- FUNÇÃO PARA DESCOBRIR O IP AUTOMATICAMENTE ---
def obter_ip_local():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('8.8.8.8', 1))
        ip_detectado = s.getsockname()[0]
    except Exception:
        ip_detectado = '127.0.0.1'
    finally:
        s.close()
    return ip_detectado

# --- ROTAS DE PÁGINAS (Com Injeção Dinâmica de IP) ---
@app.get("/", response_class=HTMLResponse)
async def home():
    meu_ip = obter_ip_local()
    if os.path.exists("index.html"):
        with open("index.html", "r", encoding="utf-8") as f:
            return f.read().replace("{{IP_DINAMICO}}", meu_ip)
    return "Erro: Arquivo index.html não encontrado."

@app.get("/mobile", response_class=HTMLResponse)
async def mobile():
    meu_ip = obter_ip_local()
    if os.path.exists("mobile.html"):
        with open("mobile.html", "r", encoding="utf-8") as f:
            return f.read().replace("{{IP_DINAMICO}}", meu_ip)
    return "Erro: Arquivo mobile.html não encontrado."

@app.get("/historico")
async def obter_historico():
    return historico_traducoes[-10:]

# --- ROTA WEBSOCKET ---
@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await gerenciador.conectar(ws)
    # Ao conectar, envia o histórico existente de uma vez
    for item in historico_traducoes[-10:]:
        await ws.send_json(item)
    try:
        while True:
            # Mantém a conexão viva aguardando mensagens (ping/pong do cliente)
            await ws.receive_text()
    except WebSocketDisconnect:
        gerenciador.desconectar(ws)

# --- FUNÇÃO CENTRAL DE TRADUÇÃO (Reutilizável) ---
async def executar_traducao(texto_pt: str, origem: str):
    try:
        print(f"\n[IA] Processando via {origem}: {texto_pt}")

        prompt_ia = f"Translate to English. Provide ONLY the translation: {texto_pt}"
        response = ollama.generate(model='llama3', prompt=prompt_ia)
        texto_en = response['response'].strip()

        audio_path = os.path.join("static", "traducao.mp3")
        tts = gTTS(text=texto_en, lang='en')
        tts.save(audio_path)

        agora = datetime.now().strftime("%H:%M:%S")
        novo_item = {
            "hora":      agora,
            "texto_pt":  texto_pt,
            "texto_en":  texto_en,
            "audio_url": "/static/traducao.mp3",
        }
        historico_traducoes.append(novo_item)
 
        # Notifica todos os clientes conectados em tempo real
        await gerenciador.broadcast(novo_item)

        print(f"[IA] Traduzido: {texto_en}")
        return {"texto_en": texto_en, "audio_url": "/static/traducao.mp3"}

    except Exception as e:
        print(f"Erro na IA: {e}")
        return {"erro": str(e), "texto_en": "Erro na traducao."}

# --- ROTA 1: TRADUÇÃO VIA TEXTO (Carrossel OLED) ---
@app.post("/traduzir_voz")
async def traduzir_voz(dados: TextoRecebido):
    return await executar_traducao(dados.texto_pt, "Texto")

# --- ROTA 2: TRADUÇÃO VIA VOZ (Microfone I2S) ---
@app.post("/traduzir_audio")
async def traduzir_audio(request: Request):
    try:
        # Recebe o arquivo WAV bruto da Franzininho
        audio_bytes = await request.body()
        wav_path = "temp_recebido.wav"
        
        with open(wav_path, "wb") as f:
            f.write(audio_bytes)
            
        print("\n[🎙️] Áudio recebido. Iniciando reconhecimento...")
        
        # Reconhecimento de Voz usando API do Google
        recognizer = sr.Recognizer()
        with sr.AudioFile(wav_path) as source:
            audio_data = recognizer.record(source)
            texto_pt = recognizer.recognize_google(audio_data, language="pt-BR")
            
        print(f"[✅] Voz detectada: '{texto_pt}'")
        
        # Manda para o fluxo padrão de tradução e WebSockets
        return await executar_traducao(texto_pt, "Voz")

    except sr.UnknownValueError:
        print("[ERRO] Áudio inaudível ou fala não reconhecida.")
        return {"texto_en": "Nao entendi."}
    except Exception as e:
        print(f"[ERRO] Falha no processamento de áudio: {e}")
        return {"texto_en": "Erro no servidor de voz"}


if __name__ == "__main__":
    import uvicorn
    ip_atual = obter_ip_local()
    print("\n" + "="*55)
    print("   SERVIDOR LLAMA 3 COM WEBSOCKETS E RECONHECIMENTO DE VOZ")
    print(f"   IP Dinâmico: {ip_atual}")
    print("="*55 + "\n")
    uvicorn.run(app, host="0.0.0.0", port=8000)