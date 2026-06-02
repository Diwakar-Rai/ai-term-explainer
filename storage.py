import json 
import os 
from datetime import datetime 
from pathlib import Path 

NOTES_FILE = Path("ai_notes_v2.json")
SESSION_DIR = Path("sessions")
SESSION_DIR.mkdir(exist_ok=True)


#! NOTES 

def load_notes():
    if NOTES_FILE.exists():
        return json.loads(NOTES_FILE.read_text())
    return {}

def save_note(term, data):
    notes = load_notes()
    notes[term.lower()] = {
        **data, "looked_up_at": datetime.now().isoformat(),
        "lookup_count": notes.get(term.lower(), {}).get("lookup_count", 0) + 1
    }
    NOTES_FILE.write_text(json.dumps(notes, indent=2))

def get_note(term):
    return load_notes().get(term.lower())

def list_nodes():
    notes = load_notes()
    if not notes: 
        return []
    return sorted([{"term": k, **v} for k, v in notes.items()], key = lambda x: x["looked_up_at"], reverse=True)

#! Sessions

def save_session(session_id, history):
    path = SESSION_DIR / f"{session_id}.json"
    path.write_text(json.dumps({
        "session_id": session_id,
        "saved_at": datetime.now().isoformat(),
        "message_count": len(history),
        "history": history
    }, indent=2)) 

def load_session(session_id):
    path = SESSION_DIR / f"{session_id}.json"
    if not path.exists():
        return []
    data = json.loads(path.read_text())
    print(f" Loaded {data['message_count']} messages from {data['saved_at'][:10]}")
    return data["history"]

def list_sessions():
    files = list(SESSION_DIR.glob("*.json"))
    return [f.stem for f in files]