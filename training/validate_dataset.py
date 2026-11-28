"""
TERRA AI - Dataset Validator and Cleaner
Validates JSONL conversational samples against schema, cleans whitespace,
and provides trilingual distribution statistics.
"""

import json
from pathlib import Path
from typing import Dict, List, Any

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
RAW_DATA_PATH = PROJECT_ROOT / "datasets" / "raw" / "terra_tanglish_tamil.jsonl"
SEED_DATA_PATH = PROJECT_ROOT / "datasets" / "raw" / "terra_conversations.jsonl"
OUTPUT_PROCESSED = PROJECT_ROOT / "datasets" / "processed" / "terra_conversations_clean.jsonl"

def validate_and_clean():
    print("=" * 60)
    print("      TERRA AI - DATASET VALIDATION & PREPROCESSING")
    print("=" * 60)
    
    files_to_process = [RAW_DATA_PATH, SEED_DATA_PATH]
    all_samples: List[Dict[str, Any]] = []
    stats = {"total": 0, "en": 0, "ta": 0, "tanglish": 0, "categories": {}}
    
    for fpath in files_to_process:
        if not fpath.exists():
            continue
        with open(fpath, "r", encoding="utf-8") as f:
            for line_no, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                    # Validate required fields
                    if "messages" not in obj or not isinstance(obj["messages"], list):
                        print(f"[!] Warning: missing messages in {fpath.name} line {line_no}")
                        continue
                    
                    # Validate roles and clean whitespace
                    cleaned_msgs = []
                    for m in obj["messages"]:
                        role = m.get("role", "").strip()
                        content = m.get("content", "").strip()
                        if role not in ["system", "user", "assistant"]:
                            raise ValueError(f"Invalid role: {role}")
                        if not content:
                            raise ValueError(f"Empty content for role: {role}")
                        cleaned_msgs.append({"role": role, "content": content})
                    
                    obj["messages"] = cleaned_msgs
                    all_samples.append(obj)
                    
                    # Track statistics
                    lang = obj.get("language", "en")
                    stats[lang] = stats.get(lang, 0) + 1
                    cat = obj.get("category", "general")
                    stats["categories"][cat] = stats["categories"].get(cat, 0) + 1
                    stats["total"] += 1
                except Exception as e:
                    print(f"[!] Error parsing {fpath.name}:{line_no} -> {e}")
                    
    # Write consolidated clean dataset
    OUTPUT_PROCESSED.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PROCESSED, "w", encoding="utf-8") as out:
        for s in all_samples:
            out.write(json.dumps(s, ensure_ascii=False) + "\n")
            
    print(f"[*] Successfully validated and processed {stats['total']} conversational samples.")
    print(f"    - English   : {stats.get('en', 0)} samples")
    print(f"    - Tamil     : {stats.get('ta', 0)} samples")
    print(f"    - Tanglish  : {stats.get('tanglish', 0)} samples")
    print(f"[*] Clean dataset written to: {OUTPUT_PROCESSED}")
    print("=" * 60)
    return stats

if __name__ == "__main__":
    validate_and_clean()

