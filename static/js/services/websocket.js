export function connectWebSocket({ onMessage, onStatus, onConnect }) {
    function connect() {
        // Uses the same host and port as the web page, but with ws:// protocol for WebSocket connection.
        const url = `ws://${location.host}/ws`;
        const ws = new WebSocket(url);

        ws.onopen = () => {
            console.log('[WS] Connected to', url);
            onStatus?.('connected', '🟢 Conectado - Aguardando traduções');
            onConnect?.();
        };

        ws.onmessage = (event) => {
            try {
                onMessage?.(JSON.parse(event.data));
            } catch (e) {
                console.error('[WS] Error parsing message:', e, 'Raw data:', event.data);
            }
        };

        ws.onclose = (ev) => {
            console.warn('[WS] Connection closed. Code:', ev.code);
            onStatus?.('error', '🔴 Conexão fechada!');
            setTimeout(connect, 3000);
        };

        ws.onerror = () => {
            console.error('[WS] Error occurred');
            onStatus?.('error', '🔴 Erro de conexão! Reconectando...');
            ws.close();
        };
    }

    connect();
}
