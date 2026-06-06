import { escapeHtml } from '../utils/format.js';
import { playAudio } from '../services/audio.js';

export function createMonitorCard(log) {
    const div = document.createElement('div');
    div.className = 'log-card';
    div.innerHTML = `
        <span class="time">📡 Recebido às ${escapeHtml(log.time)}</span>
        <span class="text-pt">🇧🇷 ${escapeHtml(log.pt_text)}</span>
        <span class="text-en">🇺🇸 ${escapeHtml(log.en_text)}</span>
        <button class="btn-play">🔊 OUVIR TRADUÇÃO</button>
    `;
    div.querySelector('.btn-play')
        .addEventListener('click', () => playAudio(log.audio_url));
    return div;
}
