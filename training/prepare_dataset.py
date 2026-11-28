"""
TERRA AI - Tokenizer & Dataset Preparation Pipeline
Formats conversation JSONL files into ChatML format for SFTTrainer
and prepares training/validation splits.
"""

import json
from pathlib import Path
from typing import Dict, List, Any
from datasets import Dataset

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
PROCESSED_DATA_PATH = PROJECT_ROOT / "datasets" / "processed" / "terra_conversations_clean.jsonl"
TOKENIZED_OUTPUT_DIR = PROJECT_ROOT / "datasets" / "processed" / "tokenized"

def format_chatml(messages: List[Dict[str, str]]) -> str:
    """
    Format standard message list into Qwen2.5 ChatML format:
    <|im_start|>system\n{content}<|im_end|>\n
    <|im_start|>user\n{content}<|im_end|>\n
    <|im_start|>assistant\n{content}<|im_end|>\n
    """
    formatted = []
    for msg in messages:
        role = msg["role"]
        content = msg["content"]
        formatted.append(f"<|im_start|>{role}\n{content}<|im_end|>")
    return "\n".join(formatted) + "\n"

def prepare_dataset_splits(val_ratio: float = 0.15) -> Dict[str, Dataset]:
    """
    Loads clean JSONL data, applies ChatML templating, and creates train/test splits.
    """
    print("[*] Loading cleaned conversational dataset...")
    if not PROCESSED_DATA_PATH.exists():
        raise FileNotFoundError(f"Missing processed dataset: {PROCESSED_DATA_PATH}. Run validate_dataset.py first.")
        
    records = []
    with open(PROCESSED_DATA_PATH, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                records.append(json.loads(line.strip()))
                
    texts = []
    for r in records:
        chatml_text = format_chatml(r["messages"])
        texts.append({
            "id": r.get("id", ""),
            "language": r.get("language", "en"),
            "category": r.get("category", "companion"),
            "text": chatml_text
        })
        
    raw_dataset = Dataset.from_list(texts)
    splits = raw_dataset.train_test_split(test_size=val_ratio, seed=42)
    
    print(f"[*] Prepared dataset splits:")
    print(f"    - Training samples   : {len(splits['train'])}")
    print(f"    - Validation samples : {len(splits['test'])}")
    
    TOKENIZED_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    splits.save_to_disk(str(TOKENIZED_OUTPUT_DIR))
    print(f"[*] Dataset saved to disk at: {TOKENIZED_OUTPUT_DIR}")
    return splits

if __name__ == "__main__":
    prepare_dataset_splits()

