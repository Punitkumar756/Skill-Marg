// Configuration
const API_BASE_URL = 'http://localhost:8000/api';

// State Management
const state = {
    sessionId: null,
    studentId: null,
    simulationId: null,
    isRecording: false,
    mediaRecorder: null,
    audioChunks: []
};

// Initialize App
document.addEventListener('DOMContentLoaded', () => {
    initializeNavigation();
    initializeChat();
    initializeProfile();
    initializeSimulation();
    initializeRoadmap();
    initializeTrends();
    checkServerStatus();
});

// Navigation
function initializeNavigation() {
    const navLinks = document.querySelectorAll('.nav-link');
    navLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const targetPage = link.dataset.page;
            
            // Update active link
            navLinks.forEach(l => l.classList.remove('active'));
            link.classList.add('active');
            
            // Show target page
            document.querySelectorAll('.page').forEach(page => {
                page.classList.remove('active');
            });
            document.getElementById(`${targetPage}-page`).classList.add('active');
        });
    });
}

// Chat Functionality
function initializeChat() {
    const messageInput = document.getElementById('message-input');
    const sendButton = document.getElementById('btn-send');
    const recordButton = document.getElementById('btn-record');
    const clearButton = document.getElementById('clear-chat');
    
    // Send message
    sendButton.addEventListener('click', sendMessage);
    messageInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });
    
    // Auto-resize textarea
    messageInput.addEventListener('input', () => {
        messageInput.style.height = 'auto';
        messageInput.style.height = messageInput.scrollHeight + 'px';
    });
    
    // Voice recording
    recordButton.addEventListener('mousedown', startRecording);
    recordButton.addEventListener('mouseup', stopRecording);
    recordButton.addEventListener('mouseleave', stopRecording);
    
    // Touch support for mobile
    recordButton.addEventListener('touchstart', (e) => {
        e.preventDefault();
        startRecording();
    });
    recordButton.addEventListener('touchend', (e) => {
        e.preventDefault();
        stopRecording();
    });
    
    // Clear chat
    clearButton.addEventListener('click', clearChat);
    
    // Start conversation
    startConversation();
}

async function startConversation() {
    try {
        const response = await fetch(`${API_BASE_URL}/conversation/start`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });
        
        if (response.ok) {
            const data = await response.json();
            state.sessionId = data.session_id;
            addMessage(data.message, 'assistant');
        }
    } catch (error) {
        console.error('Failed to start conversation:', error);
        showToast('Failed to connect to Acharya', 'error');
    }
}

async function sendMessage() {
    const messageInput = document.getElementById('message-input');
    const message = messageInput.value.trim();
    
    if (!message) return;
    
    // Add user message to chat
    addMessage(message, 'user');
    messageInput.value = '';
    messageInput.style.height = 'auto';
    
    // Show loading
    showLoading();
    
    try {
        const response = await fetch(`${API_BASE_URL}/conversation/continue`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                session_id: state.sessionId,
                message: message
            })
        });
        
        hideLoading();
        
        if (response.ok) {
            const data = await response.json();
            addMessage(data.message, 'assistant');
            
            // Optionally play TTS
            if (data.audio_url) {
                playAudio(data.audio_url);
            }
        } else {
            throw new Error('Failed to send message');
        }
    } catch (error) {
        hideLoading();
        console.error('Error sending message:', error);
        showToast('Failed to send message', 'error');
    }
}

function addMessage(text, sender) {
    const messagesContainer = document.getElementById('chat-messages');
    const welcomeMessage = messagesContainer.querySelector('.welcome-message');
    if (welcomeMessage) {
        welcomeMessage.remove();
    }
    
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}`;
    
    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.innerHTML = sender === 'user' ? '<i class="fas fa-user"></i>' : '<i class="fas fa-robot"></i>';
    
    const content = document.createElement('div');
    content.className = 'message-content';
    content.textContent = text;
    
    const time = document.createElement('div');
    time.className = 'message-time';
    time.textContent = new Date().toLocaleTimeString();
    content.appendChild(time);
    
    messageDiv.appendChild(avatar);
    messageDiv.appendChild(content);
    
    messagesContainer.appendChild(messageDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function clearChat() {
    const messagesContainer = document.getElementById('chat-messages');
    messagesContainer.innerHTML = `
        <div class="welcome-message">
            <i class="fas fa-robot"></i>
            <h3>Chat Cleared</h3>
            <p>Start a new conversation with Acharya</p>
        </div>
    `;
    startConversation();
}

// Voice Recording
async function startRecording() {
    if (state.isRecording) return;
    
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        state.mediaRecorder = new MediaRecorder(stream);
        state.audioChunks = [];
        
        state.mediaRecorder.ondataavailable = (event) => {
            state.audioChunks.push(event.data);
        };
        
        state.mediaRecorder.onstop = async () => {
            const audioBlob = new Blob(state.audioChunks, { type: 'audio/wav' });
            await sendAudioMessage(audioBlob);
            stream.getTracks().forEach(track => track.stop());
        };
        
        state.mediaRecorder.start();
        state.isRecording = true;
        
        document.getElementById('btn-record').classList.add('recording');
        document.getElementById('recording-indicator').classList.add('active');
    } catch (error) {
        console.error('Failed to start recording:', error);
        showToast('Microphone access denied', 'error');
    }
}

function stopRecording() {
    if (!state.isRecording || !state.mediaRecorder) return;
    
    state.mediaRecorder.stop();
    state.isRecording = false;
    
    document.getElementById('btn-record').classList.remove('recording');
    document.getElementById('recording-indicator').classList.remove('active');
}

async function sendAudioMessage(audioBlob) {
    showLoading();
    
    try {
        // First, transcribe the audio
        const formData = new FormData();
        formData.append('file', audioBlob, 'recording.wav');
        
        const transcribeResponse = await fetch(`${API_BASE_URL}/voice/transcribe`, {
            method: 'POST',
            body: formData
        });
        
        if (!transcribeResponse.ok) throw new Error('Transcription failed');
        
        const transcribeData = await transcribeResponse.json();
        const transcript = transcribeData.transcript;
        
        // Add user message
        addMessage(transcript, 'user');
        
        // Send to conversation API
        const response = await fetch(`${API_BASE_URL}/conversation/continue`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                session_id: state.sessionId,
                message: transcript
            })
        });
        
        hideLoading();
        
        if (response.ok) {
            const data = await response.json();
            addMessage(data.message, 'assistant');
            
            // Synthesize and play response
            await synthesizeAndPlayResponse(data.message);
        }
    } catch (error) {
        hideLoading();
        console.error('Error processing audio:', error);
        showToast('Failed to process audio message', 'error');
    }
}

async function synthesizeAndPlayResponse(text) {
    try {
        const response = await fetch(`${API_BASE_URL}/voice/synthesize`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text: text })
        });
        
        if (response.ok) {
            const blob = await response.blob();
            const audioUrl = URL.createObjectURL(blob);
            playAudio(audioUrl);
        }
    } catch (error) {
        console.error('Failed to synthesize speech:', error);
    }
}

function playAudio(url) {
    const audio = new Audio(url);
    audio.play().catch(error => console.error('Failed to play audio:', error));
}

// Profile Management
function initializeProfile() {
    const profileForm = document.getElementById('profile-form');
    const loadButton = document.getElementById('load-profile');
    
    profileForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        await saveProfile();
    });
    
    loadButton.addEventListener('click', loadProfile);
    
    // Try to load existing profile
    loadProfile();
}

async function saveProfile() {
    const profileData = {
        name: document.getElementById('name').value,
        email: document.getElementById('email').value,
        age: parseInt(document.getElementById('age').value) || null,
        education_level: document.getElementById('education').value,
        interests: document.getElementById('interests').value.split(',').map(s => s.trim()),
        current_skills: document.getElementById('skills').value.split(',').map(s => s.trim()),
        career_goal: document.getElementById('career-goal').value
    };
    
    showLoading();
    
    try {
        const response = await fetch(`${API_BASE_URL}/students`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(profileData)
        });
        
        hideLoading();
        
        if (response.ok) {
            const data = await response.json();
            state.studentId = data.student_id;
            localStorage.setItem('studentId', data.student_id);
            showToast('Profile saved successfully!', 'success');
            loadProfileStats();
        } else {
            throw new Error('Failed to save profile');
        }
    } catch (error) {
        hideLoading();
        console.error('Error saving profile:', error);
        showToast('Failed to save profile', 'error');
    }
}

async function loadProfile() {
    const studentId = localStorage.getItem('studentId');
    if (!studentId) return;
    
    try {
        const response = await fetch(`${API_BASE_URL}/students/${studentId}`);
        
        if (response.ok) {
            const data = await response.json();
            state.studentId = studentId;
            
            // Populate form
            document.getElementById('name').value = data.name || '';
            document.getElementById('email').value = data.email || '';
            document.getElementById('age').value = data.age || '';
            document.getElementById('education').value = data.education_level || '';
            document.getElementById('interests').value = data.interests?.join(', ') || '';
            document.getElementById('skills').value = data.current_skills?.join(', ') || '';
            document.getElementById('career-goal').value = data.career_goal || '';
            
            loadProfileStats();
            showToast('Profile loaded', 'info');
        }
    } catch (error) {
        console.error('Error loading profile:', error);
    }
}

async function loadProfileStats() {
    const statsContainer = document.getElementById('profile-stats');
    if (!state.studentId) return;
    
    try {
        const response = await fetch(`${API_BASE_URL}/students/${state.studentId}`);
        if (response.ok) {
            const data = await response.json();
            
            statsContainer.innerHTML = `
                <h3>Profile Statistics</h3>
                <div class="stats-grid">
                    <div class="stat-card">
                        <i class="fas fa-comments"></i>
                        <div class="stat-value">${data.total_conversations || 0}</div>
                        <div class="stat-label">Conversations</div>
                    </div>
                    <div class="stat-card">
                        <i class="fas fa-lightbulb"></i>
                        <div class="stat-value">${data.skills_identified?.length || 0}</div>
                        <div class="stat-label">Skills Identified</div>
                    </div>
                    <div class="stat-card">
                        <i class="fas fa-star"></i>
                        <div class="stat-value">${data.interests?.length || 0}</div>
                        <div class="stat-label">Interests</div>
                    </div>
                </div>
            `;
        }
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

// Career Simulation
function initializeSimulation() {
    const startButton = document.getElementById('start-simulation');
    const sendButton = document.getElementById('sim-send');
    const endButton = document.getElementById('end-simulation');
    
    startButton.addEventListener('click', startSimulation);
    sendButton.addEventListener('click', sendSimulationResponse);
    endButton.addEventListener('click', endSimulation);
}

async function startSimulation() {
    const role = document.getElementById('sim-role').value;
    const scenario = document.getElementById('sim-scenario').value;
    const difficulty = document.getElementById('sim-difficulty').value;
    
    if (!role) {
        showToast('Please enter a target role', 'warning');
        return;
    }
    
    showLoading();
    
    try {
        const response = await fetch(`${API_BASE_URL}/simulations/start`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                student_id: state.studentId || 1,
                target_role: role,
                scenario_type: scenario,
                difficulty_level: difficulty
            })
        });
        
        hideLoading();
        
        if (response.ok) {
            const data = await response.json();
            state.simulationId = data.simulation_id;
            
            document.getElementById('simulation-setup').style.display = 'none';
            document.getElementById('simulation-active').style.display = 'block';
            document.getElementById('sim-role-display').textContent = role;
            
            addSimulationMessage(data.initial_prompt, 'interviewer');
            showToast('Simulation started!', 'success');
        } else {
            throw new Error('Failed to start simulation');
        }
    } catch (error) {
        hideLoading();
        console.error('Error starting simulation:', error);
        showToast('Failed to start simulation', 'error');
    }
}

async function sendSimulationResponse() {
    const input = document.getElementById('sim-input-text');
    const response = input.value.trim();
    
    if (!response) return;
    
    addSimulationMessage(response, 'candidate');
    input.value = '';
    
    showLoading();
    
    try {
        const apiResponse = await fetch(`${API_BASE_URL}/simulations/${state.simulationId}/respond`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ response: response })
        });
        
        hideLoading();
        
        if (apiResponse.ok) {
            const data = await apiResponse.json();
            addSimulationMessage(data.next_question, 'interviewer');
            
            if (data.feedback) {
                displayFeedback(data.feedback);
            }
        } else {
            throw new Error('Failed to send response');
        }
    } catch (error) {
        hideLoading();
        console.error('Error sending simulation response:', error);
        showToast('Failed to send response', 'error');
    }
}

async function endSimulation() {
    if (!state.simulationId) return;
    
    showLoading();
    
    try {
        const response = await fetch(`${API_BASE_URL}/simulations/${state.simulationId}/end`, {
            method: 'POST'
        });
        
        hideLoading();
        
        if (response.ok) {
            const data = await response.json();
            displayFeedback(data.final_feedback);
            
            setTimeout(() => {
                document.getElementById('simulation-setup').style.display = 'block';
                document.getElementById('simulation-active').style.display = 'none';
                document.getElementById('sim-messages').innerHTML = '';
                document.getElementById('sim-feedback').innerHTML = '';
                state.simulationId = null;
            }, 5000);
            
            showToast('Simulation ended', 'info');
        }
    } catch (error) {
        hideLoading();
        console.error('Error ending simulation:', error);
        showToast('Failed to end simulation', 'error');
    }
}

function addSimulationMessage(text, sender) {
    const messagesContainer = document.getElementById('sim-messages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `sim-message ${sender}`;
    messageDiv.innerHTML = `
        <strong>${sender === 'interviewer' ? 'Interviewer' : 'You'}:</strong>
        <p>${text}</p>
    `;
    messagesContainer.appendChild(messageDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function displayFeedback(feedback) {
    const feedbackContainer = document.getElementById('sim-feedback');
    feedbackContainer.innerHTML = `
        <h3><i class="fas fa-comment-dots"></i> Feedback</h3>
        <p><strong>Performance Score:</strong> ${feedback.performance_score || 'N/A'}/10</p>
        <p><strong>Strengths:</strong> ${feedback.strengths || 'Good communication'}</p>
        <p><strong>Areas to Improve:</strong> ${feedback.areas_to_improve || 'Keep practicing'}</p>
        <p><strong>Suggestions:</strong> ${feedback.suggestions || 'Continue learning'}</p>
    `;
}

// Roadmap Generation
function initializeRoadmap() {
    const generateButton = document.getElementById('generate-roadmap');
    const downloadButton = document.getElementById('download-roadmap');
    const emailButton = document.getElementById('email-roadmap');
    
    generateButton.addEventListener('click', generateRoadmap);
    downloadButton.addEventListener('click', downloadRoadmap);
    emailButton.addEventListener('click', emailRoadmap);
}

async function generateRoadmap() {
    const goal = document.getElementById('roadmap-goal').value;
    const timeline = parseInt(document.getElementById('roadmap-timeline').value);
    
    if (!goal) {
        showToast('Please enter a career goal', 'warning');
        return;
    }
    
    showLoading();
    
    try {
        const response = await fetch(`${API_BASE_URL}/roadmap/generate`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                student_id: state.studentId || 1,
                career_goal: goal,
                timeline_months: timeline || 12
            })
        });
        
        hideLoading();
        
        if (response.ok) {
            const data = await response.json();
            displayRoadmap(data);
            document.getElementById('roadmap-actions').style.display = 'flex';
            showToast('Roadmap generated!', 'success');
        } else {
            throw new Error('Failed to generate roadmap');
        }
    } catch (error) {
        hideLoading();
        console.error('Error generating roadmap:', error);
        showToast('Failed to generate roadmap', 'error');
    }
}

function displayRoadmap(roadmapData) {
    const displayContainer = document.getElementById('roadmap-display');
    
    let html = '<h3>Your Career Roadmap</h3>';
    
    if (roadmapData.milestones) {
        roadmapData.milestones.forEach((milestone, index) => {
            html += `
                <div class="milestone">
                    <h3>Phase ${index + 1}: ${milestone.title}</h3>
                    <div class="milestone-timeline">${milestone.timeline}</div>
                    <p>${milestone.description}</p>
                    <div class="milestone-skills">
                        ${milestone.skills.map(skill => `<span class="skill-tag">${skill}</span>`).join('')}
                    </div>
                </div>
            `;
        });
    }
    
    displayContainer.innerHTML = html;
}

async function downloadRoadmap() {
    if (!state.studentId) {
        showToast('Please save your profile first', 'warning');
        return;
    }
    
    showLoading();
    
    try {
        const response = await fetch(`${API_BASE_URL}/roadmap/${state.studentId}/pdf`);
        
        hideLoading();
        
        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'career-roadmap.pdf';
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            a.remove();
            showToast('Roadmap downloaded!', 'success');
        } else {
            throw new Error('Failed to download roadmap');
        }
    } catch (error) {
        hideLoading();
        console.error('Error downloading roadmap:', error);
        showToast('Failed to download roadmap', 'error');
    }
}

async function emailRoadmap() {
    const email = prompt('Enter your email address:');
    if (!email) return;
    
    showLoading();
    
    try {
        const response = await fetch(`${API_BASE_URL}/roadmap/email`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                student_id: state.studentId || 1,
                email: email
            })
        });
        
        hideLoading();
        
        if (response.ok) {
            showToast('Roadmap sent to your email!', 'success');
        } else {
            throw new Error('Failed to email roadmap');
        }
    } catch (error) {
        hideLoading();
        console.error('Error emailing roadmap:', error);
        showToast('Failed to email roadmap', 'error');
    }
}

// Job Market Trends
function initializeTrends() {
    const searchButton = document.getElementById('search-trends');
    searchButton.addEventListener('click', searchTrends);
}

async function searchTrends() {
    const jobTitle = document.getElementById('trend-job').value;
    const location = document.getElementById('trend-location').value;
    
    if (!jobTitle) {
        showToast('Please enter a job title', 'warning');
        return;
    }
    
    showLoading();
    
    try {
        const response = await fetch(
            `${API_BASE_URL}/market/trends?job_title=${encodeURIComponent(jobTitle)}&location=${encodeURIComponent(location)}`
        );
        
        hideLoading();
        
        if (response.ok) {
            const data = await response.json();
            displayTrends(data);
            showToast('Trends loaded!', 'success');
        } else {
            throw new Error('Failed to fetch trends');
        }
    } catch (error) {
        hideLoading();
        console.error('Error fetching trends:', error);
        showToast('Failed to fetch trends', 'error');
    }
}

function displayTrends(trendsData) {
    const displayContainer = document.getElementById('trends-display');
    
    const html = `
        <div class="trend-card">
            <div class="trend-header">
                <div>
                    <div class="trend-title">${trendsData.job_title}</div>
                    <div style="color: var(--text-secondary);">${trendsData.location}</div>
                </div>
                <div class="trend-count">${trendsData.job_count}</div>
            </div>
            
            <div class="trend-stats">
                <div class="stat-item">
                    <div class="stat-label">Average Salary</div>
                    <div class="stat-value">${trendsData.avg_salary ? '₹' + trendsData.avg_salary.toLocaleString() : 'N/A'}</div>
                </div>
                <div class="stat-item">
                    <div class="stat-label">Salary Range</div>
                    <div class="stat-value">${trendsData.salary_range ? trendsData.salary_range.min + '-' + trendsData.salary_range.max : 'N/A'}</div>
                </div>
                <div class="stat-item">
                    <div class="stat-label">Demand Trend</div>
                    <div class="stat-value">${trendsData.demand_trend || 'Stable'}</div>
                </div>
            </div>
            
            <div class="trend-skills">
                <h4>Top Skills Required</h4>
                <div class="skills-list">
                    ${trendsData.top_skills?.map(skill => `<span class="skill-tag">${skill}</span>`).join('') || '<span class="skill-tag">Loading...</span>'}
                </div>
            </div>
            
            ${trendsData.top_companies && trendsData.top_companies.length > 0 ? `
                <div class="trend-skills">
                    <h4>Top Hiring Companies</h4>
                    <div class="skills-list">
                        ${trendsData.top_companies.map(company => `<span class="skill-tag">${company}</span>`).join('')}
                    </div>
                </div>
            ` : ''}
        </div>
    `;
    
    displayContainer.innerHTML = html;
}

// Utility Functions
async function checkServerStatus() {
    try {
        const response = await fetch(`${API_BASE_URL.replace('/api', '')}/health`);
        const statusDot = document.getElementById('status-dot');
        const statusText = document.getElementById('status-text');
        
        if (response.ok) {
            statusDot.classList.remove('disconnected');
            statusText.textContent = 'Connected';
        } else {
            statusDot.classList.add('disconnected');
            statusText.textContent = 'Server Error';
        }
    } catch (error) {
        const statusDot = document.getElementById('status-dot');
        const statusText = document.getElementById('status-text');
        statusDot.classList.add('disconnected');
        statusText.textContent = 'Disconnected';
    }
}

function showLoading() {
    document.getElementById('loading-overlay').classList.add('active');
}

function hideLoading() {
    document.getElementById('loading-overlay').classList.remove('active');
}

function showToast(message, type = 'info') {
    const toastContainer = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    
    const icon = type === 'success' ? 'check-circle' :
                 type === 'error' ? 'exclamation-circle' :
                 type === 'warning' ? 'exclamation-triangle' :
                 'info-circle';
    
    toast.innerHTML = `
        <i class="fas fa-${icon}"></i>
        <span>${message}</span>
    `;
    
    toastContainer.appendChild(toast);
    
    setTimeout(() => {
        toast.style.opacity = '0';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

// Periodically check server status
setInterval(checkServerStatus, 30000);
