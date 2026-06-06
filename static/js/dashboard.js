import { connectWebSocket } from './services/websocket.js';
import { createStatusBar } from './components/statusBar.js';
import { createDashboardCard } from './components/dashboardCard.js';

const container = document.getElementById('log-container');
const refreshStatus = createStatusBar(document.getElementById('status-ws'));

function adicionarLog(log) {
    container.insertBefore(createDashboardCard(log), container.firstChild);
}

connectWebSocket({
    onStatus: refreshStatus,
    onConnect: () => { container.innerHTML = ''; },
    onMessage: (log) => {
        if (log.type === 'audio') return;
        adicionarLog(log);
    },
});
