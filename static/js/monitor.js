import { connectWebSocket } from './services/websocket.js';
import { createStatusBar } from './components/statusBar.js';
import { createMonitorCard } from './components/monitorCard.js';

const container = document.getElementById('log-container');
const refreshStatus = createStatusBar(document.getElementById('status-ws'));

const PLACEHOLDER = '<p class="placeholder">Aguardando dados do hardware...</p>';

function addLog(log) {
    const placeholder = container.querySelector('.placeholder');
    if (placeholder) placeholder.remove();
    container.insertBefore(createMonitorCard(log), container.firstChild);
}

connectWebSocket({
    onStatus: refreshStatus,
    onConnect: () => { container.innerHTML = PLACEHOLDER; },
    onMessage: (log) => {
        if (log.tipo === 'audio') return;
        addLog(log);
    },
});
