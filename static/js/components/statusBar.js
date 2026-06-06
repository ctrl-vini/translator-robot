export function createStatusBar(element) {
    return function refresh(type, text) {
        element.className = 'ws-' + type;
        element.textContent = text;
    };
}
