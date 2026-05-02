document.addEventListener('DOMContentLoaded', () => {
    const uploadZone = document.getElementById('upload-zone');
    const fileInput = document.getElementById('resume-file');
    const analyzeBtn = document.getElementById('analyze-btn');
    const roleInput = document.getElementById('target-role');
    const resultsDiv = document.getElementById('results');

    let selectedFile = null;

    uploadZone.addEventListener('click', () => fileInput.click());
    
    fileInput.addEventListener('change', (e) => {
        selectedFile = e.target.files[0];
        uploadZone.textContent = `Selected: ${selectedFile.name}`;
    });

    analyzeBtn.addEventListener('click', async () => {
        if (!selectedFile) return alert('Please upload a resume first');
        
        analyzeBtn.textContent = 'Analysing...';
        analyzeBtn.disabled = true;

        try {
            // 1. Upload
            const formData = new FormData();
            formData.append('file', selectedFile);
            formData.append('thread_id', localStorage.getItem('thread_id'));

            await fetch('/api/resume/upload', {
                method: 'POST',
                body: formData
            });

            // 2. Analyze
            const response = await fetch('/api/resume/analyze', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    job_role: roleInput.value || 'Software Engineer',
                    thread_id: localStorage.getItem('thread_id')
                })
            });
            const data = await response.json();
            
            displayResults(data);
        } catch (error) {
            console.error(error);
            alert('Analysis failed. Check console.');
        } finally {
            analyzeBtn.textContent = 'Start Analysis';
            analyzeBtn.disabled = false;
        }
    });

    function displayResults(data) {
        resultsDiv.style.display = 'block';
        document.getElementById('critique-text').innerHTML = data.critique.replace(/\n/g, '<br>');
        
        const skillsContainer = document.getElementById('skills-list');
        skillsContainer.innerHTML = (data.resume_skills || []).map(s => `<span class="skill-badge">${s}</span>`).join('');
        
        const missingContainer = document.getElementById('missing-list');
        const missing = [...(data.missing_skills || []), ...(data.weak_skills || [])];
        missingContainer.innerHTML = missing.map(s => `<span class="skill-badge" style="background: rgba(239, 68, 68, 0.2); color: #fca5a5;">${s}</span>`).join('');
        
        resultsDiv.scrollIntoView({ behavior: 'smooth' });
    }
});
