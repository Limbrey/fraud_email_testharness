// WebSocket connection
const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
const socket = io({
    transports: ['websocket', 'polling']
});

// DOM elements
const startBtn = document.getElementById('start-btn');
const stopBtn = document.getElementById('stop-btn');
const speedSlider = document.getElementById('speed-slider');
const speedValue = document.getElementById('speed-value');
const startingDateInput = document.getElementById('starting-date');
const statusDot = document.getElementById('status-dot');
const statusText = document.getElementById('status-text');
const progressText = document.getElementById('progress-text');
const currentTime = document.getElementById('current-time');
const logFilename = document.getElementById('log-filename');
const helpBtn = document.getElementById('help-btn');
const helpModal = document.getElementById('help-modal');
const closeModal = document.querySelector('.close');

// Filebeat elements
const fbStatusDot = document.getElementById('fb-status-dot');
const fbStatusText = document.getElementById('fb-status-text');
const fbStartBtn = document.getElementById('fb-start-btn');
const fbStopBtn = document.getElementById('fb-stop-btn');
const fbRestartBtn = document.getElementById('fb-restart-btn');
const fbSaveBtn = document.getElementById('fb-save-btn');
const yamlEditor = document.getElementById('yaml-editor');

// Track if user is currently interacting with the slider
let isUserInteractingWithSlider = false;

// Store original config with real API key
let originalConfig = '';
const API_KEY_MASK = '********';

// Help modal functionality
helpBtn.addEventListener('click', () => {
    helpModal.style.display = 'block';
});

closeModal.addEventListener('click', () => {
    helpModal.style.display = 'none';
});

window.addEventListener('click', (e) => {
    if (e.target === helpModal) {
        helpModal.style.display = 'none';
    }
});

// Speed calculation (logarithmic scale)
function sliderToSpeed(value) {
    // 1 to 4 maps to 10x to 10000x
    return Math.pow(10, parseFloat(value));
}

function speedToSlider(speed) {
    return Math.log10(speed);
}

// Initialize date input to current date/time
const now = new Date();
now.setMinutes(now.getMinutes() - now.getTimezoneOffset());
startingDateInput.value = now.toISOString().slice(0, 16);

// Track slider interaction to prevent glitchy updates
speedSlider.addEventListener('mousedown', () => {
    isUserInteractingWithSlider = true;
});

speedSlider.addEventListener('touchstart', () => {
    isUserInteractingWithSlider = true;
});

// Add a grace period after release to allow server to catch up
function endInteractionWithDelay() {
    setTimeout(() => {
        isUserInteractingWithSlider = false;
    }, 1000);
}

window.addEventListener('mouseup', endInteractionWithDelay);
window.addEventListener('touchend', endInteractionWithDelay);

// Update speed display when slider changes (visual only)
speedSlider.addEventListener('input', (e) => {
    const speed = sliderToSpeed(e.target.value);
    speedValue.textContent = speed.toFixed(1);
});

// Start button handler
startBtn.addEventListener('click', async () => {
    const speed = sliderToSpeed(speedSlider.value);
    const startingDate = startingDateInput.value;
    
    try {
        const response = await fetch('/api/start', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                time_accelerator: speed,
                starting_date: startingDate ? new Date(startingDate).toISOString() : null
            })
        });
        
        const data = await response.json();
        console.log('Started:', data);
        
        startBtn.disabled = true;
        stopBtn.disabled = false;
    } catch (error) {
        console.error('Error starting replay:', error);
    }
});

// Stop button handler
stopBtn.addEventListener('click', async () => {
    try {
        const response = await fetch('/api/stop', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        const data = await response.json();
        console.log('Stopped:', data);
        
        startBtn.disabled = false;
        stopBtn.disabled = true;
    } catch (error) {
        console.error('Error stopping replay:', error);
    }
});

// Update speed while running (send to server)
speedSlider.addEventListener('change', async (e) => {
    const speed = sliderToSpeed(e.target.value);
    
    try {
        await fetch('/api/set_speed', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                time_accelerator: speed
            })
        });
    } catch (error) {
        console.error('Error updating speed:', error);
    }
});

// Mask API key in config
function maskApiKey(config) {
    // Match api_key: "anything" and replace with masked version
    return config.replace(/(api_key:\s*["'])([^"']+)(["'])/g, `$1${API_KEY_MASK}$3`);
}

// Unmask API key when saving (restore original if still masked)
function unmaskApiKey(editedConfig) {
    // If the config still has the mask, restore the original API key from originalConfig
    if (editedConfig.includes(API_KEY_MASK)) {
        // Extract the real API key from original config
        const apiKeyMatch = originalConfig.match(/api_key:\s*["']([^"']+)["']/);
        if (apiKeyMatch && apiKeyMatch[1]) {
            const realApiKey = apiKeyMatch[1];
            // Replace the mask with the real key
            return editedConfig.replace(/(api_key:\s*["'])([^"']+)(["'])/g, `$1${realApiKey}$3`);
        }
    }
    // Otherwise, user has entered a new key, use it as-is
    return editedConfig;
}

// Filebeat Controls
async function loadFilebeatConfig() {
    try {
        const response = await fetch('/api/filebeat/config');
        const data = await response.json();
        if (data.config) {
            originalConfig = data.config; // Store original with real key
            yamlEditor.value = maskApiKey(data.config); // Display masked version
        }
    } catch (error) {
        console.error('Error loading Filebeat config:', error);
        yamlEditor.value = '# Error loading configuration';
    }
}

async function controlFilebeat(action) {
    try {
        const response = await fetch('/api/filebeat/control', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ action: action })
        });
        const data = await response.json();
        console.log(`Filebeat ${action}:`, data);
        
        // Refresh status immediately
        fetchInitialStatus();
    } catch (error) {
        console.error(`Error ${action} Filebeat:`, error);
        alert(`Failed to ${action} Filebeat service`);
    }
}

fbStartBtn.addEventListener('click', () => controlFilebeat('start'));
fbStopBtn.addEventListener('click', () => controlFilebeat('stop'));
fbRestartBtn.addEventListener('click', () => controlFilebeat('restart'));

fbSaveBtn.addEventListener('click', async () => {
    const editedConfig = yamlEditor.value;
    const configToSave = unmaskApiKey(editedConfig); // Restore real key if still masked
    
    try {
        const response = await fetch('/api/filebeat/config', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ config: configToSave })
        });
        
        const data = await response.json();
        if (data.status === 'saved') {
            // Update original config and re-mask display
            originalConfig = configToSave;
            yamlEditor.value = maskApiKey(configToSave);
            
            const originalText = fbSaveBtn.textContent;
            fbSaveBtn.textContent = '✓ Saved!';
            setTimeout(() => fbSaveBtn.textContent = originalText, 2000);
        } else {
            alert('Failed to save configuration');
        }
    } catch (error) {
        console.error('Error saving config:', error);
        alert('Error saving configuration');
    }
});

// Handle status updates from WebSocket
socket.on('status_update', (status) => {
    // Update UI state
    if (status.is_running) {
        statusDot.className = 'dot running';
        statusText.textContent = 'Running';
        startBtn.disabled = true;
        stopBtn.disabled = false;
    } else {
        statusDot.className = 'dot stopped';
        statusText.textContent = 'Stopped';
        startBtn.disabled = false;
        stopBtn.disabled = true;
    }
    
    // Update progress
    progressText.textContent = `${status.current_index} / ${status.total_emails}`;
    
    // Update current replay time with smooth transition
    if (status.current_replay_time) {
        const date = new Date(status.current_replay_time);
        currentTime.textContent = date.toLocaleString('en-US', {
            year: 'numeric',
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit',
            second: '2-digit',
            hour12: false
        });
    } else {
        currentTime.textContent = '--';
    }
    
    // Update log file with full path
    if (status.log_file && status.log_file !== 'No log file') {
        logFilename.textContent = `/home/limbrey/email-replay-harness/logs/${status.log_file}`;
    } else {
        logFilename.textContent = 'No log file';
    }
    
    // Only update speed slider if user is NOT currently interacting with it
    if (!isUserInteractingWithSlider && status.time_accelerator) {
        speedValue.textContent = status.time_accelerator.toFixed(1);
        speedSlider.value = speedToSlider(status.time_accelerator);
    }
    
    // Update Filebeat status
    if (status.filebeat) {
        if (status.filebeat.running) {
            fbStatusDot.className = 'dot running small';
            fbStatusText.textContent = 'Running';
            fbStartBtn.disabled = true;
            fbStopBtn.disabled = false;
        } else {
            fbStatusDot.className = 'dot stopped small';
            fbStatusText.textContent = 'Stopped';
            fbStartBtn.disabled = false;
            fbStopBtn.disabled = true;
        }
        
        if (!status.filebeat.installed) {
            fbStatusText.textContent = 'Not Installed';
            fbStartBtn.disabled = true;
            fbStopBtn.disabled = true;
            fbRestartBtn.disabled = true;
        }
    }
});

// Handle connection/disconnection
socket.on('connect', () => {
    console.log('Connected to server');
});

socket.on('disconnect', () => {
    console.log('Disconnected from server');
    statusDot.className = 'dot stopped';
    statusText.textContent = 'Disconnected';
});

// Fetch initial status
async function fetchInitialStatus() {
    try {
        const response = await fetch('/api/status');
        const status = await response.json();
        socket.emit('status_update', status);
    } catch (error) {
        console.error('Error fetching status:', error);
    }
}

// Initialize
fetchInitialStatus();
loadFilebeatConfig();
