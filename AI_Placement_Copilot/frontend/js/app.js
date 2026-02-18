// Shared State and Utils
const API_BASE = 'http://localhost:8000/api';

// Generate or retrieve session ID
function getSessionId() {
    let id = localStorage.getItem('session_id');
    if (!id) {
        id = crypto.randomUUID();
        localStorage.setItem('session_id', id);
    }
    return id;
}

const sessionId = getSessionId();

// Chatbot Widget Logic
function initChatbot() {
    const container = document.getElementById('chatbot-container');
    if (!container) return;

    container.innerHTML = `
        <div class="chat-toggle" id="chat-toggle">💬</div>
        <div class="chat-window" id="chat-window">
            <div class="chat-header">
                <span>AI Assistant</span>
                <span style="font-size: 0.8rem; opacity: 0.8; cursor: pointer" id="chat-close">✕</span>
            </div>
            <div class="chat-body" id="chat-messages">
                <div class="chat-message assistant">
                    Hello! I'm here to help you with any questions about your placement journey.
                </div>
            </div>
            <div class="chat-footer">
                <input type="text" class="chat-input" id="chat-input" placeholder="Ask a question..." autocomplete="off">
                <button class="btn btn-primary" id="chat-send">➤</button>
            </div>
        </div>
    `;

    const toggle = document.getElementById('chat-toggle');
    const window = document.getElementById('chat-window');
    const close = document.getElementById('chat-close');
    const input = document.getElementById('chat-input');
    const send = document.getElementById('chat-send');
    const messages = document.getElementById('chat-messages');

    // Toggle logic
    toggle.addEventListener('click', () => {
        window.classList.toggle('open');
        window.classList.contains('open') && input.focus();
    });

    close.addEventListener('click', () => window.classList.remove('open'));

    // Send logic
    async function sendMessage() {
        const text = input.value.trim();
        if (!text) return;

        // User message
        appendMessage(text, 'user');
        input.value = '';

        // API Call
        try {
            const response = await fetch(`${API_BASE}/chat`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message: text, thread_id: sessionId })
            });
            const data = await response.json();
            appendMessage(data.response, 'assistant');
        } catch (error) {
            appendMessage("Sorry, I encountered an error.", 'assistant');
            console.error('Chat error:', error);
        }
    }

    function appendMessage(text, sender) {
        const div = document.createElement('div');
        div.className = `chat-message ${sender}`;
        div.textContent = text;
        messages.appendChild(div);
        messages.scrollTop = messages.scrollHeight;
    }

    send.addEventListener('click', sendMessage);
    input.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendMessage();
    });
}

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initChatbot();
});
