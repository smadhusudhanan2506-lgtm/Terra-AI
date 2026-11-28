# FOUNDATION MODEL SELECTION & BENCHMARK ANALYSIS
**Project**: TERRA AI  
**Component**: Foundation Open-Weight Model Architecture  

---

## 1. Selection Criteria

To fulfill the vision for **TERRA AI**, the foundation model must satisfy four strict engineering criteria:

1. **Permissive Commercial License**: The user must own their fine-tuned model weights and have unrestricted rights to reuse, deploy, and commercialize them in future projects without proprietary lock-ins or restrictive user thresholds.
2. **Multilingual Proficiency (English, Tamil, and Tanglish)**: Native tokenization efficiency for Tamil script and transliterated Tamil (Tanglish), without exorbitant token inflation or character mutilation.
3. **Hardware Compatibility (AMD Ryzen 5 7530U + 16GB RAM)**: Fast token generation speed (>30 tok/sec on CPU) and compact memory footprint (<2.5 GB RAM in Q4_K_M).
4. **Conversational Quality & Emotional Intelligence**: Adaptable persona support capable of expressing warmth, empathy, humor, and supportive human-like dialogue without robotic boilerplate.

---

## 2. Comparative Matrix

| Model Candidate | Parameter Count | License | Tamil & Tanglish Tokenizer Fertility | Local RAM Footprint (Q4) | Ryzen 5 7530U Est. Speed | Commercial Suitability |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Qwen2.5-1.5B-Instruct** ⭐ | **1.54B** | **Apache 2.0** | **Excellent (Vocab: 151,643)** | **~1.1 GB** | **35-50 tok/s** | **100% Permissive** |
| **Qwen2.5-3B-Instruct** | 3.09B | Apache 2.0 | Excellent (Vocab: 151,643) | ~2.0 GB | 20-30 tok/s | 100% Permissive |
| **Llama-3.2-1B-Instruct** | 1.23B | Llama 3.2 Community | Poor (Indic split into byte-level pieces) | ~0.9 GB | 40-55 tok/s | Subject to Meta MAU & usage policy |
| **Llama-3.2-3B-Instruct** | 3.21B | Llama 3.2 Community | Average (Higher fertility than Qwen) | ~2.1 GB | 18-28 tok/s | Subject to Meta MAU & usage policy |
| **Gemma-2-2B-IT** | 2.61B | Gemma Terms of Use | Moderate (Vocab: 256k, English-skewed) | ~1.8 GB | 22-32 tok/s | Commercial use governed by Google Gemma terms |
| **SmolLM2-1.7B-Instruct** | 1.71B | Apache 2.0 | English focused (Weak Tamil comprehension) | ~1.2 GB | 30-45 tok/s | Permissive, but poor Indic performance |

---

## 3. Why Qwen2.5-1.5B-Instruct is the Superior Foundation for TERRA AI

### A. The Tamil & Tanglish Advantage
Traditional LLMs like Llama 3 tokenize Tamil text into 3 to 5 tokens per single word because of limited non-Latin vocabulary. In contrast:
- Qwen2.5 incorporates a **151,643 token cl100k-based vocabulary** with extensive native Indic script coverage.
- Single Tamil words are encoded in 1-2 tokens, resulting in **2.5x faster generation speeds** and drastically better semantic coherence for Tamil and Tanglish text.

### B. Apache 2.0 Licensing
- Qwen 2.5 (0.5B, 1.5B, 3B, 7B) models are released under the **Apache 2.0 License**.
- Unlike Meta's Llama Community License or Google's Gemma terms, Apache 2.0 gives you **unconditional, irrevocable rights** to train, modify, merge, redistribute, and commercially monetize your derivative weights in any proprietary product, robotics system (AIRO), or IoT hardware.

### C. Persona Adaptability
Qwen2.5 has demonstrated remarkable instruction-following and roleplay adherence. Fine-tuning its self-attention and MLP projection layers (`q_proj`, `k_proj`, `v_proj`, `o_proj`, `gate_proj`, `up_proj`, `down_proj`) via LoRA enables precise personality conditioning without catastrophic forgetting.

---

## 4. Final Recommendation & Multi-Tier Deployment

1. **Primary Model**: `Qwen2.5-1.5B-Instruct`
   - Default for local development, fast dataset iteration, unit testing, and lightweight edge/robotics deployment.
2. **High-Capacity Model**: `Qwen2.5-3B-Instruct`
   - Switchable in TERRA AI runtime for more complex reasoning and deeper creative storytelling.
3. **Deployment Format**:
   - GGUF Q4_K_M running inside Ollama (`terra-ai:1.5b`) for low-latency streaming inference.
   - LoRA adapter checkpoints (`safetensors`) managed in `models/adapters/` for continuous fine-tuning and versioning.

