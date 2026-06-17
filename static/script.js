// ============================================================
//  J.A.R.V.I.S. script.js  –  Clean rewrite
// ============================================================

// --- Global State ---
let recognition   = null;
let isListening   = false;   // true when mic is ON
let isSpeaking    = false;   // true when TTS is playing

// ----------------------------------------------------------------
// DOMContentLoaded
// ----------------------------------------------------------------
document.addEventListener('DOMContentLoaded', function () {
    updateSystemTime();
    startHUDAnimations();
    setupVoiceRecognition();

    // Wire send button & Enter key
    document.getElementById('send-btn').addEventListener('click', sendMessage);
    document.getElementById('user-input').addEventListener('keypress', function (e) {
        if (e.key === 'Enter') sendMessage();
    });

    // Wire MIC toggle
    document.getElementById('mic-toggle-btn').addEventListener('click', toggleMic);
});

// ----------------------------------------------------------------
// Clock
// ----------------------------------------------------------------
function updateSystemTime() {
    setInterval(function () {
        const now = new Date();
        document.getElementById('system-time').innerText =
            now.toLocaleTimeString('en-US', { hour12: false });
        document.getElementById('system-date').innerText =
            now.toLocaleDateString('en-US', { year: 'numeric', month: '2-digit', day: '2-digit' }).replace(/\//g, '.');
    }, 1000);
}

// ----------------------------------------------------------------
// HUD animations (CPU / RAM bars)
// ----------------------------------------------------------------
function startHUDAnimations() {
    const cpuBar = document.getElementById('cpu-bar');
    const cpuVal = document.getElementById('cpu-val');
    const ramBar = document.getElementById('ram-bar');
    const ramVal = document.getElementById('ram-val');

    setInterval(function () {
        const v = Math.floor(Math.random() * 75) + 10;
        cpuBar.style.width = v + '%';
        cpuVal.innerText = v;
    }, 2000);

    let ram = 60;
    setInterval(function () {
        ram = Math.min(Math.max(ram + Math.floor(Math.random() * 10) - 5, 40), 90);
        ramBar.style.width = ram + '%';
        ramVal.innerText = ram;
    }, 5000);
}

// ----------------------------------------------------------------
// Web Speech API – Voice Recognition
// ----------------------------------------------------------------
function setupVoiceRecognition() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    const btn = document.getElementById('mic-toggle-btn');

    if (!SpeechRecognition) {
        btn.innerText = 'MIC: N/A';
        btn.disabled  = true;
        console.warn('SpeechRecognition not supported in this browser.');
        return;
    }

    recognition = new SpeechRecognition();
    recognition.lang            = 'en-US';
    recognition.interimResults  = true;
    recognition.continuous      = false;   // we restart manually so we get clean end events

    // --- onstart ---
    recognition.onstart = function () {
        isListening = true;
        setStatus('LISTENING...', 'var(--hud-orange)');
        document.getElementById('visualizer').classList.add('active');
    };

    let silenceTimer = null;
    // --- onresult ---
    recognition.onresult = function (event) {
        let interim = '', final = '';
        for (let i = event.resultIndex; i < event.results.length; i++) {
            const t = event.results[i][0].transcript;
            if (event.results[i].isFinal) { final += t + ' '; }
            else { interim += t; }
        }
        document.getElementById('user-input').value = interim || final;

        clearTimeout(silenceTimer);

        if (final.trim()) {
            // Auto-send the final speech result
            const msg = final.trim();
            document.getElementById('user-input').value = '';
            sendCommand(msg);
        } else if (interim.trim()) {
            // Wait for 1.5 seconds of silence, then stop recognition to get final result
            silenceTimer = setTimeout(() => {
                recognition.stop();
            }, 1500);
        }
    };

    // --- onerror ---
    recognition.onerror = function (event) {
        console.error('SpeechRecognition error:', event.error);

        if (event.error === 'not-allowed' || event.error === 'service-not-allowed') {
            // Microphone permission denied
            setMicOff();
            setStatus('MIC BLOCKED – CHECK BROWSER PERMISSIONS', 'var(--hud-red)');
            setTimeout(resetStatus, 4000);
            alert(
                'Microphone access was BLOCKED.\n\n' +
                'Fix:\n' +
                '1. Click the lock icon 🔒 in the browser address bar.\n' +
                '2. Set Microphone → Allow.\n' +
                '3. Refresh the page (Ctrl+F5).\n' +
                '4. Then click MIC: OFF to start.'
            );
        } else if (event.error === 'no-speech') {
            // Silence – just restart quietly
        } else {
            setStatus('VOICE ERROR: ' + event.error, 'var(--hud-red)');
            setTimeout(resetStatus, 2000);
        }
    };

    // --- onend ---
    recognition.onend = function () {
        isListening = false;
        document.getElementById('visualizer').classList.remove('active');
        resetStatus();

        const btn = document.getElementById('mic-toggle-btn');
        // If still toggled ON and not currently speaking, restart automatically
        if (btn.classList.contains('active') && !isSpeaking) {
            setTimeout(function () {
                try { recognition.start(); } catch (e) { /* already started */ }
            }, 300);
        }
    };
}

// ----------------------------------------------------------------
// MIC Toggle button
// ----------------------------------------------------------------
function toggleMic() {
    const btn = document.getElementById('mic-toggle-btn');
    if (btn.classList.contains('active')) {
        // Turn OFF
        setMicOff();
        if (recognition) recognition.abort();
    } else {
        // Turn ON
        if (!recognition) {
            alert('SpeechRecognition is not available in your browser. Please use Chrome or Edge.');
            return;
        }
        btn.innerText = 'MIC: ON';
        btn.classList.add('active');
        try {
            recognition.start();
        } catch (e) {
            // may already be running – ignore
        }
    }
}

function setMicOff() {
    const btn = document.getElementById('mic-toggle-btn');
    btn.innerText = 'MIC: OFF';
    btn.classList.remove('active');
    isListening = false;
}

// ----------------------------------------------------------------
// Send message to backend
// ----------------------------------------------------------------
async function sendMessage() {
    const input = document.getElementById('user-input');
    const message = input.value.trim();
    if (!message) return;

    addMessage(message, 'user');
    input.value = '';
    setStatus('PROCESSING...', 'var(--hud-cyan)');

    try {
        const res  = await fetch('/api/chat', {
            method:  'POST',
            headers: { 'Content-Type': 'application/json' },
            body:    JSON.stringify({ message })
        });
        const data = await res.json();
        resetStatus();

        if (res.ok) {
            addMessage(data.response, 'assistant');
            speakText(data.response);
            if (data.action === 'exit') {
                setStatus('OFFLINE', 'var(--hud-red)');
            }
        } else {
            addMessage('Error: ' + (data.error || 'Unknown'), 'assistant');
        }
    } catch (err) {
        resetStatus();
        addMessage('Connection error: ' + err.message, 'assistant');
    }
}

function sendCommand(cmd) {
    document.getElementById('user-input').value = cmd;
    sendMessage();
}

// ----------------------------------------------------------------
// Text-to-Speech output
// ----------------------------------------------------------------
function speakText(text) {
    if (!('speechSynthesis' in window)) return;

    window.speechSynthesis.cancel();
    const utt = new SpeechSynthesisUtterance(text);
    utt.rate  = 1.0;
    utt.pitch = 0.85;

    // Try to find a good English male voice (JARVIS feel)
    const voices  = window.speechSynthesis.getVoices();
    const pick    = voices.find(v =>
        v.lang.startsWith('en') &&
        (v.name.includes('David') || v.name.includes('Male') || v.name.includes('Google UK'))
    ) || voices.find(v => v.lang.startsWith('en'));
    if (pick) utt.voice = pick;

    utt.onstart = function () {
        isSpeaking = true;
        if (recognition && isListening) recognition.abort(); // pause mic while speaking
    };
    utt.onend = function () {
        isSpeaking = false;
        // Resume mic if toggle is still ON
        const btn = document.getElementById('mic-toggle-btn');
        if (btn && btn.classList.contains('active') && recognition) {
            setTimeout(function () {
                try { recognition.start(); } catch (e) {}
            }, 300);
        }
    };

    window.speechSynthesis.speak(utt);
}

// ----------------------------------------------------------------
// UI helpers
// ----------------------------------------------------------------
function addMessage(text, sender) {
    const container = document.getElementById('messages');
    const el        = document.createElement('div');
    el.className    = 'message ' + sender;

    const time  = document.createElement('span');
    time.className = 'msg-time';
    time.innerText = sender.toUpperCase() + ' - ' +
        new Date().toLocaleTimeString('en-US', { hour12: false });

    const body  = document.createElement('span');
    body.className = 'msg-text';
    body.textContent = text;

    el.appendChild(time);
    el.appendChild(body);
    container.appendChild(el);
    setTimeout(function () { container.scrollTop = container.scrollHeight; }, 0);
}

function setStatus(text, color) {
    const el = document.getElementById('reactor-status');
    el.innerText = text;
    if (color) el.style.color = color;
}

function resetStatus() {
    setStatus('AWAITING INPUT', 'var(--hud-cyan)');
}

function clearConversation() {
    document.getElementById('messages').innerHTML =
        '<div class="message system">' +
        '<span class="msg-time">SYS</span>' +
        '<span class="msg-text">Memory cleared. Ready for input.</span>' +
        '</div>';
}
