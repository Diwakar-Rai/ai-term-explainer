from openai import OpenAI
import openai 
import json 

client = OpenAI()

def call_llm(messages, model="gpt-4o", max_tokens=512, json_mode=False): 
    """Central LLM call with error handling"""

    kwargs = {
        "model": model,
        "max_tokens": max_tokens,
        "messages": messages
    }

    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}

    try:
        response = client.chat.completions.create(**kwargs)
        content = response.choices[0].message.content
        tokens = response.usage.total_tokens
        return content, tokens
    except openai.RateLimitError: 
        return None, 0
    except openai.AuthenticationError:
        print("Invalid API key.")
        return None, 0
    except Exception as e:
        print(f"LLM error: {e}")
        return None, 0
    
def parse_json_response(raw):
    """Safely parse JSON from LLM response."""
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        print("Failed to parse JSON response")
        return None 

def display_explanation(data):
    """Pretty print an explanation dict."""
    diff_colors = {"beginner": "🟢", "intermediate": "🟡", "advanced": "🔴"}
    diff_icon = diff_colors.get(data.get("difficulty", ""), "⚪")
    print(f"\n {'-'*44}")
    print(f" {diff_icon} {data['term'].upper()} [{data.get('difficulty', '').upper()}]")
    print(f" SIMPLE: {data['simple']}")
    print(f" DETAIL: {data['detail']}")
    print(f" EXAMPLE: {data['example']}")
    print(f" ANALOGY: {data['analogy']}")
    print(f" RELATED: {', '.join(data.get('related', []))}")
    print(f" {'-'*44}\n")

def display_history_table(notes):
    """Print all saved terms in table."""
    if not notes: 
        print("\n No terms yet. Start looking things up! \n")
        return 
    print(f"\n {'#': <4} {'TERM': <20} {'DIFFICULTY': <15}{'LOOKUPS':<8}")
    print(f" {'-'*50}")
    for i, note in enumerate(notes, 1):
        term = note["term"][:18]
        difficulty = note.get("difficulty", "?")[:13]
        count = note.get("lookup_count", 1)
        print(f" {i: <4}{term: <20}{difficulty: <15}{count: <8}")
    print()