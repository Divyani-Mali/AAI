// Resume Page Logic

const dropZone = document.getElementById('drop-zone');
const fileInput = document.getElementById('file-input');
const fileInfo = document.getElementById('file-info');
const filenameDisplay = document.getElementById('filename');
const analyzeBtn = document.getElementById('analyze-btn');
const resultsContainer = document.getElementById('results');

// Drag and Drop
dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.classList.add('dragover');
});

dropZone.addEventListener('dragleave', () => {
    dropZone.classList.remove('dragover');
});

dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.classList.remove('dragover');
    if (e.dataTransfer.files.length) {
        handleFile(e.dataTransfer.files[0]);
    }
});

dropZone.addEventListener('click', () => fileInput.click());

fileInput.addEventListener('change', (e) => {
    if (e.target.files.length) {
        handleFile(e.target.files[0]);
    }
});

let currentFile = null;

function handleFile(file) {
    currentFile = file;
    filenameDisplay.textContent = file.name;
    fileInfo.style.display = 'block';
    dropZone.style.display = 'none';
}

analyzeBtn.addEventListener('click', async () => {
    if (!currentFile) return;

    analyzeBtn.textContent = 'Uploading...';
    analyzeBtn.disabled = true;

    try {
        // 1. Upload File
        const formData = new FormData();
        formData.append('file', currentFile);
        formData.append('thread_id', getSessionId()); // from app.js

        const uploadResponse = await fetch('http://localhost:8000/api/resume/upload', {
            method: 'POST',
            body: formData
        });

        if (!uploadResponse.ok) throw new Error('Upload failed');

        analyzeBtn.textContent = 'Analyzing...';

        // 2. Trigger Analysis
        const analyzeResponse = await fetch('http://localhost:8000/api/resume/analyze', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ 
                job_role: "Software Engineer", 
                thread_id: getSessionId() 
            })
        });

        const data = await analyzeResponse.json();
        displayResults(data);

    } catch (error) {
        console.error(error);
        alert('An error occurred during verification. Please try again.');
    } finally {
        analyzeBtn.textContent = 'Analyze Now';
        analyzeBtn.disabled = false;
    }
});

function displayResults(data) {
    resultsContainer.style.display = 'block';
    
    // Critique
    document.getElementById('critique-text').textContent = data.critique || "Analysis complete.";

    // Skills
    renderTags('skills-list', data.resume_skills, '');
    renderTags('missing-skills-list', data.missing_skills, 'missing');
    renderTags('weak-skills-list', data.weak_skills, 'weak');
}

function renderTags(elementId, items, className) {
    const container = document.getElementById(elementId);
    container.innerHTML = '';
    if (!items || items.length === 0) {
        container.innerHTML = '<span style="color:var(--text-secondary)">None detected</span>';
        return;
    }
    items.forEach(item => {
        const span = document.createElement('span');
        span.className = `skill-tag ${className}`;
        span.textContent = item;
        container.appendChild(span);
    });
}
