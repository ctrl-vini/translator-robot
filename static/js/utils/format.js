// Escapes HTML special characters to prevent XSS attacks and ensure safe rendering of user-generated content
export function escapeHtml(texto) {
    const div = document.createElement('div');
    div.textContent = texto ?? '';
    return div.innerHTML;
}
