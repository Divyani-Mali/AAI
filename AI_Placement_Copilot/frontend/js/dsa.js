console.log("dsa.js: Script starting...");

let editor;
let currentQuestion = null;
let currentLanguage = 'python';
let problemHistory = [];
let displayedProblems = [];
const codeTemplates = {
    python: '',
    javascript: '',
    cpp: '',
    java: ''
};

function initMonaco() {
    console.log("dsa.js: Initializing Monaco...");
    try {
        require.config({ paths: { vs: 'https://cdnjs.cloudflare.com/ajax/libs/monaco-editor/0.36.1/min/vs' } });
        require(['vs/editor/editor.main'], function () {
            const container = document.getElementById('editor-container');
            if (!container) return;
            editor = monaco.editor.create(container, {
                value: '# Select a topic and click Start Challenge to begin...',
                language: 'python',
                theme: 'vs-dark',
                automaticLayout: true,
                fontSize: 14,
                minimap: { enabled: false }
            });
            console.log("dsa.js: Monaco initialization successful.");
        });
    } catch (err) {
        console.error("dsa.js: Monaco load error:", err);
    }
}

function initPage() {
    const getQuestionBtn = document.getElementById('get-question');
    const nextQuestionBtn = document.getElementById('next-question');
    const runBtn = document.getElementById('run-btn');
    const submitBtn = document.getElementById('submit-btn');
    const hintBtn = document.getElementById('get-hint');
    const reviewBtn = document.getElementById('review-btn');
    const langSelect = document.getElementById('lang-select');
    const consoleRes = document.getElementById('console-results');
    const execStatus = document.getElementById('exec-status');

    // Language Switcher
    if (langSelect) {
        langSelect.addEventListener('change', (e) => {
            if (editor) {
                // Switch language
                currentLanguage = e.target.value;
                monaco.editor.setModelLanguage(editor.getModel(), currentLanguage === 'cpp' ? 'cpp' : (currentLanguage === 'java' ? 'java' : currentLanguage));
                
                // Replace editor content with corresponding template
                editor.setValue(getDefaultTemplate(currentLanguage));
            }
        });
    }

    const topicSelect = document.getElementById('topic');
    const diffSelect = document.getElementById('difficulty');

    if (topicSelect) topicSelect.addEventListener('change', handleFilterChange);
    if (diffSelect) diffSelect.addEventListener('change', handleFilterChange);

    const problems = [
  { "id": 1, "title": "Two Sum", "topic": "Arrays", "difficulty": "Easy", "method_name": "twoSum", "problem_statement": "Given an array of integers `nums` and an integer `target`, return indices of the two numbers such that they add up to `target`.", "examples": [{ "input": {"nums": [2, 7, 11, 15], "target": 9}, "output": [0, 1] }], "constraints": ["2 <= nums.length <= 10^4"], "signatures": { "python": "class Solution:\n    def twoSum(self, nums, target):\n        pass", "javascript": "class Solution {\n    twoSum(nums, target) {\n    }\n}" } },
  { "id": 2, "title": "3Sum", "topic": "Arrays", "difficulty": "Medium", "method_name": "threeSum", "problem_statement": "Given an integer array nums, return all the triplets [nums[i], nums[j], nums[k]] such that i != j, i != k, and j != k, and nums[i] + nums[j] + nums[k] == 0.", "examples": [{ "input": {"nums": [-1,0,1,2,-1,-4]}, "output": [[-1,-1,2],[-1,0,1]] }], "constraints": ["3 <= nums.length <= 3000"], "signatures": { "python": "class Solution:\n    def threeSum(self, nums):\n        pass", "javascript": "class Solution {\n    threeSum(nums) {\n    }\n}" } },
  { "id": 3, "title": "Median of Two Sorted Arrays", "topic": "Arrays", "difficulty": "Hard", "method_name": "findMedianSortedArrays", "problem_statement": "Given two sorted arrays nums1 and nums2 of size m and n respectively, return the median of the two sorted arrays.", "examples": [{ "input": {"nums1": [1,3], "nums2": [2]}, "output": 2.0 }], "constraints": ["nums1.length == m"], "signatures": { "python": "class Solution:\n    def findMedianSortedArrays(self, nums1, nums2):\n        pass", "javascript": "class Solution {\n    findMedianSortedArrays(nums1, nums2) {\n    }\n}" } },
  { "id": 4, "title": "Valid Parentheses", "topic": "Stack", "difficulty": "Easy", "method_name": "isValid", "problem_statement": "Given a string `s` containing just the characters '(', ')', '{', '}', '[' and ']', determine if the input string is valid.", "examples": [{ "input": {"s": "()"}, "output": true }], "constraints": ["1 <= s.length <= 10^4"], "signatures": { "python": "class Solution:\n    def isValid(self, s):\n        pass", "javascript": "class Solution {\n    isValid(s) {\n    }\n}" } },
  { "id": 5, "title": "Min Stack", "topic": "Stack", "difficulty": "Medium", "method_name": "MinStack", "problem_statement": "Design a stack that supports push, pop, top, and retrieving the minimum element in constant time.", "examples": [{ "input": {"operations": ["push", "push", "getMin"]}, "output": [-2] }], "constraints": ["Methods pop, top and getMin operations will always be called on non-empty stacks."], "signatures": { "python": "class MinStack:\n    def __init__(self):\n        pass\n    def push(self, val):\n        pass\n    def pop(self):\n        pass", "javascript": "class MinStack {\n    constructor() {}\n    push(val) {}\n    pop() {}\n}" } },
  { "id": 6, "title": "Largest Rectangle in Histogram", "topic": "Stack", "difficulty": "Hard", "method_name": "largestRectangleArea", "problem_statement": "Given an array of integers heights representing the histogram's bar height where the width of each bar is 1, return the area of the largest rectangle in the histogram.", "examples": [{ "input": {"heights": [2,1,5,6,2,3]}, "output": 10 }], "constraints": ["1 <= heights.length <= 10^5"], "signatures": { "python": "class Solution:\n    def largestRectangleArea(self, heights):\n        pass", "javascript": "class Solution {\n    largestRectangleArea(heights) {\n    }\n}" } },
  { "id": 7, "title": "Reverse Linked List", "topic": "LinkedList", "difficulty": "Easy", "method_name": "reverseList", "problem_statement": "Given the head of a singly linked list, reverse the list, and return the reversed list.", "examples": [{ "input": {"head": [1,2,3,4,5]}, "output": [5,4,3,2,1] }], "constraints": ["The number of nodes in the list is the range [0, 5000]."], "signatures": { "python": "class Solution:\n    def reverseList(self, head):\n        pass", "javascript": "class Solution {\n    reverseList(head) {\n    }\n}" } },
  { "id": 8, "title": "Merge Two Lists", "topic": "LinkedList", "difficulty": "Medium", "method_name": "mergeTwoLists", "problem_statement": "Merge two sorted linked lists and return it as a sorted list.", "examples": [{ "input": {"list1": [1,2,4], "list2": [1,3,4]}, "output": [1,1,2,3,4,4] }], "constraints": ["The number of elements in both lists is in the range [0, 50]."], "signatures": { "python": "class Solution:\n    def mergeTwoLists(self, list1, list2):\n        pass", "javascript": "class Solution {\n    mergeTwoLists(list1, list2) {\n    }\n}" } },
  { "id": 9, "title": "Merge k Sorted Lists", "topic": "LinkedList", "difficulty": "Hard", "method_name": "mergeKLists", "problem_statement": "You are given an array of k linked-lists lists, each linked-list is sorted in ascending order. Merge all the linked-lists into one sorted linked-list and return it.", "examples": [{ "input": {"lists": [[1,4,5],[1,3,4],[2,6]]}, "output": [1,1,2,3,4,4,5,6] }], "constraints": ["k == lists.length"], "signatures": { "python": "class Solution:\n    def mergeKLists(self, lists):\n        pass", "javascript": "class Solution {\n    mergeKLists(lists) {\n    }\n}" } },
  { "id": 10, "title": "Valid Anagram", "topic": "Strings", "difficulty": "Easy", "method_name": "isAnagram", "problem_statement": "Given two strings s and t, return true if t is an anagram of s, and false otherwise.", "examples": [{ "input": {"s": "anagram", "t": "nagaram"}, "output": true }], "constraints": ["1 <= s.length, t.length <= 5 * 10^4"], "signatures": { "python": "class Solution:\n    def isAnagram(self, s, t):\n        pass", "javascript": "class Solution {\n    isAnagram(s, t) {\n    }\n}" } },
  { "id": 11, "title": "Longest Substring Without Repeating", "topic": "Strings", "difficulty": "Medium", "method_name": "lengthOfLongestSubstring", "problem_statement": "Given a string s, find the length of the longest substring without repeating characters.", "examples": [{ "input": {"s": "abcabcbb"}, "output": 3 }], "constraints": ["0 <= s.length <= 5 * 10^4"], "signatures": { "python": "class Solution:\n    def lengthOfLongestSubstring(self, s):\n        pass", "javascript": "class Solution {\n    lengthOfLongestSubstring(s) {\n    }\n}" } },
  { "id": 12, "title": "Minimum Window Substring", "topic": "Strings", "difficulty": "Hard", "method_name": "minWindow", "problem_statement": "Given two strings s and t of lengths m and n respectively, return the minimum window substring of s such that every character in t (including duplicates) is included in the window.", "examples": [{ "input": {"s": "ADOBECODEBANC", "t": "ABC"}, "output": "BANC" }], "constraints": ["m == s.length"], "signatures": { "python": "class Solution:\n    def minWindow(self, s, t):\n        pass", "javascript": "class Solution {\n    minWindow(s, t) {\n    }\n}" } }
];

    // Initial Load - Hardcoded for stability
    window.onload = () => {
        problemHistory = problems;
        handleFilterChange();
    };

    function getFilteredProblems() {
        const topicSelect = document.getElementById('topic');
        const diffSelect = document.getElementById('difficulty');
        
        const topic = topicSelect ? topicSelect.value : "All";
        const difficulty = diffSelect ? diffSelect.value : "All";
        
        let filtered = problems.filter(p => {
            return (
                (topic === "All" || p.topic === topic) &&
                (difficulty === "All" || p.difficulty === difficulty)
            );
        });

        if (filtered.length === 0) {
            let fallback = problems.filter(p => p.topic === topic);
            if (fallback.length === 0) {
                fallback = problems;
            }
            filtered = fallback;
        }
        
        console.log("Topic:", topic);
        console.log("Difficulty:", difficulty);
        console.log("Filtered:", filtered);
        
        return filtered;
    }

    function renderProblems(list) {
        const container = document.getElementById("problem-list");
        if (!container) return;
        
        container.innerHTML = "";
        
        if (list.length === 0) {
            container.innerHTML = `<div class="lc-placeholder-text" style="text-align:center; padding: 1rem; color: #94a3b8;">No problems found</div>`;
            return;
        }

        list.forEach((p) => {
            const isActive = currentQuestion && currentQuestion.title === p.title;
            const indexInHistory = problemHistory.findIndex(x => x.title === p.title);
            // Preserving original node styling as requested ("Do NOT remove existing working code")
            container.innerHTML += `
                <div class="history-item ${isActive ? 'active' : ''}" onclick="loadFromHistory(${indexInHistory > -1 ? indexInHistory : 0})">
                    <div style="font-weight: bold; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">${p.title || 'Challenge'}</div>
                    <div style="font-size: 0.75rem; color: #94a3b8; margin-top: 0.2rem;">${p.difficulty || 'Medium'} | ${p.topic || 'Random'}</div>
                </div>
            `;
        });
    }

    function handleFilterChange() {
        displayedProblems = getFilteredProblems();
        renderProblems(displayedProblems);

        if (displayedProblems.length > 0) {
            displayQuestion(displayedProblems[0]);
        } else {
            document.getElementById('question-details').style.display = 'none';
            const loading = document.getElementById('question-loading');
            loading.style.display = 'block';
            loading.innerHTML = `<h3 style="color:#94a3b8">No problems found</h3><p style="color:#64748b">Please change your filters to see more challenges.</p>`;
            currentQuestion = null;
        }
    }

    function getRandomProblem(list) {
        if (list.length === 0) return null;

        let random;
        do {
            random = list[Math.floor(Math.random() * list.length)];
        } while (list.length > 1 && currentQuestion && random === currentQuestion);

        return random;
    }

    function handleRandom() {
        const filtered = getFilteredProblems();
        const random = getRandomProblem(filtered);
        
        console.log("Filtered:", filtered);
        console.log("New Random:", random);
        
        if (random) {
            displayQuestion(random);
            renderProblems(filtered);
        }
    }

    document.getElementById('random-btn').addEventListener('click', handleRandom);

    function displayQuestion(q) {
        if (!q) return;
        currentQuestion = q;
        
        document.getElementById('question-loading').style.display = 'none';
        document.getElementById('question-details').style.display = 'block';
        
        document.getElementById('prob-title').textContent = q.title || 'Challenge';
        
        const badge = document.getElementById('prob-diff-badge');
        if (badge) {
            const diff = q.difficulty || document.getElementById('diff-select').value;
            badge.textContent = diff;
            badge.className = `diff-badge ${diff.toLowerCase()}`;
        }

        document.getElementById('prob-statement').innerHTML = (q.problem_statement || '').replace(/\n/g, '<br>');
        
        document.getElementById('prob-examples').innerHTML = (q.examples || []).map(ex => `
            <div class="test-case-card">
                <strong>Input:</strong> <code>${JSON.stringify(ex.input)}</code><br>
                <strong>Output:</strong> <code>${JSON.stringify(ex.output)}</code><br>
                ${ex.explanation ? `<small>${ex.explanation}</small>` : ''}
            </div>
        `).join('');

        document.getElementById('prob-constraints').innerHTML = (q.constraints || []).map(c => `<li>${c}</li>`).join('');

        // Reset editor with default template when a new problem loads
        if (editor) {
            editor.setValue(getDefaultTemplate(currentLanguage));
            monaco.editor.setModelLanguage(editor.getModel(), currentLanguage === 'cpp' ? 'cpp' : (currentLanguage === 'java' ? 'java' : currentLanguage));
        }

        if (consoleRes) consoleRes.textContent = 'Run your code to see results...';
        if (execStatus) execStatus.textContent = '';
        const hintDiv = document.getElementById('hint-text');
        if (hintDiv) hintDiv.style.display = 'none';
        
        // Highlight active item in list
        const items = document.querySelectorAll('.history-item');
        items.forEach((item, idx) => {
            if (displayedProblems[idx] && displayedProblems[idx].title === q.title) {
                item.classList.add('active');
            } else {
                item.classList.remove('active');
            }
        });
    }



    // Must be global for inline onclick
    window.loadFromHistory = (index) => {
        const q = displayedProblems[index];
        if (q) displayQuestion(q);
    };

    if (runBtn) runBtn.addEventListener('click', () => executeCode('/api/dsa/run'));
    if (submitBtn) submitBtn.addEventListener('click', () => executeCode('/api/dsa/submit'));

    async function executeCode(endpoint) {
        if (!editor || !currentQuestion) return;
        const code = editor.getValue();
        if (execStatus) execStatus.textContent = 'Executing...';
        if (consoleRes) consoleRes.innerHTML = '<div class="passed-text">Executing test cases...</div>';

        try {
            const res = await fetch(endpoint, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ 
                    code, 
                    language: currentLanguage, 
                    thread_id: THREAD_ID,
                    title: currentQuestion.title 
                })
            });
            const data = await res.json();
            
            if (data.error) {
                consoleRes.innerHTML = `<div class="failed-text">Error: ${data.error}</div>`;
                execStatus.textContent = 'Error';
                return;
            }

            displayExecutionResults(data);
        } catch (err) {
            consoleRes.innerHTML = `<div class="failed-text">System error: ${err.message}</div>`;
            execStatus.textContent = 'Error';
        }
    }

    function displayExecutionResults(data) {
        execStatus.textContent = data.passed ? 'PASSED' : 'FAILED';
        execStatus.style.color = data.passed ? 'var(--secondary-color)' : '#f87171';

        const resultsHtml = (data.results || []).map(r => `
            <div class="test-case-card" style="border-left: 3px solid ${r.passed ? 'var(--secondary-color)' : '#f87171'}">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <strong>Test Case ${r.test_case}</strong>
                    <span class="${r.passed ? 'passed-text' : 'failed-text'}">${r.passed ? 'PASS' : 'FAIL'}</span>
                </div>
                <div style="margin-top: 0.5rem; font-size: 0.85rem; color: #94a3b8;">
                    ${r.passed ? `Output: <code>${r.output}</code>` : `
                        <div>Expected: <code>${r.expected || 'N/A'}</code></div>
                        <div style="margin-top: 0.2rem;">Actual: <code>${r.output || r.error}</code></div>
                    `}
                </div>
                <div style="margin-top: 0.3rem; font-size: 0.75rem; text-align: right; color: #64748b;">${r.time}s</div>
            </div>
        `).join('');
        
        consoleRes.innerHTML = resultsHtml || (data.passed ? '<div class="passed-text">All test cases passed!</div>' : '<div class="failed-text">Some test cases failed.</div>');
    }

    if (hintBtn) {
        hintBtn.addEventListener('click', async () => {
            const hintDiv = document.getElementById('hint-text');
            if (hintDiv.style.display === 'block') {
                hintDiv.style.display = 'none';
                return;
            }
            try {
                const res = await fetch(`${API_BASE}/dsa/hint`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ thread_id: THREAD_ID, title: currentQuestion.title })
                });
                const data = await res.json();
                hintDiv.textContent = data.hint;
                hintDiv.style.display = 'block';
            } catch (err) { alert('Hint error.'); }
        });
    }

    if (reviewBtn) {
        reviewBtn.addEventListener('click', async () => {
            const code = editor.getValue();
            reviewBtn.textContent = 'Wait...';
            try {
                const res = await fetch(`${API_BASE}/dsa/review`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ code, language: currentLanguage, thread_id: THREAD_ID, title: currentQuestion.title })
                });
                const data = await res.json();
                consoleRes.innerHTML = `
                    <div class="test-case-card" style="border-left: 4px solid var(--secondary-color); background: rgba(16, 185, 129, 0.05);">
                        <div style="font-weight: bold; margin-bottom: 0.5rem; color: var(--secondary-color);">AI Mentor Feedback</div>
                        <div style="white-space: pre-wrap; font-family: 'Inter', sans-serif; font-size: 0.85rem;">${data.review}</div>
                    </div>
                ` + consoleRes.innerHTML;
            } catch (err) { alert('Review failed.'); }
            finally { reviewBtn.textContent = 'Review'; }
        });
    }
}

function getDefaultTemplate(lang) {
    const templates = {
        python: 'def solve():\n    pass',
        javascript: 'function solve() {\n\n}',
        cpp: 'class Solution {\npublic:\n    void solve() {\n\n    }\n};',
        java: 'class Solution {\n    public void solve() {\n\n    }\n}'
    };
    return templates[lang] || '';
}

// Aggressive init
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
        initMonaco();
        initPage();
    });
} else {
    initMonaco();
    initPage();
}
