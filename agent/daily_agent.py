import re
from pathlib import Path
from difflib import SequenceMatcher

BASE_DIR = Path(__file__).resolve().parent.parent
DAILY_FILE = BASE_DIR / "documents" / "officials" / "daily" / "daily.txt"

def normalize_text(text):
    text = (text or "").lower().strip()
    text = text.replace("&", " and ")
    replacements = {
        "i'm": "i am", "im ": "i am ", "what's": "what is",
        "let's": "let us", "how r u": "how are you",
        "how r you": "how are you", "how are u": "how are you",
        "how ru": "how are you", "how r ya": "how are you"
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    text = re.sub(r"[^\w\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()

def load_daily_responses():
    if not DAILY_FILE.exists():
        print("Daily file not found:", DAILY_FILE)
        return []
    content = DAILY_FILE.read_text(encoding="utf-8")
    pattern = (
        r"^\s*User:\s*(.*?)\s*\n"
        r"^\s*Response:\s*(.*?)"
        r"(?=^\s*User:|^\s*#{1,6}\s|\Z)"
    )
    matches = re.findall(pattern, content, flags=re.IGNORECASE | re.DOTALL | re.MULTILINE)
    responses = []
    for user_text, response_text in matches:
        user_text = user_text.strip()
        response_text = re.sub(r"(?m)^\s*#{1,6}\s.*$", "", response_text).strip()
        if not user_text or not response_text:
            continue
        responses.append({
            "user": user_text,
            "normalized_user": normalize_text(user_text),
            "response": response_text
        })
    return responses

def find_daily_response(question, responses):
    normalized_question = normalize_text(question)
    if not normalized_question:
        return None
    aliases = {
        "hi": "hii",
        "hello": "hellooo",
        "how are u": "how are you",
        "how r u": "how are you",
        "how r you": "how are you",
        "how ru": "how are you",
        "thx": "thank you",
        "thanks": "thank you",
        "good morning": "good morning"
    }
    normalized_question = aliases.get(normalized_question, normalized_question)
    for item in responses:
        if normalized_question == item["normalized_user"]:
            return item["response"]
    best_match = None
    best_score = 0
    for item in responses:
        score = SequenceMatcher(None, normalized_question, item["normalized_user"]).ratio()
        if score > best_score:
            best_score, best_match = score, item
    if best_match and best_score >= 0.88:
        return best_match["response"]
    return None

def daily_agent(question):
    responses = load_daily_responses()
    if not responses:
        return None
    response = find_daily_response(question, responses)
    if response:
        print("DAILY AGENT: MATCH FOUND")
    else:
        print("DAILY AGENT: NO MATCH FOUND")
    return response

if __name__ == "__main__":
    items = load_daily_responses()
    print("Total daily responses:", len(items))
    tests = ["Hii", "hello", "how are u?", "how r u?", "Motivate me", "Thank you", "Surprise me"]
    for test in tests:
        print(test, "->", find_daily_response(test, items))
