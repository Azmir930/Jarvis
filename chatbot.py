from typing import List, Tuple, Optional


def _last_user_message(history: Optional[List[Tuple[str, str]]]) -> Optional[str]:
    if not history:
        return None
    for role, text in reversed(history):
        if role == 'user' and text:
            return text
    return None


def _last_assistant_message(history: Optional[List[Tuple[str, str]]]) -> Optional[str]:
    if not history:
        return None
    for role, text in reversed(history):
        if role == 'assistant' and text:
            return text
    return None


def chat_response(text: str, history: Optional[List[Tuple[str, str]]] = None) -> str:
    """Context-aware chatbot fallback that uses recent conversation history.

    - `history` is a list of (role, text) tuples, where role is 'user' or 'assistant'.
    - The function intentionally avoids importing or calling back into `jarvis` to prevent circular imports.
    """
    if not text or not text.strip():
        return "I'm here. What would you like to talk about?"

    t = text.strip()
    lower = t.lower()

    # Very direct greetings and presence checks
    if any(greet in lower for greet in ['hi', 'hello', 'hey', 'good morning', 'good afternoon', 'good evening']):
        return 'Hello there! I am Jarvis. What would you like to chat about today?'
    if 'are you there' in lower or 'you there' in lower:
        return 'Yes — I am here. I am listening whenever you want to talk.'

    # If user asks about capabilities or identity
    if 'who are you' in lower or 'what are you' in lower or "your name" in lower:
        return 'I am Jarvis, your local assistant. I can chat with you, open websites, play music, fetch news and weather, send email, and help with small tasks.'
    if 'what can you' in lower or 'what do you do' in lower or 'your skills' in lower or 'your abilities' in lower:
        return 'I can chat naturally, answer questions, open sites, play music, get weather and news, and help with everyday tasks. Tell me what you would like to do.'
    if 'how are you' in lower or 'how is it going' in lower or 'how have you been' in lower:
        return 'I am doing well, thanks for asking. I am here to chat or help with what you need.'
    if any(keyword in lower for keyword in ['tell me something', 'say something', 'give me an idea', 'give me an opinion', 'share something interesting']):
        return 'Sure — what would you like? A fun fact, a thoughtful idea, or a quick suggestion?'
    if any(keyword in lower for keyword in ['what do you think', 'what is your opinion', 'how do you feel']):
        return 'That is a thoughtful question. I can share a perspective or help explore the idea with you.'
    if any(keyword in lower for keyword in ['i feel', "i'm feeling", 'i am feeling', 'today was', 'my day', 'i had a']):
        return 'I am here to listen. Would you like to tell me more about that?'
    if 'can you' in lower and 'math' in lower:
        return 'Yes — I can help with calculations. Say "calculate 2+2" or ask me to compute an expression.'
    if 'thank' in lower or 'thanks' in lower:
        return 'You are welcome. I am happy to keep chatting if you want.'
    if any(keyword in lower for keyword in ['bye', 'goodbye', 'see you', 'talk later', 'see ya']):
        return 'Goodbye! It was nice talking with you.'

    # Use history to provide continuity
    last_user = _last_user_message(history)
    last_assistant = _last_assistant_message(history)

    # If the message is a short follow-up, try to continue the previous topic
    if len(t.split()) <= 4 and last_user:
        snippet = last_user.strip()
        if len(snippet) > 60:
            snippet = snippet[:57] + '...'
        return f'Continuing about "{snippet}" — tell me more or ask a specific question.'

    # If the assistant recently asked for clarification, treat this as an answer
    if last_assistant and last_assistant.strip().endswith('?'):
        return f'Thanks for the details. I will try to help with: "{t}".'

    # Handle explicit question marks with a helpful prompt
    if t.endswith('?'):
        return 'That sounds like a thoughtful question. Can you give me a bit more detail so I can answer better?'

    # Default behavior: echo with an invitation to continue, using history to feel connected
    if last_user:
        if last_user.lower() != lower:
            return f'I heard: "{t}". Earlier you mentioned "{last_user}" — would you like to continue that topic or talk about something new?'
        return f'I heard: "{t}". I am here to keep the conversation going if you want.'

    return f'I heard: "{t}". Tell me more or ask me to do something specific.'
