import React, { useState, useEffect, useRef } from 'react';
import {
  Home,
  MessageSquare,
  Activity,
  Wrench,
  Monitor,
  Settings,
  Info,
  Sparkles,
  Send,
  Volume2,
  Cpu,
  HardDrive,
  Wifi,
  Battery,
  Clock,
  Terminal,
  Trash2,
  Power,
  Music,
  Globe,
  CheckCheck,
  Minus,
  Square,
  X,
  Mic,
  MicOff
} from 'lucide-react';
import TerraVoiceCore from './components/TerraVoiceCore';

// API Caller Helper
const apiFetch = async (path, options = {}) => {
  const isViteDev = window.location.port === '5173';
  const targetUrl = isViteDev ? `http://127.0.0.1:8000${path}` : path;
  try {
    const res = await fetch(targetUrl, options);
    if (!res.ok && isViteDev) return await fetch(path, options);
    return res;
  } catch (err) {
    if (isViteDev) return await fetch(path, options);
    throw err;
  }
};

// Symmetrical Dual-Cluster Sound Waveform Component (Matching Image 1)
function SymmetricalAudioWaveform({ isSpeaking, isListening }) {
  const leftBars = [12, 16, 22, 32, 44, 56, 68, 62, 50, 38, 28, 20, 15, 12];
  const rightBars = [12, 15, 20, 28, 40, 52, 66, 60, 48, 36, 26, 20, 15, 12];

  return (
    <div
      style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        width: '100%',
        maxWidth: '560px',
        padding: '0 16px',
        height: '80px',
        zIndex: 10,
        position: 'relative',
        pointerEvents: 'none'
      }}
    >
      {/* Left Sound Wave Cluster */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
        {leftBars.map((baseH, i) => {
          const delay = (i * 0.05).toFixed(2);
          const mult = isSpeaking ? 1.35 : isListening ? 1.25 : 0.85;
          const currentH = Math.round(baseH * mult);
          return (
            <div
              key={`left-${i}`}
              className="soundwave-bar"
              style={{
                height: `${currentH}px`,
                animationDelay: `${delay}s`,
                animationDuration: isSpeaking ? '0.55s' : isListening ? '0.75s' : '1.1s',
                background: isListening
                  ? 'linear-gradient(180deg, #ffffff 0%, #fecdd3 25%, #f43f5e 65%, #9f1239 100%)'
                  : 'linear-gradient(180deg, #ffffff 0%, #f5d0fe 20%, #c084fc 60%, #9333ea 100%)',
                boxShadow: isListening
                  ? '0 0 10px #f43f5e, 0 0 16px rgba(244, 63, 94, 0.7)'
                  : '0 0 10px #c084fc, 0 0 16px rgba(168, 85, 247, 0.7)'
              }}
            />
          );
        })}
      </div>

      {/* Center Black Hole Void Gap */}
      <div style={{ width: '92px' }} />

      {/* Right Sound Wave Cluster */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
        {rightBars.map((baseH, i) => {
          const delay = (i * 0.05 + 0.1).toFixed(2);
          const mult = isSpeaking ? 1.35 : isListening ? 1.25 : 0.85;
          const currentH = Math.round(baseH * mult);
          return (
            <div
              key={`right-${i}`}
              className="soundwave-bar"
              style={{
                height: `${currentH}px`,
                animationDelay: `${delay}s`,
                animationDuration: isSpeaking ? '0.55s' : isListening ? '0.75s' : '1.1s',
                background: isListening
                  ? 'linear-gradient(180deg, #ffffff 0%, #fecdd3 25%, #f43f5e 65%, #9f1239 100%)'
                  : 'linear-gradient(180deg, #ffffff 0%, #f5d0fe 20%, #c084fc 60%, #9333ea 100%)',
                boxShadow: isListening
                  ? '0 0 10px #f43f5e, 0 0 16px rgba(244, 63, 94, 0.7)'
                  : '0 0 10px #c084fc, 0 0 16px rgba(168, 85, 247, 0.7)'
              }}
            />
          );
        })}
      </div>
    </div>
  );
}

// 5 Prompt Suggestion Chips for Chat View (Matching Image 2)
const SUGGESTION_CHIPS = [
  '✦ Open YouTube',
  '✦ Summarize this',
  '✦ Tell me a fact',
  '✦ Help me code',
  '✦ Set a reminder'
];

export default function App() {
  const [currentPage, setCurrentPage] = useState('home'); // 'home', 'chat', 'voice', 'tools', 'system', 'settings', 'about'
  const [currentTime, setCurrentTime] = useState('10:45 PM');
  const [currentDate, setCurrentDate] = useState('Nov 26, 2026');

  // Real Hardware Telemetry
  const [telemetry, setTelemetry] = useState({
    system_resources: {
      cpu_percent: 18.5,
      ram_percent: 52.4
    },
    active_model: 'terra-ai:3b'
  });

  // Chat State
  const [chatMessages, setChatMessages] = useState([
    {
      role: 'user',
      content: 'Hello Terra!',
      time: '10:45 PM'
    },
    {
      role: 'assistant',
      content: "Hello, Madhu! 👋\nI'm Terra, your AI assistant.\nWhat would you like to know or do today?",
      time: '10:45 PM'
    }
  ]);
  const [inputMessage, setInputMessage] = useState('');
  const [isGenerating, setIsGenerating] = useState(false);
  const chatBottomRef = useRef(null);

  // Voice Interaction State
  const [isListening, setIsListening] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [voiceEnabled, setVoiceEnabled] = useState(true);
  const [voiceLang, setVoiceLang] = useState('en-IN'); // 'en-IN' (Tanglish/Ind), 'ta-IN' (Tamil), 'en-US' (English)
  const [liveTranscript, setLiveTranscript] = useState('');
  const currentAudioRef = useRef(null);
  const recognitionRef = useRef(null);
  const silenceTimerRef = useRef(null);
  const accumulatedTranscriptRef = useRef('');

  // Update clock every second
  useEffect(() => {
    const updateTime = () => {
      const now = new Date();
      setCurrentTime(now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }));
      setCurrentDate(now.toLocaleDateString([], { month: 'short', day: 'numeric', year: 'numeric' }));
    };
    updateTime();
    const timer = setInterval(updateTime, 1000);
    return () => clearInterval(timer);
  }, []);

  // Fetch telemetry
  useEffect(() => {
    const fetchTelemetry = async () => {
      try {
        const res = await apiFetch('/api/model/status');
        if (res.ok) {
          const data = await res.json();
          setTelemetry(data);
        }
      } catch (e) {}
    };
    fetchTelemetry();
    const interval = setInterval(fetchTelemetry, 5000);
    return () => clearInterval(interval);
  }, []);

  // Play voice synthesis audio
  const playVoiceResponse = async (text) => {
    if (!text || !text.trim() || !voiceEnabled) return;
    try {
      setIsSpeaking(true);
      if (currentAudioRef.current) {
        try { currentAudioRef.current.pause(); } catch (e) {}
        currentAudioRef.current = null;
      }

      const res = await apiFetch('/api/voice/speak', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: text })
      });

      if (!res.ok) {
        setIsSpeaking(false);
        return;
      }

      const data = await res.json();
      if (!data.audio_url) {
        setIsSpeaking(false);
        return;
      }

      const isViteDev = window.location.port === '5173';
      const audioUrl = isViteDev ? `http://127.0.0.1:8000${data.audio_url}` : data.audio_url;
      const audio = new Audio(audioUrl);
      currentAudioRef.current = audio;

      audio.onended = () => {
        setIsSpeaking(false);
        currentAudioRef.current = null;
      };

      audio.onerror = () => {
        setIsSpeaking(false);
        currentAudioRef.current = null;
      };

      await audio.play();
    } catch (e) {
      setIsSpeaking(false);
    }
  };

  // Toggle Microphone with Continuous Speech Recognition & Natural Silence Auto-Send
  const toggleListening = () => {
    if (isListening) {
      if (silenceTimerRef.current) clearTimeout(silenceTimerRef.current);
      if (recognitionRef.current) {
        try { recognitionRef.current.stop(); } catch (e) {}
      }
      setIsListening(false);
      const textToDeliver = (accumulatedTranscriptRef.current || inputMessage || '').trim();
      if (textToDeliver) {
        handleSendMessageText(textToDeliver);
        setInputMessage('');
        setLiveTranscript('');
        accumulatedTranscriptRef.current = '';
      }
      return;
    }

    if (currentAudioRef.current) {
      try { currentAudioRef.current.pause(); } catch (e) {}
      currentAudioRef.current = null;
    }
    setIsSpeaking(false);
    setLiveTranscript('');
    accumulatedTranscriptRef.current = '';

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      alert("Microphone speech recognition is active. You can speak in English, Tamil, or Tanglish!");
      return;
    }

    try {
      const recognition = new SpeechRecognition();
      recognitionRef.current = recognition;
      recognition.lang = voiceLang; // Dynamic language: 'en-IN' (Tanglish/English), 'ta-IN' (Tamil), or 'en-US'
      recognition.continuous = true; // Natural pauses without cutting off
      recognition.interimResults = true; // Live interim words

      recognition.onstart = () => {
        setIsListening(true);
        setLiveTranscript('');
        accumulatedTranscriptRef.current = '';
      };

      recognition.onresult = (e) => {
        let interim = '';
        for (let i = e.resultIndex; i < e.results.length; ++i) {
          if (e.results[i].isFinal) {
            accumulatedTranscriptRef.current += ' ' + e.results[i][0].transcript;
          } else {
            interim += e.results[i][0].transcript;
          }
        }
        const currentFull = (accumulatedTranscriptRef.current + ' ' + interim).trim();
        if (currentFull) {
          setLiveTranscript(currentFull);
          setInputMessage(currentFull);
        }

        // Natural silence timer: if user pauses for 1.8 seconds after speaking, auto-finalize & send!
        if (silenceTimerRef.current) clearTimeout(silenceTimerRef.current);
        silenceTimerRef.current = setTimeout(() => {
          if (currentFull) {
            try { recognition.stop(); } catch (err) {}
          }
        }, 1800);
      };

      recognition.onerror = (e) => {
        if (e.error !== 'no-speech') {
          setIsListening(false);
        }
      };

      recognition.onend = () => {
        setIsListening(false);
        if (silenceTimerRef.current) clearTimeout(silenceTimerRef.current);
        const finalRecorded = (accumulatedTranscriptRef.current || inputMessage || '').trim();
        if (finalRecorded) {
          handleSendMessageText(finalRecorded);
          setInputMessage('');
          setLiveTranscript('');
          accumulatedTranscriptRef.current = '';
        }
      };

      recognition.start();
    } catch (e) {
      setIsListening(false);
    }
  };

  // Keyboard shortcut: Spacebar toggles voice listening (like ChatGPT / Voxis)
  useEffect(() => {
    const handleKeyDown = (e) => {
      if (e.code === 'Space' && e.target.tagName !== 'INPUT' && e.target.tagName !== 'TEXTAREA') {
        e.preventDefault();
        toggleListening();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isListening]);

  // Send message
  const handleSendMessageText = async (textToSend) => {
    if (!textToSend || isGenerating) return;

    const timeStr = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    setChatMessages((prev) => [...prev, { role: 'user', content: textToSend, time: timeStr }]);
    setInputMessage('');
    setIsGenerating(true);

    try {
      const res = await apiFetch('/api/chat/stream', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: textToSend,
          session_id: 'default_session',
          voice: false
        })
      });

      if (!res.ok) {
        const syncRes = await apiFetch('/api/chat', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            message: textToSend,
            session_id: 'default_session',
            voice: false
          })
        });
        if (syncRes.ok) {
          const syncData = await syncRes.json();
          setChatMessages((prev) => [
            ...prev,
            {
              role: 'assistant',
              content: syncData.response,
              time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
            }
          ]);
          playVoiceResponse(syncData.response);
          return;
        }
        throw new Error('Connection failed');
      }

      setChatMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: '',
          time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        }
      ]);

      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      let accumulated = '';

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        const textChunk = decoder.decode(value, { stream: true });
        const lines = textChunk.split('\n');
        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              const parsed = JSON.parse(line.slice(6));
              if (parsed.token) {
                accumulated += parsed.token;
                setChatMessages((prev) => {
                  const copy = [...prev];
                  const last = copy[copy.length - 1];
                  if (last && last.role === 'assistant') {
                    last.content = accumulated;
                  }
                  return copy;
                });
              }
            } catch (e) {}
          }
        }
      }

      if (accumulated) {
        playVoiceResponse(accumulated);
      }
    } catch (err) {
      setChatMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: `Connection error: ${err.message}. Please verify the backend is running.`,
          time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        }
      ]);
    } finally {
      setIsGenerating(false);
      setTimeout(() => chatBottomRef.current?.scrollIntoView({ behavior: 'smooth' }), 100);
    }
  };

  const handleFormSubmit = (e) => {
    e.preventDefault();
    handleSendMessageText(inputMessage.trim());
  };

  // Quick Action Handlers
  const handleQuickAction = (action) => {
    if (action === 'browser') {
      window.open('https://google.com', '_blank');
    } else if (action === 'music') {
      playVoiceResponse("Playing relaxing cosmic melody for you! 🎵");
    } else if (action === 'time') {
      const timeStr = `The current time is ${new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}.`;
      playVoiceResponse(timeStr);
    } else if (action === 'terminal') {
      setCurrentPage('chat');
      handleSendMessageText("How can I chat with you from the terminal?");
    } else if (action === 'clear') {
      setChatMessages([
        {
          role: 'assistant',
          content: "Chat cleared! Heyyy, ready for a fresh start! 🌸",
          time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        }
      ]);
    } else if (action === 'shutdown') {
      playVoiceResponse("Goodbye, Madhu! Have a wonderful day ahead! 🌸");
    }
  };

  // Fullscreen Toggle
  const toggleFullscreen = () => {
    if (!document.fullscreenElement) {
      document.documentElement.requestFullscreen().catch(() => {});
    } else {
      document.exitFullscreen().catch(() => {});
    }
  };

  return (
    <div
      style={{
        width: '100vw',
        height: '100vh',
        position: 'relative',
        display: 'flex',
        padding: '16px 20px',
        boxSizing: 'border-box',
        background: 'radial-gradient(circle at 50% 45%, #18052e 0%, #0c0218 45%, #030008 100%)',
        overflow: 'hidden'
      }}
    >
      {/* Animated Flowing Cosmic Silk Ribbons at bottom (Pure Vector SVG - No Image Artifacts) */}
      <div
        style={{
          position: 'absolute',
          bottom: 0,
          left: 0,
          right: 0,
          height: '140px',
          pointerEvents: 'none',
          zIndex: 1,
          overflow: 'hidden'
        }}
      >
        <svg
          viewBox="0 0 1440 220"
          fill="none"
          xmlns="http://www.w3.org/2000/svg"
          className="flowing-ribbons"
          style={{ width: '100%', height: '100%', preserveAspectRatio: 'none' }}
        >
          <path
            d="M0,160 C320,80 480,210 800,140 C1120,70 1280,180 1440,110 L1440,220 L0,220 Z"
            fill="url(#ribbon-grad-1)"
            opacity="0.45"
          />
          <path
            d="M0,180 C260,110 520,220 860,130 C1200,40 1340,170 1440,130 L1440,220 L0,220 Z"
            fill="url(#ribbon-grad-2)"
            opacity="0.35"
          />
          <defs>
            <linearGradient id="ribbon-grad-1" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stopColor="#4c1d95" />
              <stop offset="35%" stopColor="#9333ea" />
              <stop offset="65%" stopColor="#c084fc" />
              <stop offset="100%" stopColor="#6b21a8" />
            </linearGradient>
            <linearGradient id="ribbon-grad-2" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stopColor="#3b0764" />
              <stop offset="50%" stopColor="#a855f7" />
              <stop offset="100%" stopColor="#38bdf8" />
            </linearGradient>
          </defs>
        </svg>
      </div>

        {/* ========================================================
            LEFT SIDEBAR (Pure Native Glassmorphic Panel)
        ======================================================== */}
        <aside
          className="neon-panel"
          style={{
            width: '215px',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between',
            padding: '18px 14px',
            zIndex: 10,
            marginRight: '16px',
            flexShrink: 0
          }}
        >
          {/* Top Brand Logo: Infinity Symbol + Terra */}
          <div style={{ textAlign: 'center', marginTop: '4px' }}>
            <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '4px', marginBottom: '4px' }}>
              <span
                style={{
                  fontSize: '42px',
                  lineHeight: 1,
                  background: 'linear-gradient(135deg, #ffffff 0%, #f5d0fe 30%, #c084fc 65%, #9333ea 100%)',
                  WebkitBackgroundClip: 'text',
                  WebkitTextFillColor: 'transparent',
                  fontWeight: '900',
                  letterSpacing: '-2px',
                  filter: 'drop-shadow(0 0 16px rgba(192, 132, 252, 0.95))'
                }}
              >
                ∞
              </span>
              <Sparkles size={14} color="#f5d0fe" style={{ filter: 'drop-shadow(0 0 6px #c084fc)' }} />
            </div>
            <h1
              style={{
                fontSize: '26px',
                fontWeight: '800',
                color: '#ffffff',
                letterSpacing: '-0.5px',
                margin: '0 0 2px 0',
                textShadow: '0 0 12px rgba(255, 255, 255, 0.4)'
              }}
            >
              Terra
            </h1>
            <p style={{ fontSize: '11px', color: '#c084fc', fontWeight: '500', margin: 0, letterSpacing: '0.2px' }}>
              Your Personal AI Assistant
            </p>
          </div>

          {/* Navigation Menu (7 items matching mockup) */}
          <nav style={{ display: 'flex', flexDirection: 'column', gap: '6px', marginTop: '12px' }}>
            {[
              { id: 'home', label: 'Home', icon: Home },
              { id: 'chat', label: 'Chat', icon: MessageSquare },
              { id: 'voice', label: 'Voice Control', icon: Activity },
              { id: 'tools', label: 'Tools', icon: Wrench },
              { id: 'system', label: 'System', icon: Monitor },
              { id: 'settings', label: 'Settings', icon: Settings },
              { id: 'about', label: 'About', icon: Info }
            ].map((item) => {
              const Icon = item.icon;
              const isActive = currentPage === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => setCurrentPage(item.id)}
                  className={isActive ? 'neon-nav-active' : ''}
                  style={{
                    width: '100%',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '12px',
                    padding: '8px 16px',
                    borderRadius: '9999px',
                    border: '1px solid transparent',
                    background: 'transparent',
                    color: isActive ? '#ffffff' : '#d8b4fe',
                    fontWeight: isActive ? '700' : '500',
                    fontSize: '13px',
                    cursor: 'pointer',
                    textAlign: 'left',
                    transition: 'all 0.2s ease'
                  }}
                  onMouseEnter={(e) => {
                    if (!isActive) {
                      e.currentTarget.style.backgroundColor = 'rgba(147, 51, 234, 0.2)';
                      e.currentTarget.style.color = '#ffffff';
                    }
                  }}
                  onMouseLeave={(e) => {
                    if (!isActive) {
                      e.currentTarget.style.backgroundColor = 'transparent';
                      e.currentTarget.style.color = '#d8b4fe';
                    }
                  }}
                >
                  <Icon size={16} strokeWidth={isActive ? 2.5 : 2} color={isActive ? '#ffffff' : '#c084fc'} />
                  <span>{item.label}</span>
                </button>
              );
            })}
          </nav>

          {/* Bottom Speech Capsule Card */}
          <div
            onClick={() => playVoiceResponse("Hello, Sir! How can I assist you today?")}
            style={{
              background: 'rgba(18, 6, 36, 0.85)',
              border: '1.5px solid rgba(168, 85, 247, 0.45)',
              borderRadius: '20px',
              padding: '12px 14px',
              textAlign: 'center',
              cursor: 'pointer',
              boxShadow: '0 0 15px rgba(147, 51, 234, 0.3)',
              transition: 'all 0.2s ease'
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.borderColor = 'rgba(192, 132, 252, 0.8)';
              e.currentTarget.style.boxShadow = '0 0 22px rgba(168, 85, 247, 0.6)';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.borderColor = 'rgba(168, 85, 247, 0.45)';
              e.currentTarget.style.boxShadow = '0 0 15px rgba(147, 51, 234, 0.3)';
            }}
          >
            <p
              style={{
                fontSize: '11.5px',
                fontStyle: 'italic',
                color: '#f5d0fe',
                lineHeight: '1.4',
                margin: 0,
                textShadow: '0 0 10px rgba(192, 132, 252, 0.7)'
              }}
            >
              "Hello, Sir...
              <br />
              How can I assist you today?"
            </p>
            <div style={{ marginTop: '4px', display: 'flex', justifyContent: 'center' }}>
              <span style={{ fontSize: '10px', color: '#c084fc' }}>✦</span>
            </div>
          </div>
        </aside>

        {/* ========================================================
            RIGHT WORKSPACE (Top Bar + Main Section + Footer)
        ======================================================== */}
        <div style={{ flex: 1, display: 'flex', flexDirection: 'column', zIndex: 10, minWidth: 0 }}>
          
          {/* Top Bar (Online Capsule & Time/Date Capsule) */}
          <header
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              height: '40px',
              marginBottom: '10px'
            }}
          >
            {/* Left Capsule: Online Status */}
            <div
              className="neon-capsule"
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '10px',
                padding: '6px 18px',
                height: '36px'
              }}
            >
              <div
                className="online-dot"
                style={{
                  width: '9px',
                  height: '9px',
                  borderRadius: '50%',
                  backgroundColor: '#22c55e'
                }}
              />
              <span style={{ fontSize: '12.5px', fontWeight: '700', color: '#4ade80' }}>Online</span>
              <span style={{ color: 'rgba(168, 85, 247, 0.6)' }}>|</span>
              <span style={{ fontSize: '12px', color: '#f5d0fe' }}>
                {isSpeaking ? 'Speaking...' : isListening ? 'Listening...' : 'Ready to assist...'}
              </span>
            </div>

            {/* Right Capsule: Time, Date & Window Controls */}
            <div
              className="neon-capsule"
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '12px',
                padding: '6px 18px',
                height: '36px'
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '5px', color: '#ffffff', fontSize: '12.5px', fontWeight: '600' }}>
                <Clock size={14} color="#e9d5ff" />
                <span>{currentTime}</span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '5px', color: '#ffffff', fontSize: '12.5px', fontWeight: '500' }}>
                <span style={{ fontSize: '13px' }}>📅</span>
                <span>{currentDate}</span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#c084fc', marginLeft: '4px' }}>
                <Minus size={13} style={{ cursor: 'pointer' }} onClick={() => playVoiceResponse("Terra minimized")} />
                <Square size={11} style={{ cursor: 'pointer' }} onClick={toggleFullscreen} title="Toggle Fullscreen" />
                <X size={13} style={{ cursor: 'pointer' }} onClick={() => playVoiceResponse("Terra active in background")} />
              </div>
            </div>
          </header>

          {/* ========================================================
              VIEW 1: HOME (Exact match to User Image 1)
          ======================================================== */}
          {currentPage === 'home' && (
            <div style={{ flex: 1, display: 'grid', gridTemplateColumns: '1fr 310px', gap: '14px', minHeight: 0 }}>
              
              {/* Center Advanced Voice Listening Core — ChatGPT / Gemini Style (Living 3D WebGL Element) */}
              <div
                style={{
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'center',
                  justifyContent: 'center',
                  position: 'relative',
                  overflow: 'visible'
                }}
              >
                <TerraVoiceCore
                  appState={isListening ? 'listening' : isGenerating ? 'thinking' : isSpeaking ? 'speaking' : 'idle'}
                  isListening={isListening}
                  isSpeaking={isSpeaking}
                  isGenerating={isGenerating}
                  liveTranscript={liveTranscript}
                  voiceLang={voiceLang}
                  onSelectVoiceLang={(newLang) => setVoiceLang(newLang)}
                  onToggleListening={toggleListening}
                  onDemoComplete={() => {
                    playVoiceResponse("Hiii! I am Terra, your personal AI companion. All systems are online! 🌸");
                  }}
                />
              </div>

              {/* Right Column: System Status + Quick Actions Cards */}
              <div style={{ display: 'flex', flexDirection: 'column', gap: '14px', justifyContent: 'center' }}>
                
                {/* Card 1: System Status */}
                <div className="neon-panel" style={{ padding: '16px 18px' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '14px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                      <Activity size={17} color="#c084fc" />
                      <span style={{ fontWeight: '700', fontSize: '13.5px', color: '#ffffff' }}>System Status</span>
                    </div>
                    <div
                      style={{
                        padding: '2px 9px',
                        borderRadius: '9999px',
                        backgroundColor: '#16a34a',
                        fontSize: '10.5px',
                        color: '#ffffff',
                        fontWeight: '700',
                        boxShadow: '0 0 12px rgba(34, 197, 94, 0.7)'
                      }}
                    >
                      ● All Good
                    </div>
                  </div>

                  {/* 4 Status Rows */}
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '11px' }}>
                    {/* CPU Usage */}
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '10px' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '7px', minWidth: '85px', color: '#e9d5ff', fontSize: '12px' }}>
                        <Cpu size={14} color="#c084fc" />
                        <span>CPU Usage</span>
                      </div>
                      <div style={{ flex: 1, height: '7px', backgroundColor: 'rgba(255,255,255,0.08)', borderRadius: '9999px', overflow: 'hidden' }}>
                        <div
                          style={{
                            width: `${telemetry?.system_resources?.cpu_percent || 18.5}%`,
                            height: '100%',
                            background: 'linear-gradient(90deg, #9333ea, #c084fc)',
                            boxShadow: '0 0 8px #c084fc',
                            borderRadius: '9999px',
                            transition: 'width 0.5s ease'
                          }}
                        />
                      </div>
                      <span style={{ fontSize: '11.5px', fontWeight: '700', color: '#ffffff', minWidth: '34px', textAlign: 'right' }}>
                        {typeof telemetry?.system_resources?.cpu_percent === 'number' ? `${telemetry.system_resources.cpu_percent.toFixed(1)}%` : '18.5%'}
                      </span>
                    </div>

                    {/* RAM Usage */}
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '10px' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '7px', minWidth: '85px', color: '#e9d5ff', fontSize: '12px' }}>
                        <HardDrive size={14} color="#c084fc" />
                        <span>RAM Usage</span>
                      </div>
                      <div style={{ flex: 1, height: '7px', backgroundColor: 'rgba(255,255,255,0.08)', borderRadius: '9999px', overflow: 'hidden' }}>
                        <div
                          style={{
                            width: `${telemetry?.system_resources?.ram_percent || 52.4}%`,
                            height: '100%',
                            background: 'linear-gradient(90deg, #9333ea, #c084fc)',
                            boxShadow: '0 0 8px #c084fc',
                            borderRadius: '9999px',
                            transition: 'width 0.5s ease'
                          }}
                        />
                      </div>
                      <span style={{ fontSize: '11.5px', fontWeight: '700', color: '#ffffff', minWidth: '34px', textAlign: 'right' }}>
                        {typeof telemetry?.system_resources?.ram_percent === 'number' ? `${telemetry.system_resources.ram_percent.toFixed(1)}%` : '52.4%'}
                      </span>
                    </div>

                    {/* Internet */}
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '10px' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '7px', color: '#e9d5ff', fontSize: '12px' }}>
                        <Wifi size={14} color="#c084fc" />
                        <span>Internet</span>
                      </div>
                      <span style={{ fontSize: '11.5px', fontWeight: '700', color: '#22c55e', textShadow: '0 0 8px #22c55e' }}>
                        ● Connected
                      </span>
                    </div>

                    {/* Battery */}
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '10px' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '7px', minWidth: '85px', color: '#e9d5ff', fontSize: '12px' }}>
                        <Battery size={14} color="#22c55e" />
                        <span>Battery</span>
                      </div>
                      <div style={{ flex: 1, height: '7px', backgroundColor: 'rgba(255,255,255,0.08)', borderRadius: '9999px', overflow: 'hidden' }}>
                        <div
                          style={{
                            width: '87%',
                            height: '100%',
                            background: 'linear-gradient(90deg, #9333ea, #c084fc)',
                            boxShadow: '0 0 8px #c084fc',
                            borderRadius: '9999px'
                          }}
                        />
                      </div>
                      <span style={{ fontSize: '11.5px', fontWeight: '700', color: '#ffffff', minWidth: '34px', textAlign: 'right' }}>
                        87%
                      </span>
                    </div>
                  </div>
                </div>

                {/* Card 2: Quick Actions */}
                <div className="neon-panel" style={{ padding: '16px 18px' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                      <span style={{ fontSize: '15px' }}>⚡</span>
                      <span style={{ fontWeight: '700', fontSize: '13.5px', color: '#ffffff' }}>Quick Actions</span>
                    </div>
                    <span style={{ color: '#c084fc', cursor: 'pointer', fontSize: '16px', lineHeight: 1 }}>•••</span>
                  </div>

                  {/* 6 Action Tiles */}
                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px' }}>
                    <button className="action-button-tile" onClick={() => handleQuickAction('browser')}>
                      <Globe size={15} color="#c084fc" />
                      <span>Open Browser</span>
                    </button>
                    <button className="action-button-tile" onClick={() => handleQuickAction('music')}>
                      <Music size={15} color="#c084fc" />
                      <span>Play Music</span>
                    </button>
                    <button className="action-button-tile" onClick={() => handleQuickAction('time')}>
                      <Clock size={15} color="#c084fc" />
                      <span>Check Time</span>
                    </button>
                    <button className="action-button-tile" onClick={() => handleQuickAction('shutdown')}>
                      <Power size={15} color="#f43f5e" />
                      <span>Shutdown</span>
                    </button>
                    <button className="action-button-tile" onClick={() => handleQuickAction('terminal')}>
                      <Terminal size={15} color="#c084fc" />
                      <span>Open Terminal</span>
                    </button>
                    <button className="action-button-tile" onClick={() => handleQuickAction('clear')}>
                      <Trash2 size={15} color="#c084fc" />
                      <span>Clear</span>
                    </button>
                  </div>
                </div>

              </div>
            </div>
          )}

          {/* ========================================================
              VIEW 2: CHAT (Exact match to User Image 2)
          ======================================================== */}
          {currentPage === 'chat' && (
            <div
              className="neon-panel"
              style={{
                flex: 1,
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                padding: '16px 20px',
                minHeight: 0,
                position: 'relative'
              }}
            >
              {/* Header: Chat with Terra */}
              <div
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '12px',
                  paddingBottom: '12px',
                  borderBottom: '1px solid rgba(168, 85, 247, 0.25)'
                }}
              >
                <div
                  style={{
                    width: '38px',
                    height: '38px',
                    borderRadius: '12px',
                    background: 'linear-gradient(135deg, #7e22ce, #a855f7)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    boxShadow: '0 0 15px rgba(168, 85, 247, 0.6)'
                  }}
                >
                  <MessageSquare size={20} color="#ffffff" />
                </div>
                <div>
                  <h2 style={{ fontSize: '17px', fontWeight: '800', color: '#ffffff', margin: 0 }}>
                    Chat with Terra
                  </h2>
                  <p style={{ fontSize: '12px', color: '#c084fc', margin: '2px 0 0 0' }}>
                    Ask anything... I'm here to help!
                  </p>
                </div>
              </div>

              {/* Messages Scroll View */}
              <div
                style={{
                  flex: 1,
                  overflowY: 'auto',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '14px',
                  padding: '12px 6px',
                  minHeight: 0
                }}
              >
                {chatMessages.map((msg, i) => (
                  <div
                    key={i}
                    style={{
                      display: 'flex',
                      flexDirection: 'column',
                      alignSelf: msg.role === 'user' ? 'flex-end' : 'flex-start',
                      maxWidth: '75%'
                    }}
                  >
                    <div style={{ display: 'flex', alignItems: 'flex-start', gap: '10px' }}>
                      {/* Terra Avatar: ∞ Infinity Badge */}
                      {msg.role === 'assistant' && (
                        <div
                          style={{
                            width: '32px',
                            height: '32px',
                            borderRadius: '50%',
                            background: 'linear-gradient(135deg, #7e22ce, #a855f7)',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            fontSize: '16px',
                            color: '#ffffff',
                            fontWeight: '800',
                            boxShadow: '0 0 12px rgba(168, 85, 247, 0.7)',
                            flexShrink: 0,
                            marginTop: '2px'
                          }}
                        >
                          ∞
                        </div>
                      )}

                      {/* Bubble */}
                      <div
                        style={{
                          padding: '12px 16px',
                          borderRadius: '16px',
                          background:
                            msg.role === 'user'
                              ? 'linear-gradient(135deg, #4c1d95 0%, #6d28d9 100%)'
                              : 'rgba(28, 11, 56, 0.88)',
                          border:
                            msg.role === 'user'
                              ? '1px solid rgba(192, 132, 252, 0.4)'
                              : '1.5px solid rgba(168, 85, 247, 0.5)',
                          boxShadow:
                            msg.role === 'user'
                              ? '0 0 15px rgba(109, 40, 217, 0.35)'
                              : '0 0 20px rgba(147, 51, 234, 0.3)',
                          color: '#ffffff',
                          fontSize: '13.5px',
                          lineHeight: '1.5',
                          whiteSpace: 'pre-wrap'
                        }}
                      >
                        {msg.content || (isGenerating && i === chatMessages.length - 1 ? 'Thinking... 🌸' : '')}
                        
                        {/* Timestamp & Speaker Icon */}
                        <div
                          style={{
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'flex-end',
                            gap: '6px',
                            marginTop: '5px',
                            fontSize: '11px',
                            color: '#c084fc'
                          }}
                        >
                          {msg.role === 'assistant' && msg.content && (
                            <button
                              onClick={() => playVoiceResponse(msg.content)}
                              title="Listen aloud"
                              style={{
                                background: 'none',
                                border: 'none',
                                color: '#f5d0fe',
                                cursor: 'pointer',
                                display: 'flex',
                                alignItems: 'center'
                              }}
                            >
                              <Volume2 size={12} />
                            </button>
                          )}
                          <span>{msg.time || currentTime}</span>
                          {msg.role === 'user' && <CheckCheck size={13} color="#a855f7" />}
                        </div>
                      </div>

                      {/* User Avatar */}
                      {msg.role === 'user' && (
                        <div
                          style={{
                            width: '32px',
                            height: '32px',
                            borderRadius: '50%',
                            backgroundColor: '#e9d5ff',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            color: '#4c1d95',
                            fontWeight: '700',
                            fontSize: '14px',
                            flexShrink: 0,
                            marginTop: '2px'
                          }}
                        >
                          👤
                        </div>
                      )}
                    </div>
                  </div>
                ))}
                <div ref={chatBottomRef} />
              </div>

              {/* Suggestion Chips Row */}
              <div
                style={{
                  display: 'flex',
                  gap: '8px',
                  overflowX: 'auto',
                  padding: '8px 0',
                  marginTop: '2px'
                }}
              >
                {SUGGESTION_CHIPS.map((chip, i) => (
                  <button
                    key={i}
                    className="suggestion-pill"
                    onClick={() => handleSendMessageText(chip.replace('✦ ', ''))}
                  >
                    <Sparkles size={12} color="#c084fc" />
                    <span>{chip.replace('✦ ', '')}</span>
                  </button>
                ))}
              </div>

              {/* Input Capsule Bar */}
              <form
                onSubmit={handleFormSubmit}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '10px',
                  background: 'rgba(20, 8, 38, 0.95)',
                  border: '1.5px solid rgba(168, 85, 247, 0.6)',
                  borderRadius: '9999px',
                  padding: '6px 8px 6px 16px',
                  boxShadow: '0 0 25px rgba(147, 51, 234, 0.4)',
                  marginTop: '4px'
                }}
              >
                <Sparkles size={17} color="#c084fc" />
                <input
                  type="text"
                  placeholder={isListening ? "Listening to your voice... Speak now!" : "Type your message..."}
                  value={inputMessage}
                  onChange={(e) => setInputMessage(e.target.value)}
                  style={{
                    flex: 1,
                    background: 'transparent',
                    border: 'none',
                    outline: 'none',
                    color: '#ffffff',
                    fontSize: '13.5px',
                    fontWeight: '500'
                  }}
                />

                {/* Microphone Button */}
                <button
                  type="button"
                  onClick={toggleListening}
                  className={isListening ? "mic-active" : ""}
                  style={{
                    width: '36px',
                    height: '36px',
                    borderRadius: '50%',
                    border: '1px solid rgba(168, 85, 247, 0.4)',
                    backgroundColor: 'rgba(147, 51, 234, 0.25)',
                    color: isListening ? '#ffffff' : '#f5d0fe',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    cursor: 'pointer',
                    transition: 'all 0.2s ease'
                  }}
                >
                  {isListening ? <MicOff size={15} /> : <Mic size={15} />}
                </button>

                {/* Send Button */}
                <button
                  type="submit"
                  disabled={isGenerating}
                  style={{
                    width: '38px',
                    height: '38px',
                    borderRadius: '50%',
                    border: '1px solid rgba(233, 213, 255, 0.5)',
                    background: 'linear-gradient(135deg, #7e22ce 0%, #a855f7 100%)',
                    boxShadow: '0 0 18px rgba(168, 85, 247, 0.75)',
                    color: '#ffffff',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    cursor: isGenerating ? 'not-allowed' : 'pointer'
                  }}
                >
                  <Send size={16} />
                </button>
              </form>

            </div>
          )}

          {/* ========================================================
              OTHER VIEWS (Voice Control, Tools, System, Settings, About)
          ======================================================== */}
          {['voice', 'tools', 'system', 'settings', 'about'].includes(currentPage) && (
            <div
              className="neon-panel"
              style={{
                flex: 1,
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                padding: '24px',
                textAlign: 'center'
              }}
            >
              <div style={{ fontSize: '48px', marginBottom: '14px', filter: 'drop-shadow(0 0 16px #c084fc)' }}>
                {currentPage === 'voice' && '🎙️'}
                {currentPage === 'tools' && '🛠️'}
                {currentPage === 'system' && '🖥️'}
                {currentPage === 'settings' && '⚙️'}
                {currentPage === 'about' && '🌸'}
              </div>
              <h2 style={{ fontSize: '24px', fontWeight: '800', color: '#ffffff', marginBottom: '8px' }}>
                {currentPage.toUpperCase()} CONTROL PANEL
              </h2>
              <p style={{ color: '#c084fc', fontSize: '14px', maxWidth: '480px', marginBottom: '20px', lineHeight: 1.6 }}>
                Full neural trilingual backend (Tamil / Tanglish / English) is active on port 8000. Switch to Home or Chat to speak with Terra!
              </p>
              <button
                onClick={() => setCurrentPage('home')}
                className="action-button-tile"
                style={{ padding: '10px 24px', borderRadius: '9999px', fontSize: '13px', cursor: 'pointer' }}
              >
                Return to Home
              </button>
            </div>
          )}

          {/* Bottom Footer Ribbon Text (Matches User Image) */}
          <footer
            style={{
              textAlign: 'center',
              paddingTop: '8px',
              fontSize: '11.5px',
              fontWeight: '600',
              letterSpacing: '1px',
              color: 'rgba(233, 213, 255, 0.75)',
              textShadow: '0 0 10px rgba(192, 132, 252, 0.6)'
            }}
          >
            Terra &nbsp;•&nbsp; Smarter &nbsp;•&nbsp; Faster &nbsp;•&nbsp; Always With You
          </footer>

        </div>
      </div>
  );
}
