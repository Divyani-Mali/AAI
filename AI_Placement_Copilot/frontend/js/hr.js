document.addEventListener('DOMContentLoaded', () => {
    const log = document.getElementById('interview-log');
    const input = document.getElementById('hr-input');
    const send = document.getElementById('hr-send');
    const THREAD_ID = localStorage.getItem('thread_id');

    if (send) {
        send.addEventListener('click', async () => {
            const msg = input.value.trim();
            if(!msg) return;

            append(msg, 'user');
            input.value = '';

            try {
                const res = await fetch('/api/chat', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({ 
                        message: msg, 
                        thread_id: THREAD_ID,
                        intent: 'hr_interview' // Explicitly set intent if possible, or handle in backend
                    })
                });
                const data = await res.json();
                append(data.response, 'bot');
            } catch (e) { 
                console.error("HR Interview Error:", e);
                append('Error in interview session.', 'bot'); 
            }
        });
    }

    function append(txt, role) {
        const d = document.createElement('div');
        d.className = `message ${role}-message`;
        d.textContent = txt;
        log.appendChild(d);
        log.scrollTop = log.scrollHeight;
    }

    // Allow Enter key to send
    input.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') send.click();
    });
});
