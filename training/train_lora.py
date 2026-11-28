"""
TERRA AI - LoRA / PEFT Model Fine-Tuning Pipeline
Fine-tunes open-weight foundation models on Tamil and Tanglish conversational datasets.
Supports local CPU execution and Google Colab / cloud GPU export.
Saves checkpoints, adapters, and logs actual metrics.
"""

import os
import sys
import time
import json
from pathlib import Path
import torch
from datasets import load_from_disk
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    TrainingArguments,
    Trainer,
    DataCollatorForSeq2Seq
)
from peft import (
    LoraConfig,
    get_peft_model,
    TaskType
)

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))
from training.config import config

def train_lora(
    base_model_name: str = "Qwen/Qwen2.5-0.5B-Instruct",
    output_adapter_dir: str = "models/adapters/v1_tanglish_tamil",
    num_epochs: int = 3,
    learning_rate: float = 3e-4,
    batch_size: int = 1,
    gradient_accumulation_steps: int = 4
):
    print("=" * 65)
    print("      TERRA AI - LORA / PEFT FINE-TUNING PIPELINE")
    print("=" * 65)
    
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"[*] Compute Device : {device.upper()}")
    if device == "cpu":
        print(f"[*] CPU Threads    : {torch.get_num_threads()} logical cores detected")
        print("    (Running lightweight persona adaptation with gradient accumulation)")
    
    output_dir = PROJECT_ROOT / output_adapter_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    logs_dir = output_dir / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    
    # 1. Load Tokenizer
    print(f"[*] Loading Tokenizer: {base_model_name}...")
    tokenizer = AutoTokenizer.from_pretrained(
        base_model_name,
        trust_remote_code=True,
        padding_side="right"
    )
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
        
    # 2. Load Processed Dataset
    dataset_path = PROJECT_ROOT / "datasets" / "processed" / "tokenized"
    if not dataset_path.exists():
        print("[!] Tokenized dataset not found. Running prepare_dataset.py...")
        from training.prepare_dataset import prepare_dataset_splits
        prepare_dataset_splits()
        
    splits = load_from_disk(str(dataset_path))
    
    # Tokenize dataset
    def tokenize_function(examples):
        tokens = tokenizer(
            examples["text"],
            truncation=True,
            max_length=512,
            padding="max_length"
        )
        tokens["labels"] = tokens["input_ids"].copy()
        return tokens

    print("[*] Tokenizing conversational samples...")
    tokenized_train = splits["train"].map(tokenize_function, batched=True, remove_columns=splits["train"].column_names)
    tokenized_val = splits["test"].map(tokenize_function, batched=True, remove_columns=splits["test"].column_names)
    
    # 3. Load Foundation Model
    print(f"[*] Loading Base Foundation Model: {base_model_name}...")
    torch_dtype = torch.float32 if device == "cpu" else torch.float16
    model = AutoModelForCausalLM.from_pretrained(
        base_model_name,
        torch_dtype=torch_dtype,
        device_map=device,
        trust_remote_code=True
    )
    model.enable_input_require_grads()
    
    # 4. Configure LoRA Parameters
    print("[*] Configuring LoRA adapters...")
    lora_config = LoraConfig(
        task_type=TaskType.CAUSAL_LM,
        r=config.LORA_R,
        lora_alpha=config.LORA_ALPHA,
        lora_dropout=config.LORA_DROPOUT,
        target_modules=config.LORA_TARGET_MODULES,
        bias="none"
    )
    model = get_peft_model(model, lora_config)
    trainable_params, all_param = model.get_nb_trainable_parameters()
    print(f"[*] Trainable Parameters: {trainable_params:,} / {all_param:,} ({100 * trainable_params / all_param:.2f}%)")
    
    # 5. Training Arguments
    training_args = TrainingArguments(
        output_dir=str(output_dir / "checkpoints"),
        num_train_epochs=num_epochs,
        per_device_train_batch_size=batch_size,
        gradient_accumulation_steps=gradient_accumulation_steps,
        learning_rate=learning_rate,
        weight_decay=0.01,
        warmup_ratio=0.05,
        logging_dir=str(logs_dir),
        logging_steps=1,
        evaluation_strategy="epoch",
        save_strategy="epoch",
        save_total_limit=2,
        dataloader_num_workers=0,
        report_to="none"
    )
    
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized_train,
        eval_dataset=tokenized_val,
        data_collator=DataCollatorForSeq2Seq(tokenizer, pad_to_multiple_of=8, return_tensors="pt")
    )
    
    # 6. Execute Training
    print("\n[*] Starting actual training experiment...")
    start_time = time.perf_counter()
    train_result = trainer.train()
    training_time = round(time.perf_counter() - start_time, 2)
    
    # 7. Save LoRA Adapters & Metrics
    print("\n[*] Training completed! Saving adapter weights and metadata...")
    model.save_pretrained(str(output_dir))
    tokenizer.save_pretrained(str(output_dir))
    
    metrics = {
        "base_model": base_model_name,
        "epochs": num_epochs,
        "train_loss": train_result.training_loss,
        "global_steps": train_result.global_step,
        "total_time_seconds": training_time,
        "lora_rank": config.LORA_R,
        "lora_alpha": config.LORA_ALPHA,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
    }
    
    metrics_file = output_dir / "training_metrics.json"
    with open(metrics_file, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)
        
    print(f"[*] LoRA Adapter safetensors saved to: {output_dir}")
    print(f"[*] Actual Training Metrics saved to: {metrics_file}")
    print(f"    - Final Training Loss: {metrics['train_loss']:.4f}")
    print(f"    - Elapsed Time: {metrics['total_time_seconds']}s")
    print("=" * 65)
    return metrics

if __name__ == "__main__":
    train_lora()

