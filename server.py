import uvicorn

from app import config
from app.main import app
from app.utils.network import get_local_ip

if __name__ == "__main__":
    ip_atual = get_local_ip()
    print("\n" + "=" * 55)
    print("Servidor de Tradução Llama 3 Robot Iniciado!")
    print(f"Acesse a interface web em: http://{ip_atual}:{config.PORT}/")
    print("=" * 55 + "\n")

    # host/port vêm do config.py
    uvicorn.run(app, host=config.HOST, port=config.PORT)
