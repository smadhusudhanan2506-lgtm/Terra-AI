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
BESTIE_1008_PATH = PROJECT_ROOT / "datasets" / "raw" / "terra_bestie_1008_multilingual.jsonl"
TRAIN_1008_PATH = PROJECT_ROOT / "datasets" / "processed" / "terra_bestie_train.jsonl"
EVAL_1008_PATH = PROJECT_ROOT / "datasets" / "processed" / "terra_bestie_eval.jsonl"
SHAREGPT_TRAIN_PATH = PROJECT_ROOT / "datasets" / "processed" / "terra_bestie_train_sharegpt.json"
SHAREGPT_EVAL_PATH = PROJECT_ROOT / "datasets" / "processed" / "terra_bestie_eval_sharegpt.json"
ALPACA_TRAIN_PATH = PROJECT_ROOT / "datasets" / "processed" / "terra_bestie_train_alpaca.json"
MULTILINGUAL_600_PATH = PROJECT_ROOT / "datasets" / "raw" / "terra_multilingual_conversation_600.jsonl"
TRAIN_600_PATH = PROJECT_ROOT / "datasets" / "processed" / "terra_600_train.jsonl"
EVAL_600_PATH = PROJECT_ROOT / "datasets" / "processed" / "terra_600_eval_unseen.jsonl"
PERSONA_GUIDE_PATH = PROJECT_ROOT / "personality" / "terra_persona_guide.json"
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

def _build_sft_system_prompt(language: str, category: str) -> str:
    """Builds a compact persona system prompt from terra_persona_guide.json for SFT formatting."""
    guide_name = "Terra"
    if PERSONA_GUIDE_PATH.exists():
        try:
            with open(PERSONA_GUIDE_PATH, "r", encoding="utf-8") as gf:
                guide_name = json.load(gf).get("name", "Terra")
        except Exception:
            pass
    return (
        f"You are {guide_name}, a warm, expressive, female-coded AI companion. "
        f"Respond naturally in {language} for a '{category}' conversation with empathy, "
        f"clarity, and appropriate safety boundaries."
    )


def _stratified_split(records: list, val_ratio: float = 0.15, seed: int = 42):
    """Stratifies records by (language, category) so every slice is represented in unseen eval."""
    import random
    from collections import defaultdict

    rng = random.Random(seed)
    buckets = defaultdict(list)
    for r in records:
        key = (r.get("language", "english"), r.get("category", "general"))
        buckets[key].append(r)

    train_records, eval_records = [], []
    for key in sorted(buckets.keys()):
        group = list(buckets[key])
        rng.shuffle(group)
        n_eval = max(1, int(round(len(group) * val_ratio))) if len(group) > 1 else 0
        eval_records.extend(group[:n_eval])
        train_records.extend(group[n_eval:])

    rng.shuffle(train_records)
    rng.shuffle(eval_records)
    return train_records, eval_records


def _to_chatml_row(record: dict) -> dict:
    messages = list(record["messages"])
    if not messages or messages[0].get("role") != "system":
        messages = [{
            "role": "system",
            "content": _build_sft_system_prompt(
                record.get("language", "english"),
                record.get("category", "companion"),
            ),
        }] + messages
    return {
        "id": record.get("id", ""),
        "language": record.get("language", "english"),
        "category": record.get("category", "companion"),
        "text": format_chatml(messages),
    }


def _export_sharegpt(records: list, out_path: Path):
    formatted = []
    for idx, r in enumerate(records):
        conversations = []
        for msg in r["messages"]:
            conversations.append({
                "from": "human" if msg["role"] == "user" else "gpt",
                "value": msg["content"]
            })
        formatted.append({
            "id": f"terra_bestie_{idx:05d}",
            "language": r.get("language", "en"),
            "category": r.get("category", "casual"),
            "conversations": conversations
        })
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(formatted, f, ensure_ascii=False, indent=2)


def _export_alpaca(records: list, out_path: Path):
    formatted = []
    for r in records:
        msgs = r.get("messages", [])
        if len(msgs) >= 2:
            formatted.append({
                "instruction": msgs[0]["content"],
                "input": "",
                "output": msgs[1]["content"],
                "language": r.get("language", "en"),
                "category": r.get("category", "casual")
            })
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(formatted, f, ensure_ascii=False, indent=2)


def prepare_dataset_splits(val_ratio: float = 0.25) -> Dict[str, Any]:
    """
    Loads the 1008-example multilingual dataset (and fallback datasets if present),
    creates stratified train/unseen-eval JSONL files, formats into ShareGPT & Alpaca,
    and returns split statistics.
    """
    train_records, eval_records = [], []

    if BESTIE_1008_PATH.exists():
        print(f"[*] Loading 1008-example multilingual bestie dataset: {BESTIE_1008_PATH}")
        b_records = []
        with open(BESTIE_1008_PATH, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    b_records.append(json.loads(line.strip()))

        b_train, b_eval = _stratified_split(b_records, val_ratio=val_ratio, seed=42)
        TRAIN_1008_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(TRAIN_1008_PATH, "w", encoding="utf-8") as tf:
            for r in b_train:
                tf.write(json.dumps(r, ensure_ascii=False) + "\n")
        with open(EVAL_1008_PATH, "w", encoding="utf-8") as ef:
            for r in b_eval:
                ef.write(json.dumps(r, ensure_ascii=False) + "\n")

        _export_sharegpt(b_train, SHAREGPT_TRAIN_PATH)
        _export_sharegpt(b_eval, SHAREGPT_EVAL_PATH)
        _export_alpaca(b_train, ALPACA_TRAIN_PATH)

        print(f"[+] Saved stratified 1008-dataset splits: train={len(b_train)}, unseen_eval={len(b_eval)}")
        train_records.extend(b_train)
        eval_records.extend(b_eval)
    elif MULTILINGUAL_600_PATH.exists():
        print(f"[*] Loading 600-example multilingual dataset: {MULTILINGUAL_600_PATH}")
        m_records = []
        with open(MULTILINGUAL_600_PATH, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    m_records.append(json.loads(line.strip()))

        m_train, m_eval = _stratified_split(m_records, val_ratio=val_ratio, seed=42)
        TRAIN_600_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(TRAIN_600_PATH, "w", encoding="utf-8") as tf:
            for r in m_train:
                tf.write(json.dumps(r, ensure_ascii=False) + "\n")
        with open(EVAL_600_PATH, "w", encoding="utf-8") as ef:
            for r in m_eval:
                ef.write(json.dumps(r, ensure_ascii=False) + "\n")

        print(f"[+] Saved stratified 600-dataset splits: train={len(m_train)}, unseen_eval={len(m_eval)}")
        train_records.extend(m_train)
        eval_records.extend(m_eval)

    if PROCESSED_DATA_PATH.exists():
        print(f"[*] Merging existing cleaned dataset: {PROCESSED_DATA_PATH}")
        legacy_records = []
        with open(PROCESSED_DATA_PATH, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    legacy_records.append(json.loads(line.strip()))
        l_train, l_eval = _stratified_split(legacy_records, val_ratio=val_ratio, seed=42)
        train_records.extend(l_train)
        eval_records.extend(l_eval)

    if not train_records:
        raise FileNotFoundError(
            f"No dataset found at {MULTILINGUAL_600_PATH} or {PROCESSED_DATA_PATH}."
        )

    from datasets import DatasetDict
    splits = DatasetDict({
        "train": Dataset.from_list([_to_chatml_row(r) for r in train_records]),
        "test": Dataset.from_list([_to_chatml_row(r) for r in eval_records]),
    })
    
    print(f"[*] Prepared dataset splits:")
    print(f"    - Training samples   : {len(splits['train'])}")
    print(f"    - Validation samples : {len(splits['test'])}")
    
    TOKENIZED_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    splits.save_to_disk(str(TOKENIZED_OUTPUT_DIR))
    print(f"[*] Dataset saved to disk at: {TOKENIZED_OUTPUT_DIR}")
    return splits

if __name__ == "__main__":
    prepare_dataset_splits()

