import os 
from dotenv import load_dotenv
from prompt import EXPLAINER_SYSTEM, FOLLOWUP_SYSTEM, QUIZ_SYSTEM
from storage import save_note, get_note, list_nodes, save_session, load_session
from utils import call_llm, parse_json_response, display_explanation, display_history_table

load_dotenv()

session_id = 'default'
chat_history = []
total_tokens = 0

def explain(term): 
    """Look up a term - cache hit or LLM call."""
    global total_tokens

    cached = get_note(term)
    if cached: 
        print("\n (from notes - no API call)")
        display_explanation(cached)
        return cached
    
    print(f"\n Looking up '{term}'...")
    raw, tokens = call_llm(messages=[{"role": "system", "content": EXPLAINER_SYSTEM}, {"role": "user", "content": f"Explain: {term}"}], json_mode=True)
    total_tokens += tokens

    if not raw:
        print(" Could not get explanation. Try again.")
        return None

    data = parse_json_response(raw)
    if not data:
        return None 
    
    display_explanation(data)
    save_note(term, data)
    print(f" Saved. (tokens used this session: {total_tokens})")
    return data 

def follow_up(question):
    """Ask a follow_up question in context of current conversation."""
    global total_tokens
    chat_history.append({"role": "user", "content": question})
    messages = [{"role": "system", "content": FOLLOWUP_SYSTEM}] + chat_history
    raw, tokens = call_llm(messages=messages, max_tokens=256)
    total_tokens +=tokens

    if not raw: 
        chat_history.pop()
        print(" Could not get response.")
        return 
    
    chat_history.append({"role": "assistant", "content": raw})
    save_session(session_id, chat_history)
    print(f"\n AI: {raw}\n")

def quiz(term): 
    """Generate a quiz question for a term."""
    global total_tokens
    note = get_note(term)
    if not note: 
        print(f" Look up '{term}' first before quzzing on it.")
        return 
    
    context = f"Term: {note['term']}\nExplanation: {note['simple']}{note['detail']}"
    raw, tokens = call_llm(messages=[{"role": "system", "content": QUIZ_SYSTEM}, {"role": "user", "content": context}], json_mode=True)
    total_tokens +=tokens 

    if not raw: 
        return 
    
    data = parse_json_response(raw) 
    if not data: 
        return 
    
    print(f"\n QUIZ: {data['question']}")
    for opt in data["options"]:
        print(f"  {opt}")

    answer = input("\n Your answer (A/B/C/D): ").strip().upper()
    if answer == data["correct"]:
        print(f" Correct! {data['explanation']}\n")
    else: 
        print(f" Wrong. Answer was {data['correct']}. {data['explanation']}\n")

def print_help():
    print("""
     COMMANDS:
     <term>         → explain an AI term
     /<question>    → ask a follow-up question (e.g. /give me a code example)
     quiz <term>    → quiz yourself on a saved term
     history        → show all saved terms
     tokens         → show tokens used this session
     clear          → clear screen
     quit           → exit
    """)


def main(): 
    global chat_history
    chat_history = load_session(session_id)

    print("=" * 48)
    print(" AI EXPLAINER v2 - Your AI Learning Tool")
    print("=" * 48)
    print_help()

    while True: 
        user_input = input("  > ").strip()
        if not user_input: 
            continue

        # Commands
        if not user_input:
            continue 

        if user_input.lower() == "quit":
            print(f"\n Session saved. Total tokens used: {total_tokens}. Bye! \n")
            break 
        
        if user_input.lower() == "history": 
            display_history_table(list_nodes())
            continue

        if user_input.lower() == "clear": 
            os.system("cls" if os.name == "nt" else "clear")
            continue 

        if user_input.lower() == "help":
            print_help()
            continue

        if user_input.lower().startswith("quiz "):
            term = user_input[5:].strip()
            quiz(term)
            continue 

        if user_input.startswith("/"):
            question = user_input[1:].strip()
            if question: 
                follow_up(question)
            continue

        data = explain(user_input)
        if data: 
            chat_history.append({
                "role": "assistant",
                "content": f"Explained {data['term']}:{data['simple']}"
            })
            save_session(session_id, chat_history)

if __name__ == "__main__":
    main()