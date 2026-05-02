document.addEventListener('DOMContentLoaded', () => {
    const genBtn = document.getElementById('gen-plan');
    const planArea = document.getElementById('plan-area');
    const planContent = document.getElementById('plan-content');
    const THREAD_ID = localStorage.getItem('thread_id');

    if (genBtn) {
        genBtn.addEventListener('click', async () => {
            genBtn.textContent = 'Generating...';
            genBtn.disabled = true;
            
            try {
                const res = await fetch('/api/plan/generate', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({ thread_id: THREAD_ID, intent: 'study_plan' })
                });
                const data = await res.json();
                if (planArea && planContent) {
                    planArea.style.display = 'block';
                    planContent.textContent = data.plan;
                }
            } catch (e) { 
                console.error("Study Plan Error:", e);
                alert('Failed to generate plan'); 
            }
            finally { 
                genBtn.textContent = 'Generate My 7-Day Plan'; 
                genBtn.disabled = false;
            }
        });
    }
});
