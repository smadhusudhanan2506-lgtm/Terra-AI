import React, { useEffect, useRef, useState, useCallback } from 'react';
import * as THREE from 'three';
import { motion, AnimatePresence } from 'framer-motion';
import { Mic, Brain, Sparkles, Check, Volume2, Radio, Play } from 'lucide-react';

/**
 * Advanced Voice Listening Animation — ChatGPT / Gemini Style
 * Living, reactive 3D visual element with WebGL, Web Audio API, and Framer Motion.
 */
export default function TerraVoiceCore({
  appState = 'idle', // 'idle' | 'listening' | 'thinking' | 'analyzing' | 'speaking' | 'ready'
  onToggleListening,
  onSpeechRecognized,
  isListening = false,
  isSpeaking = false,
  isGenerating = false,
  liveTranscript = '',
  voiceLang = 'en-IN',
  onSelectVoiceLang,
  onDemoComplete
}) {
  const mountRef = useRef(null);
  const canvasRef = useRef(null);

  // Audio Analysis State
  const [amplitude, setAmplitude] = useState(0);
  const [freqData, setFreqData] = useState(new Array(28).fill(10));
  const [micError, setMicError] = useState(null);

  // 5-Second Demo Sequence State
  const [isDemoRunning, setIsDemoRunning] = useState(false);
  const [demoState, setDemoState] = useState('idle');
  const [demoTimer, setDemoTimer] = useState(0);

  // Effective state: demo overrides appState when running
  const effectiveState = isDemoRunning
    ? demoState
    : isListening
    ? 'listening'
    : isGenerating
    ? 'thinking'
    : isSpeaking
    ? 'speaking'
    : appState;

  // Audio Context & Stream Refs
  const audioCtxRef = useRef(null);
  const analyserRef = useRef(null);
  const streamRef = useRef(null);
  const animFrameRef = useRef(null);
  const threeAnimFrameRef = useRef(null);

  // Three.js Scene References
  const sceneRef = useRef(null);
  const rendererRef = useRef(null);
  const coreMeshRef = useRef(null);
  const innerMeshRef = useRef(null);
  const ringsRef = useRef([]);
  const particlesRef = useRef(null);
  const particleGeoRef = useRef(null);

  // -------------------------------------------------------------
  // 1. THREE.JS 3D LIVING VOICE CORE
  // -------------------------------------------------------------
  useEffect(() => {
    const width = 360;
    const height = 360;

    const scene = new THREE.Scene();
    sceneRef.current = scene;

    const camera = new THREE.PerspectiveCamera(50, width / height, 0.1, 1000);
    camera.position.z = 7;

    const renderer = new THREE.WebGLRenderer({
      canvas: canvasRef.current,
      alpha: true,
      antialias: true
    });
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    rendererRef.current = renderer;

    // Ambient & Point Lights
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.8);
    scene.add(ambientLight);

    const purpleLight = new THREE.PointLight(0xa855f7, 3.5, 50);
    purpleLight.position.set(2, 3, 4);
    scene.add(purpleLight);

    const cyanLight = new THREE.PointLight(0x38bdf8, 2.5, 50);
    cyanLight.position.set(-3, -2, 3);
    scene.add(cyanLight);

    // 1. Central Pulsing Icosahedron Orb
    const coreGeo = new THREE.IcosahedronGeometry(1.35, 3);
    const coreMat = new THREE.MeshStandardMaterial({
      color: 0x9333ea,
      emissive: 0x6b21a8,
      emissiveIntensity: 0.9,
      roughness: 0.15,
      metalness: 0.85,
      wireframe: false,
      transparent: true,
      opacity: 0.82
    });
    const coreMesh = new THREE.Mesh(coreGeo, coreMat);
    scene.add(coreMesh);
    coreMeshRef.current = coreMesh;

    // Inner Glowing Core
    const innerGeo = new THREE.SphereGeometry(0.9, 32, 32);
    const innerMat = new THREE.MeshBasicMaterial({
      color: 0xe9d5ff,
      transparent: true,
      opacity: 0.45
    });
    const innerMesh = new THREE.Mesh(innerGeo, innerMat);
    scene.add(innerMesh);
    innerMeshRef.current = innerMesh;

    // 2. Orbital Energy Rings (3 tilted concentric rings)
    const ringConfigs = [
      { radius: 1.85, tube: 0.025, color: 0x38bdf8, tiltX: 0.8, tiltY: 0.3, speed: 0.012 },
      { radius: 2.15, tube: 0.03, color: 0xc084fc, tiltX: -0.6, tiltY: 0.9, speed: -0.015 },
      { radius: 2.45, tube: 0.025, color: 0xf43f5e, tiltX: 1.1, tiltY: -0.5, speed: 0.018 }
    ];

    const rings = [];
    ringConfigs.forEach((cfg) => {
      const ringGeo = new THREE.TorusGeometry(cfg.radius, cfg.tube, 16, 100);
      const ringMat = new THREE.MeshBasicMaterial({
        color: cfg.color,
        transparent: true,
        opacity: 0.75
      });
      const ringMesh = new THREE.Mesh(ringGeo, ringMat);
      ringMesh.rotation.x = cfg.tiltX;
      ringMesh.rotation.y = cfg.tiltY;
      ringMesh.userData = { speed: cfg.speed, baseRadius: cfg.radius };
      scene.add(ringMesh);
      rings.push(ringMesh);
    });
    ringsRef.current = rings;

    // 3. Swirling Particle Cloud (240 cosmic energy particles)
    const particleCount = 240;
    const particleGeo = new THREE.BufferGeometry();
    const positions = new Float32Array(particleCount * 3);
    const scales = new Float32Array(particleCount);
    const colors = new Float32Array(particleCount * 3);

    const c1 = new THREE.Color(0x38bdf8); // Cyan
    const c2 = new THREE.Color(0xc084fc); // Violet
    const c3 = new THREE.Color(0xf43f5e); // Pink/Rose

    for (let i = 0; i < particleCount; i++) {
      const theta = Math.random() * Math.PI * 2;
      const phi = Math.acos(Math.random() * 2 - 1);
      const r = 2.0 + Math.random() * 1.5;

      positions[i * 3] = r * Math.sin(phi) * Math.cos(theta);
      positions[i * 3 + 1] = r * Math.sin(phi) * Math.sin(theta);
      positions[i * 3 + 2] = r * Math.cos(phi);

      scales[i] = Math.random();

      const mixed = Math.random() > 0.5 ? c1.clone().lerp(c2, Math.random()) : c2.clone().lerp(c3, Math.random());
      colors[i * 3] = mixed.r;
      colors[i * 3 + 1] = mixed.g;
      colors[i * 3 + 2] = mixed.b;
    }

    particleGeo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
    particleGeo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
    particleGeoRef.current = particleGeo;

    const particleMat = new THREE.PointsMaterial({
      size: 0.065,
      vertexColors: true,
      transparent: true,
      opacity: 0.85,
      blending: THREE.AdditiveBlending
    });
    const particles = new THREE.Points(particleGeo, particleMat);
    scene.add(particles);
    particlesRef.current = particles;

    // Render Loop
    let clock = new THREE.Clock();

    const animateThree = () => {
      threeAnimFrameRef.current = requestAnimationFrame(animateThree);
      const elapsedTime = clock.getElapsedTime();

      // Core breath oscillation
      if (coreMeshRef.current) {
        coreMeshRef.current.rotation.x = elapsedTime * 0.15;
        coreMeshRef.current.rotation.y = elapsedTime * 0.22;
      }
      if (innerMeshRef.current) {
        innerMeshRef.current.rotation.y = -elapsedTime * 0.3;
      }

      // Orbital Rings Rotation
      ringsRef.current.forEach((ring) => {
        ring.rotation.z += ring.userData.speed;
        ring.rotation.x += ring.userData.speed * 0.3;
      });

      // Particle Cloud Rotation
      if (particlesRef.current) {
        particlesRef.current.rotation.y = elapsedTime * 0.08;
        particlesRef.current.rotation.x = elapsedTime * 0.04;
      }

      renderer.render(scene, camera);
    };

    animateThree();

    return () => {
      if (threeAnimFrameRef.current) cancelAnimationFrame(threeAnimFrameRef.current);
      renderer.dispose();
    };
  }, []);

  // -------------------------------------------------------------
  // 2. REAL-TIME AUDIO AMPLITUDE -> THREE.JS DYNAMICS
  // -------------------------------------------------------------
  useEffect(() => {
    // Determine dynamic speed and scale multiplier based on state
    let speedMult = 1.0;
    let baseScale = 1.0;
    let emissiveCol = 0x6b21a8;

    if (effectiveState === 'listening') {
      speedMult = 1.5 + amplitude * 3.0;
      baseScale = 1.05 + amplitude * 0.45;
      emissiveCol = 0x38bdf8; // Neon cyan glow when listening
    } else if (effectiveState === 'thinking') {
      speedMult = 2.4;
      baseScale = 1.15 + Math.sin(Date.now() * 0.008) * 0.08;
      emissiveCol = 0xc084fc; // Purple thought acceleration
    } else if (effectiveState === 'analyzing') {
      speedMult = 3.2;
      baseScale = 1.25 + Math.sin(Date.now() * 0.012) * 0.12;
      emissiveCol = 0xf43f5e; // Radiant high-energy spark
    } else if (effectiveState === 'speaking') {
      speedMult = 2.0;
      baseScale = 1.12 + Math.sin(Date.now() * 0.01) * 0.1;
      emissiveCol = 0x9333ea;
    } else if (effectiveState === 'ready') {
      speedMult = 0.8;
      baseScale = 1.0;
      emissiveCol = 0x22c55e; // Green checkmark settling
    }

    if (coreMeshRef.current) {
      coreMeshRef.current.scale.set(baseScale, baseScale, baseScale);
      coreMeshRef.current.material.emissive.setHex(emissiveCol);
      coreMeshRef.current.material.emissiveIntensity = 0.8 + (effectiveState === 'listening' ? amplitude * 1.5 : 0.3);
    }

    if (innerMeshRef.current) {
      const innerScale = baseScale * 0.85;
      innerMeshRef.current.scale.set(innerScale, innerScale, innerScale);
    }

    ringsRef.current.forEach((ring) => {
      ring.userData.speed = ring.userData.speed > 0 ? 0.012 * speedMult : -0.015 * speedMult;
    });
  }, [amplitude, effectiveState]);

  // -------------------------------------------------------------
  // 3. WEB AUDIO API - REAL MICROPHONE ANALYZER
  // -------------------------------------------------------------
  const startAudioAnalysis = async () => {
    try {
      setMicError(null);
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      streamRef.current = stream;

      const audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      audioCtxRef.current = audioCtx;

      const analyser = audioCtx.createAnalyser();
      analyser.fftSize = 64; // 32 frequency bins
      analyser.smoothingTimeConstant = 0.75;
      analyserRef.current = analyser;

      const source = audioCtx.createMediaStreamSource(stream);
      source.connect(analyser);

      const bufferLength = analyser.frequencyBinCount;
      const dataArray = new Uint8Array(bufferLength);

      const checkAudio = () => {
        if (!analyserRef.current) return;
        animFrameRef.current = requestAnimationFrame(checkAudio);

        analyser.getByteFrequencyData(dataArray);

        // Compute average volume amplitude
        let sum = 0;
        for (let i = 0; i < bufferLength; i++) {
          sum += dataArray[i];
        }
        const avg = sum / bufferLength / 255.0; // 0.0 to 1.0
        setAmplitude(avg);

        // Map 28 waveform bars (14 left + 14 right)
        const mappedBars = [];
        for (let i = 0; i < 28; i++) {
          const binIndex = i < 14 ? i : 27 - i;
          const val = dataArray[binIndex] || 0;
          const barHeight = Math.max(10, Math.round((val / 255.0) * 65 + 10));
          mappedBars.push(barHeight);
        }
        setFreqData(mappedBars);
      };

      checkAudio();
    } catch (err) {
      console.warn("Microphone access unavailable or denied:", err);
      setMicError("Microphone permission denied. Click to retry or use text chat.");
    }
  };

  const stopAudioAnalysis = () => {
    if (animFrameRef.current) cancelAnimationFrame(animFrameRef.current);
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((t) => t.stop());
      streamRef.current = null;
    }
    if (audioCtxRef.current) {
      try { audioCtxRef.current.close(); } catch (e) {}
      audioCtxRef.current = null;
    }
    setAmplitude(0);
    setFreqData(new Array(28).fill(10));
  };

  useEffect(() => {
    if (isListening) {
      startAudioAnalysis();
    } else {
      stopAudioAnalysis();
    }
    return () => stopAudioAnalysis();
  }, [isListening]);

  // -------------------------------------------------------------
  // 4. FIVE-SECOND REFERENCE ANIMATION SEQUENCE
  // -------------------------------------------------------------
  const triggerFiveSecondDemo = useCallback(() => {
    if (isDemoRunning) return;
    setIsDemoRunning(true);
    setDemoTimer(0);

    // 0–1s: Idle galaxy with slowly rotating purple energy rings.
    setDemoState('idle');

    // 1–2s: Listening mode. The microphone appears, the orb begins pulsing, waveform active.
    setTimeout(() => {
      setDemoState('listening');
      setAmplitude(0.65);
      setFreqData([15, 22, 35, 48, 62, 54, 42, 30, 22, 16, 14, 12, 10, 10, 10, 10, 12, 14, 16, 22, 30, 42, 54, 62, 48, 35, 22, 15]);
    }, 1000);

    // 2–3s: Thinking mode. Transitions to glowing brain symbol, rings accelerate.
    setTimeout(() => {
      setDemoState('thinking');
      setAmplitude(0.4);
    }, 2000);

    // 3–4s: Analyzing mode. Core becomes brighter, displays "Analyzing...".
    setTimeout(() => {
      setDemoState('analyzing');
      setAmplitude(0.85);
    }, 3000);

    // 4–5s: Response ready. Checkmark appears, energy settles, response card fades in.
    setTimeout(() => {
      setDemoState('ready');
      setAmplitude(0.1);
    }, 4000);

    // 5s+: Settles back smoothly to live application state.
    setTimeout(() => {
      setIsDemoRunning(false);
      setDemoState('idle');
      setAmplitude(0);
      setFreqData(new Array(28).fill(10));
      if (onDemoComplete) onDemoComplete();
    }, 5200);
  }, [isDemoRunning, onDemoComplete]);

  // Split frequency bars into left (14) and right (14) clusters
  const leftBars = freqData.slice(0, 14);
  const rightBars = freqData.slice(14, 28);

  return (
    <div
      ref={mountRef}
      style={{
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        position: 'relative',
        width: '100%',
        height: '100%',
        minHeight: '380px',
        userSelect: 'none'
      }}
    >
      {/* Voice Controls: Language Selector + 5-Second Demo Preview */}
      <div
        style={{
          position: 'relative',
          marginBottom: '4px',
          zIndex: 30,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          flexWrap: 'wrap',
          gap: '8px',
          width: '100%',
          padding: '0 8px'
        }}
      >
        {/* Real-time Voice Language Selector */}
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            background: 'rgba(20, 8, 38, 0.92)',
            border: '1px solid rgba(168, 85, 247, 0.55)',
            borderRadius: '9999px',
            padding: '3px 4px',
            gap: '3px',
            boxShadow: '0 0 15px rgba(147, 51, 234, 0.35)'
          }}
          title="Select your spoken microphone language"
        >
          {[
            { id: 'en-IN', label: 'Tanglish / Ind' },
            { id: 'ta-IN', label: 'தமிழ் (Tamil)' },
            { id: 'en-US', label: 'English' }
          ].map((lang) => {
            const isSel = voiceLang === lang.id;
            return (
              <button
                key={lang.id}
                onClick={(e) => {
                  e.stopPropagation();
                  if (onSelectVoiceLang) onSelectVoiceLang(lang.id);
                }}
                style={{
                  background: isSel ? 'linear-gradient(90deg, #7c3aed, #a855f7)' : 'transparent',
                  border: 'none',
                  borderRadius: '9999px',
                  padding: '4px 10px',
                  color: isSel ? '#ffffff' : '#c084fc',
                  fontSize: '11px',
                  fontWeight: isSel ? '700' : '500',
                  cursor: 'pointer',
                  transition: 'all 0.2s ease',
                  boxShadow: isSel ? '0 0 10px rgba(168, 85, 247, 0.7)' : 'none'
                }}
              >
                {lang.label}
              </button>
            );
          })}
        </div>

        {/* 5-Second Demo Button */}
        <button
          onClick={(e) => {
            e.stopPropagation();
            triggerFiveSecondDemo();
          }}
          disabled={isDemoRunning}
          style={{
            background: isDemoRunning
              ? 'linear-gradient(90deg, #ec4899, #8b5cf6)'
              : 'rgba(26, 11, 52, 0.85)',
            border: '1px solid rgba(168, 85, 247, 0.55)',
            borderRadius: '9999px',
            padding: '5px 14px',
            color: '#ffffff',
            fontSize: '11.5px',
            fontWeight: '600',
            cursor: isDemoRunning ? 'default' : 'pointer',
            display: 'flex',
            alignItems: 'center',
            gap: '6px',
            boxShadow: '0 0 15px rgba(168, 85, 247, 0.4)',
            transition: 'all 0.25s ease'
          }}
          title="Play 5-Second Reference Sequence: Idle -> Listening -> Thinking -> Analyzing -> Response Ready"
        >
          <Play size={11} fill={isDemoRunning ? '#ffffff' : '#c084fc'} color="#c084fc" />
          <span>{isDemoRunning ? `Sequence: ${demoState.toUpperCase()}` : '5s Voice Demo'}</span>
        </button>
      </div>

      {/* Center 3D Three.js WebGL Core */}
      <div
        style={{
          position: 'relative',
          width: 'min(340px, 76vw)',
          height: 'min(340px, 76vw)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          cursor: 'pointer'
        }}
        onClick={onToggleListening}
      >
        {/* Three.js Canvas */}
        <canvas
          ref={canvasRef}
          style={{
            position: 'absolute',
            width: '100%',
            height: '100%',
            pointerEvents: 'none',
            zIndex: 5,
            filter: `drop-shadow(0 0 ${20 + amplitude * 35}px rgba(168, 85, 247, ${0.6 + amplitude * 0.4}))`
          }}
        />

        {/* Dynamic Center Icon Overlay with Framer Motion */}
        <AnimatePresence mode="wait">
          {effectiveState === 'listening' && (
            <motion.div
              key="listening-icon"
              initial={{ scale: 0.5, opacity: 0, rotate: -20 }}
              animate={{ scale: 1.0 + amplitude * 0.25, opacity: 1, rotate: 0 }}
              exit={{ scale: 0.5, opacity: 0, rotate: 20 }}
              transition={{ duration: 0.3 }}
              style={{
                zIndex: 15,
                width: '64px',
                height: '64px',
                borderRadius: '50%',
                background: 'linear-gradient(135deg, rgba(56, 189, 248, 0.4), rgba(168, 85, 247, 0.6))',
                border: '1.5px solid rgba(255, 255, 255, 0.75)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                boxShadow: '0 0 25px rgba(56, 189, 248, 0.9), inset 0 0 15px rgba(255, 255, 255, 0.5)',
                backdropFilter: 'blur(8px)'
              }}
            >
              <Mic size={28} color="#ffffff" style={{ filter: 'drop-shadow(0 0 8px #ffffff)' }} />
            </motion.div>
          )}

          {effectiveState === 'thinking' && (
            <motion.div
              key="thinking-icon"
              initial={{ scale: 0.5, opacity: 0 }}
              animate={{ scale: [1, 1.15, 1], opacity: 1 }}
              exit={{ scale: 0.5, opacity: 0 }}
              transition={{ repeat: Infinity, duration: 1.2, ease: 'easeInOut' }}
              style={{
                zIndex: 15,
                width: '64px',
                height: '64px',
                borderRadius: '50%',
                background: 'linear-gradient(135deg, rgba(168, 85, 247, 0.45), rgba(147, 51, 234, 0.75))',
                border: '1.5px solid rgba(233, 213, 255, 0.8)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                boxShadow: '0 0 30px rgba(168, 85, 247, 0.9)',
                backdropFilter: 'blur(8px)'
              }}
            >
              <Brain size={28} color="#ffffff" style={{ filter: 'drop-shadow(0 0 8px #c084fc)' }} />
            </motion.div>
          )}

          {effectiveState === 'analyzing' && (
            <motion.div
              key="analyzing-icon"
              initial={{ scale: 0.6, rotate: 0 }}
              animate={{ scale: [1, 1.2, 1], rotate: 360 }}
              exit={{ scale: 0.5, opacity: 0 }}
              transition={{ scale: { repeat: Infinity, duration: 0.8 }, rotate: { repeat: Infinity, duration: 3, ease: 'linear' } }}
              style={{
                zIndex: 15,
                width: '64px',
                height: '64px',
                borderRadius: '50%',
                background: 'linear-gradient(135deg, rgba(244, 63, 94, 0.5), rgba(168, 85, 247, 0.7))',
                border: '1.5px solid rgba(255, 255, 255, 0.9)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                boxShadow: '0 0 35px rgba(244, 63, 94, 0.95)',
                backdropFilter: 'blur(8px)'
              }}
            >
              <Sparkles size={28} color="#ffffff" style={{ filter: 'drop-shadow(0 0 10px #ffffff)' }} />
            </motion.div>
          )}

          {effectiveState === 'ready' && (
            <motion.div
              key="ready-icon"
              initial={{ scale: 0.4, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.6, opacity: 0 }}
              transition={{ type: 'spring', stiffness: 300, damping: 20 }}
              style={{
                zIndex: 15,
                width: '64px',
                height: '64px',
                borderRadius: '50%',
                background: 'linear-gradient(135deg, rgba(34, 197, 94, 0.5), rgba(16, 185, 129, 0.8))',
                border: '1.5px solid rgba(255, 255, 255, 0.9)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                boxShadow: '0 0 35px rgba(34, 197, 94, 0.9)',
                backdropFilter: 'blur(8px)'
              }}
            >
              <Check size={32} color="#ffffff" strokeWidth={3} style={{ filter: 'drop-shadow(0 0 8px #ffffff)' }} />
            </motion.div>
          )}

          {effectiveState === 'speaking' && (
            <motion.div
              key="speaking-icon"
              initial={{ scale: 0.5, opacity: 0 }}
              animate={{ scale: [1, 1.12, 1], opacity: 1 }}
              exit={{ scale: 0.5, opacity: 0 }}
              transition={{ repeat: Infinity, duration: 1.0 }}
              style={{
                zIndex: 15,
                width: '64px',
                height: '64px',
                borderRadius: '50%',
                background: 'linear-gradient(135deg, rgba(147, 51, 234, 0.5), rgba(79, 70, 229, 0.8))',
                border: '1.5px solid rgba(255, 255, 255, 0.8)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                boxShadow: '0 0 30px rgba(147, 51, 234, 0.85)',
                backdropFilter: 'blur(8px)'
              }}
            >
              <Volume2 size={28} color="#ffffff" style={{ filter: 'drop-shadow(0 0 8px #ffffff)' }} />
            </motion.div>
          )}

          {effectiveState === 'idle' && (
            <motion.div
              key="idle-icon"
              initial={{ opacity: 0 }}
              animate={{ opacity: 0.9, scale: [0.95, 1.05, 0.95] }}
              exit={{ opacity: 0 }}
              transition={{ repeat: Infinity, duration: 3.5, ease: 'easeInOut' }}
              style={{
                zIndex: 15,
                width: '56px',
                height: '56px',
                borderRadius: '50%',
                background: 'radial-gradient(circle, rgba(192, 132, 252, 0.3) 0%, rgba(20, 8, 38, 0.8) 100%)',
                border: '1px solid rgba(168, 85, 247, 0.45)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                boxShadow: '0 0 20px rgba(168, 85, 247, 0.5)'
              }}
            >
              <Radio size={22} color="#e9d5ff" />
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {/* Symmetrical Dynamic Horizontal Audio Waveform (Left & Right) */}
      <div
        style={{
          position: 'absolute',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          width: '100%',
          maxWidth: 'min(580px, 94vw)',
          padding: '0 8px',
          zIndex: 8,
          pointerEvents: 'none'
        }}
      >
        {/* Left Cluster (14 Bars) */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
          {leftBars.map((h, i) => {
            const isReactive = effectiveState === 'listening' || isDemoRunning;
            const barH = isReactive ? h : 8 + Math.sin(Date.now() * 0.003 + i) * 12;
            return (
              <motion.div
                key={`left-bar-${i}`}
                style={{
                  width: '3.5px',
                  height: `${barH}px`,
                  borderRadius: '4px',
                  background:
                    effectiveState === 'listening'
                      ? 'linear-gradient(180deg, #ffffff 0%, #38bdf8 30%, #a855f7 100%)'
                      : 'linear-gradient(180deg, #ffffff 0%, #f5d0fe 20%, #c084fc 60%, #9333ea 100%)',
                  boxShadow:
                    effectiveState === 'listening'
                      ? '0 0 10px #38bdf8, 0 0 16px rgba(56, 189, 248, 0.7)'
                      : '0 0 8px #c084fc, 0 0 12px rgba(168, 85, 247, 0.5)'
                }}
                animate={{ height: `${barH}px` }}
                transition={{ type: 'spring', stiffness: 350, damping: 25 }}
              />
            );
          })}
        </div>

        {/* Center Gap for the 3D Orb */}
        <div style={{ width: 'min(110px, 22vw)' }} />

        {/* Right Cluster (14 Bars) */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
          {rightBars.map((h, i) => {
            const isReactive = effectiveState === 'listening' || isDemoRunning;
            const barH = isReactive ? h : 8 + Math.sin(Date.now() * 0.003 + (14 - i)) * 12;
            return (
              <motion.div
                key={`right-bar-${i}`}
                style={{
                  width: '3.5px',
                  height: `${barH}px`,
                  borderRadius: '4px',
                  background:
                    effectiveState === 'listening'
                      ? 'linear-gradient(180deg, #ffffff 0%, #38bdf8 30%, #a855f7 100%)'
                      : 'linear-gradient(180deg, #ffffff 0%, #f5d0fe 20%, #c084fc 60%, #9333ea 100%)',
                  boxShadow:
                    effectiveState === 'listening'
                      ? '0 0 10px #38bdf8, 0 0 16px rgba(56, 189, 248, 0.7)'
                      : '0 0 8px #c084fc, 0 0 12px rgba(168, 85, 247, 0.5)'
                }}
                animate={{ height: `${barH}px` }}
                transition={{ type: 'spring', stiffness: 350, damping: 25 }}
              />
            );
          })}
        </div>
      </div>

      {/* Subtitle & State Call-to-Action Area */}
      <div
        onClick={onToggleListening}
        style={{
          marginTop: '6px',
          textAlign: 'center',
          cursor: 'pointer',
          zIndex: 20
        }}
      >
        <AnimatePresence mode="wait">
          <motion.div
            key={effectiveState}
            initial={{ opacity: 0, y: 6 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -6 }}
            transition={{ duration: 0.25 }}
          >
            <h2
              className="glow-white"
              style={{
                fontSize: '26px',
                fontWeight: '800',
                color: '#ffffff',
                margin: '0 0 2px 0',
                letterSpacing: '-0.5px'
              }}
            >
              {effectiveState === 'thinking'
                ? 'Thinking...'
                : effectiveState === 'analyzing'
                ? 'Analyzing...'
                : effectiveState === 'speaking'
                ? 'Speaking...'
                : effectiveState === 'ready'
                ? 'Response Ready'
                : 'Listening...'}
            </h2>
            <p
              style={{
                fontSize: '12.5px',
                color: liveTranscript ? '#38bdf8' : '#e9d5ff',
                fontWeight: liveTranscript ? '600' : '500',
                margin: '0 0 8px 0',
                maxWidth: '480px',
                lineHeight: 1.4,
                textShadow: liveTranscript ? '0 0 12px rgba(56, 189, 248, 0.8)' : 'none'
              }}
            >
              {liveTranscript
                ? `Hearing: "${liveTranscript}"`
                : effectiveState === 'listening'
                ? `Speak now in ${voiceLang === 'ta-IN' ? 'Tamil (தமிழ்)' : voiceLang === 'en-US' ? 'English' : 'Tanglish / Indian English'}...`
                : effectiveState === 'thinking'
                ? 'Synthesizing thoughtful response...'
                : effectiveState === 'analyzing'
                ? 'Analyzing question & context...'
                : effectiveState === 'speaking'
                ? 'Terra is speaking aloud'
                : effectiveState === 'ready'
                ? 'Response ready'
                : 'Speak now or tap orb to start'}
            </p>
          </motion.div>
        </AnimatePresence>

        {/* Informative Mic Error Message if permission denied */}
        {micError && (
          <div
            style={{
              fontSize: '11px',
              color: '#f87171',
              backgroundColor: 'rgba(239, 68, 68, 0.15)',
              border: '1px solid rgba(239, 68, 68, 0.35)',
              borderRadius: '8px',
              padding: '4px 10px',
              marginBottom: '6px'
            }}
          >
            {micError}
          </div>
        )}

        {/* Glowing horizontal divider line with central flare */}
        <div
          style={{
            width: '210px',
            height: '2px',
            background: 'linear-gradient(90deg, transparent, #c084fc, transparent)',
            boxShadow: '0 0 10px #c084fc',
            margin: '0 auto',
            position: 'relative'
          }}
        >
          <div
            style={{
              position: 'absolute',
              top: '-2px',
              left: '50%',
              transform: 'translateX(-50%)',
              width: '6px',
              height: '6px',
              borderRadius: '50%',
              backgroundColor: '#ffffff',
              boxShadow: '0 0 8px #ffffff, 0 0 16px #38bdf8'
            }}
          />
        </div>
      </div>
    </div>
  );
}
