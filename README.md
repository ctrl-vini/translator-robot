# Tradutor Llama 3 (PT -> EN)

Servidor FastAPI que traduz texto/voz do português para o inglês usando o
Llama 3 local (via Ollama), gera o áudio da tradução (gTTS) e transmite os
resultados em tempo real via WebSocket.

## Como rodar

```bash
pip install -r requirements.txt
# Garanta que o Ollama está rodando com o modelo llama3 baixado:
# ollama pull llama3
python server.py
```

O servidor sobe em `http://0.0.0.0:8000`.
