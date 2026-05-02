const API_BASE = '/api';
const THREAD_ID = localStorage.getItem('thread_id') || `user_${Math.random().toString(36).substr(2, 9)}`;
localStorage.setItem('thread_id', THREAD_ID);

document.addEventListener('DOMContentLoaded', () => {
    initChat();
});

function initChat() {
    const toggle = document.getElementById('chat-toggle');
    const window = document.getElementById('chat-window');
    const input = document.getElementById('chat-input');
    const sendBtn = document.getElementById('chat-send');
    const messages = document.getElementById('chat-messages');

    if (!toggle) return;

    toggle.addEventListener('click', () => {
        window.style.display = window.style.display === 'flex' ? 'none' : 'flex';
    });

    sendBtn.addEventListener('click', sendMessage);
    input.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendMessage();
    });

    async function sendMessage() {
        const text = input.value.trim();
        if (!text) return;

        appendMessage(text, 'user');
        input.value = '';

        try {
            const response = await fetch(`${API_BASE}/chat`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message: text, thread_id: THREAD_ID })
            });
            const data = await response.json();
            appendMessage(data.response, 'bot');
        } catch (error) {
            appendMessage('Error reaching the assistant.', 'bot');
        }
    }

    function appendMessage(text, role) {
        const div = document.createElement('div');
        div.className = `message ${role}-message`;
        div.textContent = text;
        messages.appendChild(div);
        messages.scrollTop = messages.scrollHeight;
    }
}
