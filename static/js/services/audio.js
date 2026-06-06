export function playAudio(url) {
    if (!url) {
        alert('Nenhum áudio disponível ainda.');
        return;
    }

    // The timestamp is added to the URL to prevent caching issues, ensuring the audio plays every time.
    const font = url.includes('?') ? url : `${url}?t=${Date.now()}`;
    new Audio(font).play().catch((e) => console.error('[Áudio] Error playing audio:', e));}
