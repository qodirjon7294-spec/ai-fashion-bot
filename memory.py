import json
from pathlib import Path
from typing import List, Dict, Any

MEMORY_FILE = Path(__file__).resolve().parent / "data" / "chat_history.json"
MAX_HISTORY_PER_USER = 12

def _load_all_histories() -> Dict[str, List[Dict[str, str]]]:
    if not MEMORY_FILE.exists():
        return {}
    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def _save_all_histories(data: Dict[str, List[Dict[str, str]]]):
    MEMORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_user_history(user_id: int) -> List[Dict[str, str]]:
    histories = _load_all_histories()
    return histories.get(str(user_id), [])

def add_message_to_history(user_id: int, role: str, content: str):
    """
    role: 'user' or 'model'
    """
    histories = _load_all_histories()
    uid = str(user_id)
    if uid not in histories:
        histories[uid] = []
    
    histories[uid].append({
        "role": role,
        "content": content
    })
    
    # Keep last N turns
    if len(histories[uid]) > MAX_HISTORY_PER_USER:
        histories[uid] = histories[uid][-MAX_HISTORY_PER_USER:]
        
    _save_all_histories(histories)

def clear_user_history(user_id: int):
    histories = _load_all_histories()
    uid = str(user_id)
    if uid in histories:
        histories[uid] = []
        _save_all_histories(histories)