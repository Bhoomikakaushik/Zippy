"""Tools the local LLM may call (Ollama tool calling). Whitelist: only these three can ever run."""

import re
from jarvis.brain import tools

SPECS = [
    {"type": "function", "function": {
        "name": "weather",
        "description": "Current weather of a city. Use only when the user asks about weather or temperature.",
        "parameters": {"type": "object", "properties": {
            "city": {"type": "string", "description": "City name, for example Mumbai. Leave out for the default city."}}}}},
    {"type": "function", "function": {
        "name": "news",
        "description": "Top news headlines. Use only when the user asks for the news.",
        "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {
        "name": "wiki",
        "description": "Short Wikipedia summary. Use only when the user asks who or what a person, place or thing is.",
        "parameters": {"type": "object", "properties": {
            "topic": {"type": "string", "description": "The person, place or thing to look up."}},
            "required": ["topic"]}}},
]

ABOUT_USER = re.compile(r"\b(my|me|mine|myself|our)\b", re.IGNORECASE)   # questions about the user are never looked up


def run(name, args, question=""):
    """Run one tool call chosen by the LLM. Returns the sentence to say, or None if the call is invalid."""
    try:
        if name == "weather":
            city = args.get("city")
            return tools.weather(city.strip() if isinstance(city, str) and city.strip() else None)
        if name == "news":
            return tools.news()
        if name == "wiki":
            topic = args.get("topic")
            if isinstance(topic, str) and topic.strip() and not ABOUT_USER.search(question):
                return tools.wiki(topic.strip()) or "I couldn't find anything about that."
    except Exception as e:
        print("[tool error]", e)
        return "I couldn't reach the internet for that."
    return None