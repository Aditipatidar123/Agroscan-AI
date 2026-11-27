"""
AgroScan AI - Advanced Web Speech Voice Assistant Component
Features:
- Sentence chunking to eliminate browser speech cut-offs on long reports
- Anti-timeout keepalive mechanism
- Voice detection (hi-IN, en-IN, en-US) with clear user feedback
- Interactive controls: Listen, Pause, Resume, Stop
- Safe cleanup preventing audio overlap upon language switch or re-render
"""

import json
import streamlit as st
import streamlit.components.v1 as components

def render_voice_assistant(text_to_speak: str, lang: str = "English", disease_name: str = ""):
    """
    Renders a prominent, responsive farmer voice assistant panel
    with browser-native Web Speech API.
    """
    is_hindi = (lang == "Hindi")
    
    # Text labels
    lbl_title = "🎙️ किसान आवाज़ सहायक (Farmer Voice Report)" if is_hindi else "🎙️ Farmer Audio Assistant (Voice Report)"
    lbl_play = "🔊 पूरी रिपोर्ट सुनें" if is_hindi else "🔊 Listen to Complete Report"
    lbl_pause = "⏸️ रोकें" if is_hindi else "⏸️ Pause"
    lbl_resume = "▶️ जारी रखें" if is_hindi else "▶️ Resume"
    lbl_stop = "⏹️ बंद करें" if is_hindi else "⏹️ Stop"
    lbl_ready = "'पूरी रिपोर्ट सुनें' दबाएं — पूरी जांच बोलकर सुनाई जाएगी।" if is_hindi else "Click 'Listen to Complete Report' to hear the entire diagnosis aloud."
    lbl_unsupported = "आपके ब्राउज़र में आवाज़ (Speech Synthesis) की सुविधा उपलब्ध नहीं है।" if is_hindi else "Your browser does not support Speech Synthesis."
    
    # Safe JSON encoding
    safe_text_json = json.dumps(text_to_speak)
    safe_lang_json = json.dumps("hi-IN" if is_hindi else "en-US")
    safe_is_hindi_json = json.dumps(is_hindi)

    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8">
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&family=Noto+Sans+Devanagari:wght@500;600;700&display=swap');
        
        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: 'Plus Jakarta Sans', 'Noto Sans Devanagari', -apple-system, sans-serif;
        }}

        body {{
            background: transparent;
            padding: 4px 1px;
        }}

        .voice-card {{
            background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%);
            border: 2px solid #4ade80;
            border-radius: 16px;
            padding: 16px 20px;
            box-shadow: 0 4px 16px rgba(16, 185, 129, 0.12);
        }}

        .voice-header {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 10px;
            margin-bottom: 14px;
        }}

        .voice-title {{
            font-size: 1.15rem;
            font-weight: 800;
            color: #14532d;
            display: flex;
            align-items: center;
            gap: 8px;
        }}

        .lang-badge {{
            background: #166534;
            color: white;
            font-size: 0.82rem;
            font-weight: 700;
            padding: 4px 12px;
            border-radius: 20px;
        }}

        .voice-controls {{
            display: flex;
            align-items: center;
            gap: 12px;
            flex-wrap: wrap;
            margin-bottom: 12px;
        }}

        .btn {{
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
            padding: 12px 22px;
            border-radius: 12px;
            font-size: 1.02rem;
            font-weight: 700;
            cursor: pointer;
            transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
            border: none;
            outline: none;
        }}

        .btn:disabled {{
            opacity: 0.45;
            cursor: not-allowed;
            transform: none !important;
            box-shadow: none !important;
        }}

        .btn:hover:not(:disabled) {{
            transform: translateY(-2px);
        }}

        .btn-main {{
            background: linear-gradient(135deg, #15803d 0%, #16a34a 100%);
            color: white;
            box-shadow: 0 4px 14px rgba(22, 163, 74, 0.35);
            font-size: 1.08rem;
        }}

        .btn-main:hover:not(:disabled) {{
            background: linear-gradient(135deg, #166534 0%, #15803d 100%);
            box-shadow: 0 6px 18px rgba(22, 163, 74, 0.45);
        }}

        .btn-secondary {{
            background: #ffffff;
            color: #0f766e;
            border: 1.5px solid #99f6e4;
        }}

        .btn-secondary:hover:not(:disabled) {{
            background: #f0fdfa;
        }}

        .btn-danger {{
            background: #ffffff;
            color: #b91c1c;
            border: 1.5px solid #fecaca;
        }}

        .btn-danger:hover:not(:disabled) {{
            background: #fef2f2;
        }}

        .status-box {{
            background: white;
            border: 1px solid #bbf7d0;
            border-radius: 10px;
            padding: 10px 14px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 8px;
            font-size: 0.9rem;
            color: #1f2937;
        }}

        .status-left {{
            display: flex;
            align-items: center;
            gap: 10px;
        }}

        .status-dot {{
            width: 11px;
            height: 11px;
            border-radius: 50%;
            background: #22c55e;
            display: inline-block;
        }}

        .status-dot.speaking {{
            background: #16a34a;
            box-shadow: 0 0 0 5px rgba(34, 197, 94, 0.3);
            animation: pulse-ring 1.2s infinite;
        }}

        .status-dot.paused {{
            background: #eab308;
            box-shadow: 0 0 0 4px rgba(234, 179, 8, 0.25);
        }}

        @keyframes pulse-ring {{
            0% {{ transform: scale(0.9); opacity: 0.8; }}
            50% {{ transform: scale(1.3); opacity: 1; }}
            100% {{ transform: scale(0.9); opacity: 0.8; }}
        }}

        .voice-info {{
            font-size: 0.82rem;
            color: #4b5563;
            font-weight: 600;
        }}
    </style>
    </head>
    <body>

    <div class="voice-card">
        <div class="voice-header">
            <span class="voice-title">{lbl_title}</span>
            <span class="lang-badge">{'🇮🇳 हिंदी (hi-IN)' if is_hindi else '🌐 English (en-IN/en-US)'}</span>
        </div>

        <div class="voice-controls">
            <button id="btnPlay" class="btn btn-main" onclick="startSpeech()">
                {lbl_play}
            </button>
            <button id="btnPause" class="btn btn-secondary" onclick="pauseSpeech()" disabled>
                {lbl_pause}
            </button>
            <button id="btnResume" class="btn btn-secondary" onclick="resumeSpeech()" disabled>
                {lbl_resume}
            </button>
            <button id="btnStop" class="btn btn-danger" onclick="stopSpeech()" disabled>
                {lbl_stop}
            </button>
        </div>

        <div class="status-box">
            <div class="status-left">
                <span id="statusDot" class="status-dot"></span>
                <span id="statusText">{lbl_ready}</span>
            </div>
            <div id="voiceNotice" class="voice-info">Detecting voice...</div>
        </div>
    </div>

    <script>
        const fullText = {safe_text_json};
        const targetLang = {safe_lang_json};
        const isHindi = {safe_is_hindi_json};

        const synth = window.speechSynthesis;
        let chunks = [];
        let currentChunkIndex = 0;
        let isPaused = false;
        let keepAliveTimer = null;

        const btnPlay = document.getElementById("btnPlay");
        const btnPause = document.getElementById("btnPause");
        const btnResume = document.getElementById("btnResume");
        const btnStop = document.getElementById("btnStop");
        const statusText = document.getElementById("statusText");
        const statusDot = document.getElementById("statusDot");
        const voiceNotice = document.getElementById("voiceNotice");

        // Split long narrative into clean sentence chunks (prevents Chrome 15s cutoff bug)
        function prepareChunks(text) {{
            if (!text) return [];
            // Split by purna viram (।), period, exclamation, question mark, or newlines
            const raw = text.split(/[।!?\\.\\n]+/);
            return raw.map(s => s.trim()).filter(s => s.length > 0);
        }}

        chunks = prepareChunks(fullText);

        // SpeechSynthesis check
        if (!synth) {{
            statusText.innerText = "{lbl_unsupported}";
            statusDot.style.background = "#ef4444";
            btnPlay.disabled = true;
            btnPause.disabled = true;
            btnResume.disabled = true;
            btnStop.disabled = true;
            voiceNotice.innerText = "Speech API Unavailable";
        }}

        function getBestVoice() {{
            if (!synth) return null;
            const voices = synth.getVoices();
            if (!voices || voices.length === 0) return null;

            if (isHindi) {{
                // Prefer hi-IN voices
                const hiVoice = voices.find(v => 
                    (v.lang && (v.lang.toLowerCase() === 'hi-in' || v.lang.toLowerCase().startsWith('hi'))) ||
                    (v.name && v.name.toLowerCase().includes('hindi'))
                );
                if (hiVoice) return hiVoice;
                
                // Fallback to Indian English or first voice
                const inVoice = voices.find(v => v.lang && v.lang.toLowerCase() === 'en-in');
                if (inVoice) return inVoice;
                return voices[0];
            }} else {{
                // Prefer en-IN or en-US
                const enInVoice = voices.find(v => v.lang && v.lang.toLowerCase() === 'en-in');
                if (enInVoice) return enInVoice;
                const enUsVoice = voices.find(v => v.lang && (v.lang.toLowerCase() === 'en-us' || v.lang.toLowerCase().startsWith('en')));
                if (enUsVoice) return enUsVoice;
                return voices[0];
            }}
        }}

        function updateVoiceDisplay() {{
            if (!synth) return;
            const v = getBestVoice();
            if (!v) {{
                voiceNotice.innerText = "System Audio";
                return;
            }}
            if (isHindi) {{
                const isRealHindi = (v.lang && v.lang.toLowerCase().startsWith('hi')) || (v.name && v.name.toLowerCase().includes('hindi'));
                if (isRealHindi) {{
                    voiceNotice.innerText = "✓ आवाज़: " + v.name;
                }} else {{
                    voiceNotice.innerText = "⚠️ सूचना: हिंदी वॉयस उपलब्ध नहीं; सिस्टम आवाज़ उपयोग हो रही है।";
                }}
            }} else {{
                voiceNotice.innerText = "✓ Voice: " + v.name;
            }}
        }}

        if (synth && synth.onvoiceschanged !== undefined) {{
            synth.onvoiceschanged = updateVoiceDisplay;
        }}
        setTimeout(updateVoiceDisplay, 400);

        // Play chunks sequentially
        function speakCurrentChunk() {{
            if (!synth || currentChunkIndex >= chunks.length) {{
                finishSpeech();
                return;
            }}

            const chunkText = chunks[currentChunkIndex];
            const utterance = new SpeechSynthesisUtterance(chunkText);
            utterance.lang = targetLang;
            utterance.rate = isHindi ? 0.88 : 0.92; // Natural, clear pace for farmers
            utterance.pitch = 1.0;

            const voice = getBestVoice();
            if (voice) utterance.voice = voice;

            utterance.onstart = () => {{
                isPaused = false;
                statusDot.className = "status-dot speaking";
                const progress = "(" + (currentChunkIndex + 1) + "/" + chunks.length + ")";
                statusText.innerText = isHindi ? 
                    "🔊 रिपोर्ट सुनाई जा रही है " + progress : 
                    "🔊 Reading report " + progress;
                btnPlay.disabled = true;
                btnPause.disabled = false;
                btnResume.disabled = true;
                btnStop.disabled = false;
            }};

            utterance.onend = () => {{
                currentChunkIndex++;
                if (currentChunkIndex < chunks.length) {{
                    speakCurrentChunk();
                }} else {{
                    finishSpeech();
                }}
            }};

            utterance.onerror = (e) => {{
                if (e.error === 'interrupted' || e.error === 'canceled') return;
                currentChunkIndex++;
                if (currentChunkIndex < chunks.length) {{
                    speakCurrentChunk();
                }} else {{
                    finishSpeech();
                }}
            }};

            synth.speak(utterance);
        }}

        function startSpeech() {{
            if (!synth) return;
            synth.cancel();
            clearInterval(keepAliveTimer);
            currentChunkIndex = 0;
            isPaused = false;

            // Anti-timeout keepalive for Chromium browsers
            keepAliveTimer = setInterval(() => {{
                if (synth && synth.speaking && !synth.paused) {{
                    synth.resume();
                }}
            }}, 5000);

            speakCurrentChunk();
        }}

        function pauseSpeech() {{
            if (synth && synth.speaking && !synth.paused) {{
                synth.pause();
                isPaused = true;
                statusDot.className = "status-dot paused";
                statusText.innerText = isHindi ? "⏸️ आवाज़ रोकी गई है (Paused)" : "⏸️ Playback paused";
                btnPause.disabled = true;
                btnResume.disabled = false;
                btnStop.disabled = false;
            }}
        }}

        function resumeSpeech() {{
            if (synth && synth.paused) {{
                synth.resume();
                isPaused = false;
                statusDot.className = "status-dot speaking";
                statusText.innerText = isHindi ? "🔊 जारी... रिपोर्ट सुनाई जा रही है" : "🔊 Resumed reading report...";
                btnPause.disabled = false;
                btnResume.disabled = true;
                btnStop.disabled = false;
            }}
        }}

        function stopSpeech() {{
            if (synth) {{
                synth.cancel();
                clearInterval(keepAliveTimer);
                currentChunkIndex = 0;
                isPaused = false;
                statusDot.className = "status-dot";
                statusText.innerText = isHindi ? "⏹️ आवाज़ रोक दी गई है।" : "⏹️ Speech stopped.";
                btnPlay.disabled = false;
                btnPause.disabled = true;
                btnResume.disabled = true;
                btnStop.disabled = true;
            }}
        }}

        function finishSpeech() {{
            clearInterval(keepAliveTimer);
            currentChunkIndex = 0;
            isPaused = false;
            statusDot.className = "status-dot";
            statusText.innerText = isHindi ? "✅ पूरी रिपोर्ट पढ़ी जा चुकी है।" : "✅ Full report reading completed.";
            btnPlay.disabled = false;
            btnPause.disabled = true;
            btnResume.disabled = true;
            btnStop.disabled = true;
        }}

        // Clean up on component unload or reload
        window.addEventListener('beforeunload', () => {{
            if (synth) synth.cancel();
            clearInterval(keepAliveTimer);
        }});
    </script>
    </body>
    </html>
    """

    components.html(html_code, height=155)
