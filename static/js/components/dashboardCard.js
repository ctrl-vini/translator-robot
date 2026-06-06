import { escapeHtml } from '../utils/format.js';
import { playAudio } from '../services/audio.js';

export function createDashboardCard(log) {
    const div = document.createElement('div');
    div.className = 'log-entry';
    div.innerHTML = `
        <div>
            <small class="time">${escapeHtml(log.time)}</small><br>
            <span class="text-pt">Português: ${escapeHtml(log.pt_text)}</span>
            <span class="text-en">English: ${escapeHtml(log.en_text)}</span>
        </div>
        <button class="btn-play">▶ OUVIR</button>
    `;
    // Each card has a play button that triggers the audio playback for that specific translation log entry.
    div.querySelector('.btn-play')
        .addEventListener('click', () => playAudio(log.audio_url));
    return div;
}
