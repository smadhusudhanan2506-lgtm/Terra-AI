# Terra AI — Multilingual LoRA Fine-Tuning & Architecture Guide

This guide details how to prepare, train, evaluate, and deploy fine-tuned LoRA adapters for Terra AI, while clarifying the relationship between local/cloud LoRA training and the server-side Groq API deployment.

---

## 1. Dataset Architecture & Separation

Terra AI uses a structured dataset pipeline located in `datasets/`:

```
datasets/
├── raw/
│   └── terra_bestie_1008_multilingual.jsonl    # 1008 validated rows (English, Tamil, Tanglish)
└── processed/
    ├── terra_bestie_train.jsonl                # 759 stratified training samples
    ├── terra_bestie_eval.jsonl                 # 249 unseen evaluation samples
    ├── terra_bestie_train_sharegpt.json        # Standard ShareGPT format for Unsloth / LLaMA-Factory
    ├── terra_bestie_eval_sharegpt.json         # Unseen evaluation in ShareGPT format
    └── terra_bestie_train_alpaca.json          # Alpaca instruction format
```

### Stratified Train/Eval Separation
- **Training Set (75%)**: Used solely for parameter updates during LoRA fine-tuning or for few-shot exemplars.
- **Evaluation Set (25%)**: Strictly held out for blind benchmarking (perplexity, language matching, safety compliance, and friendly companion scoring).
- **Execution Script**:
  ```powershell
  python training/prepare_dataset.py
  ```

---

## 2. Privacy Policy & Training Safety

> [!IMPORTANT]
> **Strict Privacy Safeguard: Never Auto-Upload User Conversations**
> - User chat histories and SQLite persistent memories (`user_memories` table) are **never automatically uploaded** to external fine-tuning services (e.g., OpenAI, Hugging Face, or third-party training APIs).
> - The training datasets (`terra_bestie_train.jsonl`) consist entirely of curated persona and educational pairs.
> - `MemoryStore.is_sensitive_data()` automatically blocks API keys, passwords, OTPs, and credit card numbers from ever entering the memory database.

---

## 3. How to Fine-Tune an Open-Weight Model with LoRA

You can fine-tune open-weight models such as **Llama-3-8B-Instruct** or **Qwen-2.5-7B-Instruct** using Unsloth on Google Colab or an NVIDIA GPU.

### Unsloth PyTorch Fine-Tuning Script Example:

```python
from unsloth import FastLanguageModel
import torch
from datasets import load_dataset
from trl import SFTTrainer
from transformers import TrainingArguments

# 1. Load Model & Tokenizer (4-bit quantized for fast training)
max_seq_length = 2048
model, tokenizer = FastLanguageModel.from_pretrained(
    model_name="unsloth/Meta-Llama-3.1-8B-Instruct",
    max_seq_length=max_seq_length,
    load_in_4bit=True,
)

# 2. Add LoRA Adapters
model = FastLanguageModel.get_peft_model(
    model,
    r=16,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    lora_alpha=16,
    lora_dropout=0,
    bias="none",
    use_gradient_checkpointing="unsloth",
    random_state=42,
)

# 3. Load Versioned Training Dataset
dataset = load_dataset("json", data_files="datasets/processed/terra_bestie_train_sharegpt.json")

# 4. Train with SFTTrainer
trainer = SFTTrainer(
    model=model,
    tokenizer=tokenizer,
    train_dataset=dataset["train"],
    dataset_text_field="conversations",
    max_seq_length=max_seq_length,
    dataset_num_proc=2,
    packing=False,
    args=TrainingArguments(
        per_device_train_batch_size=2,
        gradient_accumulation_steps=4,
        warmup_steps=10,
        max_steps=100,
        learning_rate=2e-4,
        fp16=not torch.cuda.is_bf16_supported(),
        bf16=torch.cuda.is_bf16_supported(),
        logging_steps=10,
        output_dir="models/adapters/terra_bestie_lora",
        seed=42,
    ),
)
trainer.train()

# 5. Save LoRA Adapters
model.save_pretrained("models/adapters/terra_bestie_lora")
tokenizer.save_pretrained("models/adapters/terra_bestie_lora")
```

---

## 4. Deployment Reality: Groq API vs Self-Hosted Private Models

### What Groq API Provides:
- **Ultra-low latency hardware inference** (via Groq LPUs) for official open-weight base and instruct models (e.g. `openai/gpt-oss-120b`, `llama-3.3-70b-versatile`, `mixtral-8x7b-32768`).
- **Limitation**: Groq's standard public developer API does **not** allow arbitrary user-uploaded LoRA weights to be deployed or dynamically merged on their LPUs.

### How Terra AI Bridges This:
1. **Production on Groq / Vercel (Current Implementation)**:
   - Uses Groq's high-speed inference on `openai/gpt-oss-120b` or `llama-3.3-70b-versatile`.
   - Adapts Terra's persona dynamically using **Server-Side Persona Steering** and **Dynamic Few-Shot Exemplar Selection** from `datasets/processed/terra_bestie_train.jsonl`.
   - Yields natural Tanglish/Tamil conversational responses with near-zero latency, without needing dedicated GPU hosting costs.

2. **Self-Hosted Dedicated GPU Deployment (Optional Future Phase)**:
   - Merge the fine-tuned LoRA weights into the base model (`model.save_pretrained_merged("terra_merged", tokenizer, save_method="merged_16bit")`).
   - Export to GGUF format and run via local Ollama (`ollama create terra-ai:latest -f Modelfile`) or serve via vLLM on a dedicated GPU cluster (e.g. RunPod / AWS EC2).
