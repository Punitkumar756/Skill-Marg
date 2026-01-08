// ===== Global State =====
const state = {
    student: null,
    messages: [],
    simulationSession: null,
    selectedScenario: null,
    selectedDifficulty: 'medium',
    roadmap: null,
    recording: false,
    mediaRecorder: null,
    audioChunks: []
};

// ===== API Configuration =====
const API_BASE = 'http://localhost:8000/api';

// ===== Utility Functions =====
function showToast(message, type = 'info') {
    const container = document.getElementById('toastContainer');
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `
        <span>${type === 'success' ? '✓' : type === 'error' ? '✗' : 'ℹ'}</span>
        <span>${message}</span>
    `;
    container.appendChild(toast);
    
    setTimeout(() => {
        toast.style.animation = 'fadeOut 0.3s ease';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

async function apiCall(endpoint, method = 'GET', data = null) {
    try {
        const options = {
            method,
            headers: {
                'Content-Type': 'application/json'
            }
        };
        
        if (data) {
            options.body = JSON.stringify(data);
        }
        
        const response = await fetch(`${API_BASE}${endpoint}`, options);
        
        if (!response.ok) {
            throw new Error(`API Error: ${response.statusText}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('API call failed:', error);
        showToast(error.message, 'error');
        throw error;
    }
}

// ===== Navigation =====
function navigateTo(page) {
    // Update URL hash
    window.location.hash = page;
    
    // Hide all pages
    document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
    
    // Show selected page
    const targetPage = document.getElementById(`${page}Page`);
    if (targetPage) {
        targetPage.classList.add('active');
    }
    
    // Update nav links
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
        if (link.dataset.page === page) {
            link.classList.add('active');
        }
    });
    
    // Load page-specific data
    if (page === 'profile') {
        loadProfile();
    } else if (page === 'roadmap') {
        loadRoadmap();
    }
}

// ===== Initialize App =====
function init() {
    // Set up navigation
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const page = link.dataset.page;
            navigateTo(page);
        });
    });
    
    // Mobile nav toggle
    const navToggle = document.getElementById('navToggle');
    const navMenu = document.getElementById('navMenu');
    navToggle.addEventListener('click', () => {
        navMenu.classList.toggle('active');
    });
    
    // Load saved state
    loadState();
    
    // Set up chat
    setupChat();
    
    // Set up profile form
    setupProfile();
    
    // Set up simulation
    setupSimulation();
    
    // Handle initial route
    const hash = window.location.hash.slice(1);
    if (hash) {
        navigateTo(hash);
    } else {
        navigateTo('home');
    }
}

// ===== State Management =====
function loadState() {
    const saved = localStorage.getItem('acharya-state');
    if (saved) {
        const parsed = JSON.parse(saved);
        state.student = parsed.student || null;
        state.messages = parsed.messages || [];
        state.roadmap = parsed.roadmap || null;
        
        // Restore messages
        if (state.messages.length > 0) {
            state.messages.forEach(msg => addMessageToUI(msg.role, msg.content, false));
        }
    }
}

function saveState() {
    const toSave = {
        student: state.student,
        messages: state.messages,
        roadmap: state.roadmap
    };
    localStorage.setItem('acharya-state', JSON.stringify(toSave));
}

// ===== Chat Functionality =====
function setupChat() {
    const messageInput = document.getElementById('messageInput');
    const sendBtn = document.getElementById('sendBtn');
    const micBtn = document.getElementById('micBtn');
    
    sendBtn.addEventListener('click', sendMessage);
    messageInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            sendMessage();
        }
    });
    
    micBtn.addEventListener('click', toggleRecording);
}

function addMessageToUI(role, content, save = true) {
    const messagesArea = document.getElementById('messagesArea');
    const empty = messagesArea.querySelector('.empty-state');
    if (empty) empty.remove();
    
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;
    messageDiv.innerHTML = `
        <div class="message-avatar">${role === 'user' ? '👤' : '🤖'}</div>
        <div class="message-content">${content}</div>
    `;
    
    messagesArea.appendChild(messageDiv);
    messagesArea.scrollTop = messagesArea.scrollHeight;
    
    if (save) {
        state.messages.push({ role, content });
        saveState();
    }
}

async function sendMessage() {
    const input = document.getElementById('messageInput');
    const message = input.value.trim();
    
    if (!message) return;
    
    // Add user message
    addMessageToUI('user', message);
    input.value = '';
    
    try {
        // Call chat API
        const response = await apiCall('/conversation/chat', 'POST', {
            message,
            student_id: state.student?.id || null
        });
        
        // Add AI response
        addMessageToUI('ai', response.response);
        
        // Speak response if enabled
        if (response.audio_base64) {
            playAudio(response.audio_base64);
        }
    } catch (error) {
        addMessageToUI('ai', 'Sorry, I encountered an error. Please try again.');
    }
}

async function toggleRecording() {
    const micBtn = document.getElementById('micBtn');
    const indicator = document.getElementById('recordingIndicator');
    
    if (!state.recording) {
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            state.mediaRecorder = new MediaRecorder(stream);
            state.audioChunks = [];
            
            state.mediaRecorder.ondataavailable = (e) => {
                state.audioChunks.push(e.data);
            };
            
            state.mediaRecorder.onstop = async () => {
                const audioBlob = new Blob(state.audioChunks, { type: 'audio/webm' });
                await transcribeAudio(audioBlob);
                stream.getTracks().forEach(track => track.stop());
            };
            
            state.mediaRecorder.start();
            state.recording = true;
            indicator.style.display = 'block';
            micBtn.style.background = '#ef4444';
            showToast('Recording started...', 'info');
        } catch (error) {
            showToast('Microphone access denied', 'error');
        }
    } else {
        state.mediaRecorder.stop();
        state.recording = false;
        indicator.style.display = 'none';
        micBtn.style.background = '';
    }
}

async function transcribeAudio(audioBlob) {
    try {
        const formData = new FormData();
        formData.append('audio', audioBlob, 'recording.webm');
        
        const response = await fetch(`${API_BASE}/conversation/transcribe`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (data.text) {
            document.getElementById('messageInput').value = data.text;
            showToast('Transcription complete!', 'success');
        }
    } catch (error) {
        showToast('Transcription failed', 'error');
    }
}

function playAudio(base64Audio) {
    const audio = new Audio(`data:audio/mp3;base64,${base64Audio}`);
    const indicator = document.getElementById('voiceIndicator');
    
    indicator.style.display = 'flex';
    audio.play();
    
    audio.onended = () => {
        indicator.style.display = 'none';
    };
}

function exportChat() {
    if (state.messages.length === 0) {
        showToast('No messages to export', 'info');
        return;
    }
    
    const content = state.messages.map(msg => 
        `${msg.role === 'user' ? 'You' : 'Acharya'}: ${msg.content}`
    ).join('\n\n');
    
    const blob = new Blob([content], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `acharya-chat-${Date.now()}.txt`;
    a.click();
    URL.revokeObjectURL(url);
    
    showToast('Chat exported!', 'success');
}

function clearChat() {
    if (confirm('Are you sure you want to clear the chat history?')) {
        state.messages = [];
        saveState();
        
        const messagesArea = document.getElementById('messagesArea');
        messagesArea.innerHTML = `
            <div class="empty-state">
                <div class="empty-icon">🤖</div>
                <h3>Start a Conversation</h3>
                <p>Ask me anything about careers, education, or your future!</p>
            </div>
        `;
        
        showToast('Chat cleared', 'success');
    }
}

// ===== Profile Functionality =====
function setupProfile() {
    const form = document.getElementById('profileForm');
    form.addEventListener('submit', saveProfile);
}

function loadProfile() {
    if (!state.student) return;
    
    document.getElementById('profileName').value = state.student.name || '';
    document.getElementById('profileEmail').value = state.student.email || '';
    document.getElementById('profileAge').value = state.student.age || '';
    document.getElementById('profileEducation').value = state.student.education_level || '';
    document.getElementById('careerGoals').value = state.student.career_goals || '';
    
    // Load interests
    const interestsContainer = document.getElementById('interestsContainer');
    interestsContainer.innerHTML = '';
    (state.student.interests || []).forEach(interest => {
        addTagToUI('interests', interest);
    });
    
    // Load skills
    const skillsContainer = document.getElementById('skillsContainer');
    skillsContainer.innerHTML = '';
    (state.student.skills || []).forEach(skill => {
        addTagToUI('skills', skill);
    });
    
    // Update UI for edit mode
    document.getElementById('profileTitle').textContent = 'Your Profile';
    document.getElementById('editProfileBtn').style.display = 'block';
}

function addInterest() {
    const input = document.getElementById('interestInput');
    const value = input.value.trim();
    
    if (value) {
        addTagToUI('interests', value);
        input.value = '';
    }
}

function addSkill() {
    const input = document.getElementById('skillInput');
    const value = input.value.trim();
    
    if (value) {
        addTagToUI('skills', value);
        input.value = '';
    }
}

function addTagToUI(type, value) {
    const container = document.getElementById(`${type}Container`);
    const tag = document.createElement('div');
    tag.className = 'tag';
    tag.innerHTML = `
        <span>${value}</span>
        <span class="tag-remove" onclick="removeTag(this)">×</span>
    `;
    tag.dataset.value = value;
    container.appendChild(tag);
}

function removeTag(element) {
    element.closest('.tag').remove();
}

function getTagsFromUI(type) {
    const container = document.getElementById(`${type}Container`);
    const tags = container.querySelectorAll('.tag');
    return Array.from(tags).map(tag => tag.dataset.value);
}

async function saveProfile(e) {
    e.preventDefault();
    
    const profileData = {
        name: document.getElementById('profileName').value,
        email: document.getElementById('profileEmail').value,
        age: parseInt(document.getElementById('profileAge').value) || null,
        education_level: document.getElementById('profileEducation').value || null,
        interests: getTagsFromUI('interests'),
        skills: getTagsFromUI('skills'),
        career_goals: document.getElementById('careerGoals').value || null
    };
    
    try {
        let response;
        if (state.student?.id) {
            // Update existing profile
            response = await apiCall(`/student/${state.student.id}`, 'PUT', profileData);
            showToast('Profile updated successfully!', 'success');
        } else {
            // Create new profile
            response = await apiCall('/student', 'POST', profileData);
            showToast('Profile created successfully!', 'success');
        }
        
        state.student = response;
        saveState();
        loadProfile();
    } catch (error) {
        showToast('Failed to save profile', 'error');
    }
}

function toggleEditMode() {
    // Enable form fields for editing
    document.getElementById('profileForm').querySelectorAll('input, select, textarea').forEach(field => {
        field.disabled = false;
    });
}

function cancelEdit() {
    loadProfile();
}

// ===== Simulation Functionality =====
function setupSimulation() {
    // Scenario selection
    document.querySelectorAll('.scenario-card').forEach(card => {
        card.addEventListener('click', () => {
            document.querySelectorAll('.scenario-card').forEach(c => c.classList.remove('selected'));
            card.classList.add('selected');
            state.selectedScenario = card.dataset.scenario;
        });
    });
    
    // Difficulty selection
    document.querySelectorAll('.difficulty-card').forEach(card => {
        card.addEventListener('click', () => {
            document.querySelectorAll('.difficulty-card').forEach(c => c.classList.remove('selected'));
            card.classList.add('selected');
            state.selectedDifficulty = card.dataset.difficulty;
        });
    });
}

async function startSimulation() {
    if (!state.selectedScenario) {
        showToast('Please select a scenario', 'info');
        return;
    }
    
    if (!state.student?.id) {
        showToast('Please create a profile first', 'info');
        navigateTo('profile');
        return;
    }
    
    try {
        const response = await apiCall('/simulation/start', 'POST', {
            student_id: state.student.id,
            scenario_type: state.selectedScenario,
            difficulty: state.selectedDifficulty
        });
        
        state.simulationSession = response;
        
        // Update UI
        document.getElementById('simulationSelect').style.display = 'none';
        document.getElementById('simulationActive').style.display = 'block';
        document.getElementById('simulationInfo').textContent = 
            `Scenario: ${formatScenarioName(state.selectedScenario)} | Difficulty: ${state.selectedDifficulty}`;
        
        // Add initial message
        const messagesArea = document.getElementById('simulationMessages');
        messagesArea.innerHTML = '';
        addSimulationMessage('ai', response.initial_prompt || 'Simulation started! Let\'s begin.');
        
        showToast('Simulation started!', 'success');
    } catch (error) {
        showToast('Failed to start simulation', 'error');
    }
}

function formatScenarioName(scenario) {
    return scenario.split('_').map(word => 
        word.charAt(0).toUpperCase() + word.slice(1)
    ).join(' ');
}

function addSimulationMessage(role, content) {
    const messagesArea = document.getElementById('simulationMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;
    messageDiv.innerHTML = `
        <div class="message-avatar">${role === 'user' ? '👤' : '🎯'}</div>
        <div class="message-content">${content}</div>
    `;
    messagesArea.appendChild(messageDiv);
    messagesArea.scrollTop = messagesArea.scrollHeight;
}

async function sendSimulationResponse() {
    const input = document.getElementById('simulationInput');
    const response = input.value.trim();
    
    if (!response) return;
    
    addSimulationMessage('user', response);
    input.value = '';
    
    try {
        const result = await apiCall(`/simulation/${state.simulationSession.id}/respond`, 'POST', {
            response
        });
        
        addSimulationMessage('ai', result.next_prompt || result.response);
    } catch (error) {
        showToast('Failed to send response', 'error');
    }
}

async function endSimulation() {
    if (!state.simulationSession) return;
    
    try {
        await apiCall(`/simulation/${state.simulationSession.id}/end`, 'POST');
        
        // Get feedback
        const feedback = await apiCall(`/simulation/${state.simulationSession.id}/feedback`, 'GET');
        
        // Show feedback
        document.getElementById('simulationActive').style.display = 'none';
        document.getElementById('simulationFeedback').style.display = 'block';
        
        // Display score
        document.getElementById('scoreValue').textContent = `${feedback.score || 85}/100`;
        
        // Display strengths
        const strengthsList = document.getElementById('strengthsList');
        strengthsList.innerHTML = '';
        (feedback.strengths || ['Good communication', 'Clear responses', 'Confidence']).forEach(strength => {
            const li = document.createElement('li');
            li.textContent = strength;
            strengthsList.appendChild(li);
        });
        
        // Display improvements
        const improvementsList = document.getElementById('improvementsList');
        improvementsList.innerHTML = '';
        (feedback.areas_for_improvement || ['More detail in answers', 'Technical depth']).forEach(area => {
            const li = document.createElement('li');
            li.textContent = area;
            improvementsList.appendChild(li);
        });
        
        showToast('Simulation ended!', 'success');
    } catch (error) {
        showToast('Failed to end simulation', 'error');
    }
}

function resetSimulation() {
    state.simulationSession = null;
    document.getElementById('simulationSelect').style.display = 'block';
    document.getElementById('simulationActive').style.display = 'none';
    document.getElementById('simulationFeedback').style.display = 'none';
}

// ===== Roadmap Functionality =====
function loadRoadmap() {
    if (state.roadmap) {
        document.getElementById('roadmapEmpty').style.display = 'none';
        document.getElementById('roadmapContent').style.display = 'block';
        document.getElementById('roadmapEmail').value = state.student?.email || '';
    } else {
        document.getElementById('roadmapEmpty').style.display = 'block';
        document.getElementById('roadmapContent').style.display = 'none';
    }
}

async function generateRoadmap() {
    if (!state.student?.id) {
        showToast('Please create a profile first', 'info');
        navigateTo('profile');
        return;
    }
    
    try {
        const button = document.getElementById('generateRoadmapBtn');
        button.disabled = true;
        button.innerHTML = '<span class="loading"></span> Generating...';
        
        const response = await apiCall('/roadmap/generate', 'POST', {
            student_id: state.student.id
        });
        
        state.roadmap = response;
        saveState();
        
        // Show roadmap
        loadRoadmap();
        
        button.disabled = false;
        button.innerHTML = '<span>🗺️</span> Generate Roadmap';
        showToast('Roadmap generated!', 'success');
    } catch (error) {
        showToast('Failed to generate roadmap', 'error');
        const button = document.getElementById('generateRoadmapBtn');
        button.disabled = false;
        button.innerHTML = '<span>🗺️</span> Generate Roadmap';
    }
}

async function downloadRoadmap() {
    if (!state.roadmap?.id) {
        showToast('No roadmap to download', 'info');
        return;
    }
    
    try {
        // Create a download link (in real implementation, this would fetch PDF from backend)
        showToast('Downloading roadmap...', 'info');
        
        // Simulate download
        setTimeout(() => {
            showToast('Download would start here - PDF generation on backend needed', 'info');
        }, 1000);
    } catch (error) {
        showToast('Failed to download roadmap', 'error');
    }
}

async function emailRoadmap() {
    const email = document.getElementById('roadmapEmail').value;
    
    if (!email) {
        showToast('Please enter an email address', 'info');
        return;
    }
    
    if (!state.roadmap?.id) {
        showToast('No roadmap to email', 'info');
        return;
    }
    
    try {
        await apiCall(`/roadmap/${state.roadmap.id}/email`, 'POST', {
            email
        });
        
        showToast(`Roadmap sent to ${email}!`, 'success');
    } catch (error) {
        showToast('Failed to send email', 'error');
    }
}

// ===== Initialize on load =====
document.addEventListener('DOMContentLoaded', init);

// ===== Handle browser back/forward =====
window.addEventListener('hashchange', () => {
    const hash = window.location.hash.slice(1);
    if (hash) {
        navigateTo(hash);
    }
});
