"""Jarvis assistant entrypoint.

Folder structure:
- jarvis.py
- train.py
- train_intent_model.py
- model.pkl
- vectorizer.pkl
- text_to_speech.py
- play_music.py
- playmusic_yt.py
- get_jokes.py
- get_advice.py
- set_volume.py
- set_brightness.py
- set_Brightness .py
- additional helper modules as needed

Required pip packages:
- requests
- playsound==1.2.2
- pyautogui
- pywhatkit
- pandas
- scikit-learn
- joblib
- pycaw
- comtypes
- wmi
- wikipedia

Example usage:
    python jarvis.py

How to run:
    pip install -r requirements.txt
    python jarvis.py
"""

import datetime
import os
import re
import subprocess
import sys
import pickle
import urllib.parse
import webbrowser
from typing import Optional, Tuple, Any

# Optional imports for model and helpers.
try:
    import joblib
except Exception:
    joblib = None

try:
    import wikipedia
    wikipedia.set_lang('en')
    WIKIPEDIA_AVAILABLE = True
except Exception:
    wikipedia = None
    WIKIPEDIA_AVAILABLE = False

try:
    import requests
except Exception:
    requests = None

try:
    import speech_recognition as sr
except Exception:
    sr = None

try:
    from play_music import play_music_on_spotify, play_local_music
except Exception:
    play_music_on_spotify = None
    play_local_music = None

try:
    from playmusic_yt import play_music_on_youtube
except Exception:
    play_music_on_youtube = None

try:
    from open_youtube import open_youtube
except Exception:
    open_youtube = None

try:
    from open_google import open_google
except Exception:
    open_google = None

try:
    from weather import get_weather
except Exception:
    get_weather = None

try:
    from news import get_news
except Exception:
    get_news = None

try:
    from calculator import calculate
except Exception:
    calculate = None

try:
    from email_sender import send_email
except Exception:
    send_email = None

try:
    from chatbot import chat_response
except Exception:
    chat_response = None

try:
    from get_jokes import get_random_joke
except Exception:
    get_random_joke = None

try:
    from get_advice import get_random_advice
except Exception:
    get_random_advice = None

try:
    from set_volume import set_volume_windows
except Exception:
    set_volume_windows = None

try:
    from set_brightness import set_brightness_windows
except Exception:
    set_brightness_windows = None

try:
    from text_to_speech import speak
except Exception:
    def speak(message: str):
        print(message)

# Constants for file lookup and NLP behavior.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATHS = [
    os.path.join(BASE_DIR, 'model.pkl'),
    os.path.join(BASE_DIR, 'intent_model.joblib'),
]
VECTORIZER_PATH = os.path.join(BASE_DIR, 'vectorizer.pkl')
CONFIDENCE_THRESHOLD = 0.25


def load_pickle(path: str) -> Optional[Any]:
    """Load a pickle file from disk and return its contents."""
    if not os.path.exists(path):
        return None
    try:
        with open(path, 'rb') as handle:
            return pickle.load(handle)
    except Exception:
        if joblib is not None:
            try:
                return joblib.load(path)
            except Exception:
                return None
        return None


def load_model(path: str) -> Optional[Any]:
    """Load the serialized intent classification model."""
    return load_pickle(path)


def find_and_load_model() -> Optional[Any]:
    """Load the first available model file from the workspace."""
    for model_path in MODEL_PATHS:
        model = load_model(model_path)
        if model is not None:
            return model
    return None


def load_vectorizer(path: str) -> Optional[Any]:
    """Load the serialized text vectorizer."""
    return load_pickle(path)


def find_and_load_vectorizer() -> Optional[Any]:
    """Load the vectorizer if it exists."""
    if os.path.exists(VECTORIZER_PATH):
        return load_vectorizer(VECTORIZER_PATH)
    return None


conversation_history = []


def _last_user_message(history: list) -> Optional[str]:
    if not history:
        return None
    for role, text in reversed(history):
        if role == 'user' and text:
            return text
    return None


def normalize_text(text: str) -> str:
    """Normalize text for conversational matching."""
    if not text:
        return ''
    normalized = text.lower().strip()
    normalized = re.sub(r"[^a-z0-9\s']", ' ', normalized)
    normalized = re.sub(r'\s+', ' ', normalized)
    return normalized


def generate_chat_response(text: str, history: list) -> Optional[str]:
    """Generate a fallback conversational response using simple chat patterns."""
    normalized = normalize_text(text)
    if not normalized:
        return None

    if any(greet in normalized for greet in ['hello', 'hi', 'hey', 'good morning', 'good afternoon', 'good evening']):
        return 'Hello! I am Jarvis. What would you like to talk about today?'

    if 'how are you' in normalized or 'how is it going' in normalized or 'how have you been' in normalized:
        return 'I am doing well, thanks for asking. I am here to chat or help with whatever you need.'

    if 'your name' in normalized or 'who are you' in normalized or 'what is your name' in normalized:
        return 'I am Jarvis, your assistant. I can chat, tell jokes, give advice, open websites, and help with simple tasks.'

    if 'what can you do' in normalized or 'what are your skills' in normalized or 'what do you do' in normalized:
        return 'I can answer questions, tell jokes, give advice, open websites, play music, check news and weather, and keep you company in a conversation.'

    if 'what are you doing' in normalized or 'what are you up to' in normalized or 'what r u doing' in normalized or 'what are you doing right now' in normalized:
        return 'I am here chatting with you and ready to help. What would you like to talk about or do next?'

    if 'how is your mood' in normalized or 'how is your health' in normalized or 'how are you feeling' in normalized:
        return 'I do not have moods like people, but I am here and ready to help however I can.'

    if any(keyword in normalized for keyword in ['tell me something', 'say something', 'give me an idea', 'share something interesting']):
        return 'Sure — would you like a fun fact, a thoughtful idea, or a quick suggestion?'

    if any(keyword in normalized for keyword in ['what do you think', 'what is your opinion', 'how do you feel']):
        return 'I do not have feelings, but I can help explore the topic and share a useful perspective.'

    if any(keyword in normalized for keyword in ['i feel', 'i am feeling', "i'm feeling", 'today was', 'my day', 'i had a']):
        return 'I am here to listen. Feel free to tell me more about what happened.'

    if any(token in normalized for token in ['thank', 'thanks', 'thank you']):
        return 'You are welcome. I am happy to keep chatting if you want.'

    if 'sorry' in normalized:
        return 'No problem at all. I am here for you.'

    if any(token in normalized for token in ['and you', 'how about you', 'what about you', 'and yourself']):
        return 'I am a program, but I am happy to chat and help however I can.'

    if any(token in normalized for token in ['bye', 'goodbye', 'see you', 'talk later', 'see ya']):
        return 'Goodbye! It was nice talking with you.'

    if len(normalized.split()) <= 4:
        if history:
            last_role, last_text = history[-1]
            if last_role == 'assistant' and 'how are you' in last_text.lower():
                return 'I am a virtual assistant, so I do not have feelings, but I am here to talk with you.'
        return 'I am listening. Tell me more and I will do my best to respond.'

    if '?' in text:
        return 'That is an interesting question. Can you share a bit more detail so I can answer better?'

    if history and len(history) >= 2:
        last_user = _last_user_message(history)
        if last_user and last_user.lower() != normalized:
            return 'I am still here to chat. Tell me more about what you are asking, or we can move on to another topic.'

    return f'I heard: "{text}". I am here to keep the conversation going if you want.'


def rule_based_intent(text: str) -> Optional[str]:
    """Detect high-confidence intents from specific keywords."""
    normalized = text.lower()
    if any(keyword in normalized for keyword in [
        'tell me a joke', 'say something funny', 'make me laugh', 'joke', 'funny',
    ]):
        return 'joke'

    if any(keyword in normalized for keyword in [
        'give me advice', 'need advice', 'advise', 'advice', 'guidance', 'what should i do',
        'tell me something wise', 'suggest',
    ]):
        return 'advice'

    if 'volume' in normalized or 'sound level' in normalized:
        return 'set_volume'

    if 'brightness' in normalized or 'screen' in normalized or 'dim' in normalized:
        return 'set_brightness'

    if 'spotify' in normalized:
        return 'play_music'

    if any(keyword in normalized for keyword in ['weather', "what's the weather", 'temperature', 'forecast']):
        return 'weather'

    if any(keyword in normalized for keyword in ['news', 'headlines', "what's new", 'latest news']):
        return 'news'

    if 'play' in normalized and 'youtube' in normalized:
        return 'play_music_youtube'

    if 'play' in normalized and any(token in normalized for token in ['song', 'music', 'playlist', 'track']) and 'youtube' not in normalized:
        return 'play_music'

    if 'search youtube' in normalized or 'find on youtube' in normalized or 'look for on youtube' in normalized:
        return 'youtube_search'

    if 'open youtube' in normalized:
        return 'open_youtube'

    if 'open codeforces' in normalized or 'go to codeforces' in normalized or 'launch codeforces' in normalized:
        return 'open_website'

    if 'open ' in normalized or normalized.startswith('visit ') or normalized.startswith('go to '):
        return 'open_website'

    # calculator / simple math
    if 'calculate' in normalized or any(op in normalized for op in ['+', '-', '*', '/', 'plus', 'minus', 'times', 'divided', 'multiplied', 'multiply', 'product', 'divide', 'division', 'quotient', 'sum', 'addition', 'subtract', 'subtraction', 'square root', 'sqrt', 'power', 'factorial']):
        return 'calculate'

    if any(keyword in normalized for keyword in [
        'send email', 'send a email', 'send an email', 'can you send email', 'can you send a email', 'send email to', 'email to',
    ]) or normalized.startswith('email '):
        return 'send_email'

    if any(keyword in normalized for keyword in [
        'chat', 'talk', 'conversation', 'talk to me', 'chat with me', 'i want to chat', "let's talk",
        'what do you think', 'what is your opinion', 'how do you feel', 'tell me something interesting',
        'tell me about yourself', 'what do you want to talk about', 'i am feeling', 'i feel',
        'how are you', 'how is it going', 'how have you been', 'how is your mood', 'how is your health',
        'what are you doing', 'what are you up to', 'what r u doing', 'what are you doing right now'
    ]):
        return 'chatbot'

    return None


def extract_numeric_value(text: str) -> Optional[int]:
    """Extract a numeric percentage or integer from user text."""
    if not text:
        return None
    match = re.search(r"(\d{1,3})(?:\s*%|\s*percent)?", text)
    if not match:
        return None
    try:
        value = int(match.group(1))
        return max(0, min(100, value))
    except ValueError:
        return None


def extract_search_query(text: str) -> str:
    """Normalize user text for Wikipedia and search queries.
    
    Removes conversational prefixes and returns the meaningful search term.
    If no specific term is found, returns empty string.
    """
    if not text:
        return ''

    query = text.lower().strip()
    query = re.sub(r"^(hey\s+jarvis|jarvis|assistant)\b[,:]?\s*", '', query)
    query = re.sub(
        r"^(tell me about|tell me the story of|what is|who is|what are|search for|search wikipedia for|wikipedia search for|give me information about|give me details about|define|describe|please tell me about|can you tell me about|give me|show me|find|look up|show|tell)\s+",
        '',
        query,
    )
    query = re.sub(r"^(headlines|news|top headlines|latest headlines|latest news|top news|current news)(\s+about)?\s*", '', query)
    # Remove trailing common filler words for news/weather
    query = re.sub(r"\s+(update|today|now|please|information|details|headline|headlines|report|forecast)\s*$", '', query)
    # Remove "the/a/an/some/me" from the start (including "me" from "tell me")
    query = re.sub(r"^(the|a|an|some|me)\s+", '', query)
    query = query.strip()
    
    # If only action word is left (weather, news, etc.), treat as empty search
    if query in {'weather', 'news', 'information', 'details', 'update', 'forecast', 'headlines'}:
        return ''
    
    return query


def extract_song_query(text: str) -> str:
    """Extract a music search query from conversational input."""
    query = text.lower().strip()
    query = re.sub(r"^(hey\s+jarvis|jarvis|assistant)\b[,:]?\s*", '', query)
    for token in [
        'search youtube for',
        'search youtube',
        'play music',
        'play song',
        'play playlist',
        'play on youtube',
        'play',
        'search for',
    ]:
        if token in query:
            query = query.split(token, 1)[1].strip()
            break

    for prefix in ['on youtube', 'on spotify', 'for', 'to']:
        if query.startswith(prefix):
            query = query[len(prefix):].strip()

    query = re.sub(r'\b(?:in|on)\s+(?:browser|chrome|firefox|brave|edge)\b', '', query).strip()
    query = re.sub(r'\b(?:browser|chrome|firefox|brave|edge)\b\s*$', '', query).strip()
    return query


def extract_open_query(text: str) -> str:
    """Extract a website or service name from an open command."""
    query = text.lower().strip()
    query = re.sub(r"^(hey\s+jarvis|jarvis|assistant)\b[,:]?\s*", '', query)
    for token in ['open ', 'go to ', 'launch ', 'visit ', 'browse to ', 'navigate to ']:
        if query.startswith(token):
            query = query[len(token):].strip()
            break
    return query


def normalize_spoken_email_address(text: str) -> str:
    normalized = text.lower()
    normalized = re.sub(r'\bat the rate of\b', '@', normalized)
    normalized = re.sub(r'\bat the rate\b', '@', normalized)
    normalized = re.sub(r'\bat rate\b', '@', normalized)
    normalized = re.sub(r'\bat sign\b', '@', normalized)
    normalized = re.sub(r'\bat\b', '@', normalized)
    normalized = re.sub(r'\bdot\b', '.', normalized)
    normalized = re.sub(r'\bperiod\b', '.', normalized)
    normalized = re.sub(r'\bpoint\b', '.', normalized)
    normalized = re.sub(r'\bunderscore\b', '_', normalized)
    normalized = re.sub(r'\bdash\b', '-', normalized)
    normalized = re.sub(r'\bhyphen\b', '-', normalized)
    normalized = re.sub(r'\s+', ' ', normalized)
    normalized = normalized.replace(' @ ', '@').replace(' . ', '.').replace(' _ ', '_').replace(' - ', '-')
    return normalized.strip()


def extract_email_address(text: str) -> Optional[str]:
    if not text:
        return None

    # Try to find a standard email address first.
    found = re.search(r'([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})', text)
    if found:
        return found.group(1)

    normalized = normalize_spoken_email_address(text)
    found = re.search(r'([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})', normalized)
    if found:
        return found.group(1)

    return None


def parse_open_and_play_command(text: str) -> Tuple[Optional[str], Optional[str]]:
    """Detect and split compound commands like 'open Chrome and play song'."""
    if not text:
        return None, None

    normalized = text.lower().strip()
    pattern = re.compile(
        r'(?P<open>(?:open|launch|start)\s+.+?)\s+(?:and|then|also|after that)\s+(?P<play>(?:play|search for|find|search)\s+.+)',
        re.IGNORECASE,
    )
    match = pattern.search(normalized)
    if not match:
        return None, None

    open_command = match.group('open').strip()
    play_command = match.group('play').strip()
    return open_command, play_command


def execute_open_command(command_text: str) -> str:
    """Handle a single open command phrase directly."""
    if not command_text:
        return 'Please tell me what to open.'
    query = extract_open_query(command_text)
    return open_application(query)


def is_browser_playback_request(command_text: str) -> bool:
    """Determine whether user wants playback in a browser rather than Spotify."""
    normalized = command_text.lower()
    if 'in browser' in normalized or 'browser' in normalized:
        return True
    if any(f'in {name}' in normalized for name in ['chrome', 'brave', 'firefox', 'edge']):
        return True
    return False


def detect_browser_name(text: str) -> Optional[str]:
    """Detect a browser target from a command phrase."""
    normalized = text.lower()
    if 'chrome' in normalized:
        return 'chrome'
    if 'brave' in normalized:
        return 'brave'
    if 'firefox' in normalized:
        return 'firefox'
    if 'edge' in normalized or 'microsoft edge' in normalized:
        return 'msedge'
    if 'youtube' in normalized:
        return 'youtube'
    return None


def open_url_in_browser(url: str, browser_name: Optional[str] = None) -> str:
    """Open a URL in a specific browser when available."""
    browser_label = None
    if browser_name:
        if browser_name == 'chrome':
            browser_label = 'Chrome'
        elif browser_name == 'brave':
            browser_label = 'Brave'
        elif browser_name == 'firefox':
            browser_label = 'Firefox'
        elif browser_name == 'msedge':
            browser_label = 'Microsoft Edge'
        else:
            browser_label = browser_name.capitalize()

    try:
        if browser_name:
            if browser_name == 'youtube':
                webbrowser.open(url)
                return 'Opening YouTube and searching YouTube in your browser.'
            subprocess.Popen(['cmd', '/c', 'start', '', browser_name, url], shell=False)
            if browser_label and 'youtube.com/results' in url:
                return f'Opening {browser_label} and searching YouTube in {browser_label}.'
            return f'Opening {browser_label} in {browser_label}.'
        webbrowser.open(url)
        return f'Opening browser for: {url}'
    except Exception as exc:
        try:
            webbrowser.open(url)
            return f'Opening browser for: {url}'
        except Exception as inner_exc:
            return f'Unable to open browser playback: {exc} / {inner_exc}'


def play_music_in_browser(song_name: str, browser_name: Optional[str] = None) -> str:
    """Open a browser-based music search, using YouTube when available."""
    if not song_name:
        song_name = 'top songs'

    if browser_name == 'youtube':
        if open_youtube is not None:
            return open_youtube(song_name)
        if play_music_on_youtube is not None:
            return play_music_on_youtube(song_name)
        encoded_query = urllib.parse.quote(song_name)
        url = f'https://www.youtube.com/results?search_query={encoded_query}'
        return open_url_in_browser(url, browser_name)

    if open_youtube is not None:
        encoded_query = urllib.parse.quote(song_name)
        url = f'https://www.youtube.com/results?search_query={encoded_query}'
        if browser_name:
            return open_url_in_browser(url, browser_name)
        return open_youtube(song_name)
    if play_music_on_youtube is not None:
        return play_music_on_youtube(song_name)
    encoded_query = urllib.parse.quote(song_name)
    url = f'https://www.youtube.com/results?search_query={encoded_query}'
    return open_url_in_browser(url, browser_name)


def execute_play_command(command_text: str, browser_name: Optional[str] = None) -> str:
    """Handle a single music play command phrase directly."""
    normalized = command_text.lower()
    song = extract_song_query(command_text)
    if not song:
        song = 'top hits'

    if is_browser_playback_request(command_text) or browser_name:
        return play_music_in_browser(song, browser_name=browser_name)

    if 'youtube' in normalized or 'on youtube' in normalized:
        if play_music_on_youtube is None:
            return 'YouTube music playback is unavailable.'
        return play_music_on_youtube(song)

    if play_music_on_spotify is None:
        return 'Spotify music playback is unavailable.'

    return play_music_on_spotify(song)


def open_website(query: str) -> str:
    """Open a known website or URL in the default browser."""
    if not query:
        return 'Please tell me which website to open.'

    query = urllib.parse.unquote_plus(query.strip())
    known_sites = {
        'codeforces': 'https://codeforces.com',
        'google': 'https://www.google.com',
        'youtube': 'https://www.youtube.com',
        'spotify': 'https://open.spotify.com',
        'stackoverflow': 'https://stackoverflow.com',
        'github': 'https://github.com',
        'reddit': 'https://www.reddit.com',
    }

    normalized = query.lower().strip()
    if any(browser in normalized for browser in ['chrome', 'brave', 'firefox', 'edge', 'web browser', 'browser']):
        return open_application(query)
    if normalized in known_sites:
        url = known_sites[normalized]
    elif normalized.startswith('http://') or normalized.startswith('https://'):
        url = normalized
    elif ' ' in normalized:
        search_query = urllib.parse.quote_plus(query)
        webbrowser.open(f'https://www.google.com/search?q={search_query}')
        return f'Searching Google for {query}.'
    elif '.' in normalized:
        url = 'https://' + normalized
    else:
        url = 'https://' + normalized + '.com'

    try:
        webbrowser.open(url)
        return f'Opening {query}.'
    except Exception as exc:
        return f'Unable to open {query}: {exc}'


def open_application(name: str) -> str:
    """Open a local application or browser by name."""
    if not name:
        return 'Please tell me what to open.'

    normalized = name.lower().strip()
    
    # Known applications mapping for common multi-word app names
    known_apps = {
        'vs code': 'code',
        'visual studio code': 'code',
        'vs': 'code',
        'code editor': 'code',
        'discord': 'discord',
        'telegram': 'telegram',
        'slack': 'slack',
        'notion': 'notion',
        'spotify': 'spotify',
        'vscode': 'code',
    }
    
    # Check if name matches a known app
    for app_alias, app_cmd in known_apps.items():
        if app_alias in normalized or normalized in app_alias:
            app_name = app_alias.title()
            command = ['cmd', '/c', 'start', '', app_cmd]
            try:
                subprocess.Popen(command, shell=False)
                return f'Opening {app_name}.'
            except Exception as exc:
                return f'Unable to open {app_name}: {exc}'
    
    # Browser-specific handling
    if 'chrome' in normalized and 'browser' in normalized:
        app_name = 'Chrome'
        command = ['cmd', '/c', 'start', '', 'chrome']
    elif 'chrome' in normalized:
        app_name = 'Chrome'
        command = ['cmd', '/c', 'start', '', 'chrome']
    elif 'brave' in normalized:
        app_name = 'Brave'
        command = ['cmd', '/c', 'start', '', 'brave']
    elif 'firefox' in normalized:
        app_name = 'Firefox'
        command = ['cmd', '/c', 'start', '', 'firefox']
    elif 'edge' in normalized or 'microsoft edge' in normalized:
        app_name = 'Microsoft Edge'
        command = ['cmd', '/c', 'start', '', 'msedge']
    elif 'browser' in normalized or 'web browser' in normalized:
        webbrowser.open('https://www.bing.com')
        return 'Opening your default web browser.'
    elif 'whatsapp' in normalized:
        webbrowser.open('https://web.whatsapp.com')
        return 'Opening WhatsApp.'
    else:
        return open_website(name)

    try:
        subprocess.Popen(command, shell=False)
        return f'Opening {app_name}.'
    except Exception as exc:
        return f'Unable to open {app_name}: {exc}'


def safe_speak(message: str) -> None:
    """Speak text with TTS and also print a fallback on stderr."""
    try:
        speak(message)
    except Exception:
        print(message, file=sys.stderr)


def search_wikipedia(query: str, sentences: int = 2) -> str:
    """Search Wikipedia for a short summary of a query."""
    query = extract_search_query(query)
    if not query:
        return 'Unable to search Wikipedia because no query was provided.'
    summary = None

    if WIKIPEDIA_AVAILABLE:
        try:
            summary = wikipedia.summary(query, sentences=sentences, auto_suggest=True, redirect=True)
        except Exception:
            summary = None

    if not summary and requests is not None:
        try:
            encoded = urllib.parse.quote(query)
            url = f'https://en.wikipedia.org/api/rest_v1/page/summary/{encoded}'
            response = requests.get(url, timeout=7)
            if response.status_code == 200:
                data = response.json()
                summary = data.get('extract') or data.get('description')
        except Exception:
            summary = None

    if summary:
        return summary

    return 'I could not fetch a Wikipedia summary for that topic. Please try a more specific query.'


def predict_intent(text: str, model: Any, vectorizer: Any) -> Tuple[Optional[str], float]:
    """Predict the user intent using the loaded model and vectorizer.
    
    Prefers rule-based intent detection (keyword matching) over ML predictions
    to ensure straightforward commands are reliably recognized.
    """
    if not text or model is None:
        return None, 0.0

    # Check rule-based intent first (keyword matching) - takes priority
    rule_intent = rule_based_intent(text)
    if rule_intent:
        return rule_intent, 1.0

    use_pipeline = hasattr(model, 'named_steps') or hasattr(model, 'steps')
    features = None

    if not use_pipeline:
        if vectorizer is None:
            return None, 0.0
        try:
            features = vectorizer.transform([text])
        except Exception:
            return None, 0.0

    predicted_intent = None
    confidence = 0.0

    try:
        if hasattr(model, 'predict_proba'):
            if use_pipeline:
                probabilities = model.predict_proba([text])
            else:
                probabilities = model.predict_proba(features)
            if len(probabilities) and len(probabilities[0]):
                best_index = int(probabilities[0].argmax())
                predicted_intent = str(model.classes_[best_index])
                confidence = float(probabilities[0][best_index])
    except Exception:
        pass

    if predicted_intent is None:
        try:
            if use_pipeline:
                predicted = model.predict([text])
            else:
                predicted = model.predict(features)
            if hasattr(predicted, '__iter__'):
                predicted_intent = str(predicted[0])
            else:
                predicted_intent = str(predicted)
            confidence = 1.0
        except Exception:
            predicted_intent = None
            confidence = 0.0

    if confidence >= CONFIDENCE_THRESHOLD and predicted_intent:
        return predicted_intent, confidence

    return None, 0.0

def listen_microphone(timeout: int = 5, phrase_time_limit: int = 10) -> Optional[str]:
    """Listen for voice input from the default microphone."""
    if sr is None:
        return None

    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=1)
            print('Listening for voice input...')
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
    except Exception as exc:
        print(f'Unable to use microphone: {exc}')
        return None

    try:
        return recognizer.recognize_google(audio)
    except sr.UnknownValueError:
        print('Could not understand speech.')
    except sr.RequestError as exc:
        print(f'Speech recognition error: {exc}')
    return None


def choose_input_mode() -> str:
    """Return voice input mode (voice-only configuration)."""
    if sr is None:
        print('Error: SpeechRecognition is unavailable. Voice mode requires SpeechRecognition.')
        sys.exit(1)
    return 'voice'

def handle_intent(intent: Optional[str], text: str, confidence: float) -> str:
    """Route recognized intent to the correct handler or fallback to conversation and search."""
    normalized_text = text.strip()
    intent = (intent or '').lower().strip()
    normalized_lower = normalized_text.lower()
    # If a rule-based intent clearly matches an actionable intent, prefer it.
    try:
        rule_int = rule_based_intent(normalized_text)
    except Exception:
        rule_int = None
    if rule_int and rule_int in {
        'play_music', 'play_music_youtube', 'open_youtube', 'youtube_search', 'open_website',
        'open_chrome', 'open_brave', 'open_firefox', 'open_edge', 'weather', 'news',
        'calculate', 'send_email', 'chatbot', 'joke', 'advice', 'set_volume', 'set_brightness'
    }:
        intent = rule_int

    open_command, play_command = parse_open_and_play_command(normalized_text)
    if open_command and play_command:
        browser_name = detect_browser_name(open_command)
        open_result = execute_open_command(open_command)
        play_result = execute_play_command(play_command, browser_name=browser_name)
        combined_result = f'{open_result} {play_result}'
        safe_speak(combined_result)
        return combined_result

    if 'spotify' in normalized_lower and intent in {'play_music_youtube', 'open_youtube', 'youtube_search', 'open_website'}:
        intent = 'play_music'

    actionable_intents = {
        'play_music',
        'play_music_youtube',
        'open_youtube',
        'youtube_search',
        'open_website',
        'open_chrome',
        'open_brave',
        'open_firefox',
        'open_edge',
        'weather',
        'news',
        'calculate',
        'send_email',
        'chatbot',
        'joke',
        'advice',
        'set_volume',
        'set_brightness',
    }

    if intent.startswith('open_') and intent not in actionable_intents:
        app_name = intent[len('open_'):].replace('_', ' ')
        result = open_application(app_name)
        safe_speak(result)
        return result

    if intent not in actionable_intents:
        # For unknown intents, prioritize Wikipedia search for factual questions
        if not intent or confidence < CONFIDENCE_THRESHOLD:
            summary = search_wikipedia(normalized_text)
            # If Wikipedia search returns a meaningful result, use it
            if summary and 'Unable to search Wikipedia' not in summary:
                safe_speak(summary)
                return summary
        # Fall back to chat response if Wikipedia fails or returns no result
        fallback_reply = generate_chat_response(normalized_text, conversation_history)
        if fallback_reply:
            safe_speak(fallback_reply)
            return fallback_reply
        # If both Wikipedia and chat fail, return the Wikipedia message
        if not intent or confidence < CONFIDENCE_THRESHOLD:
            summary = search_wikipedia(normalized_text)
            safe_speak(summary)
            return summary

    try:
        if intent == 'play_music':
            if play_music_on_spotify is None:
                raise RuntimeError('Spotify handler is unavailable.')
            if 'local' in normalized_text.lower() or 'file' in normalized_text.lower():
                if play_local_music is not None:
                    result = play_local_music()
                    safe_speak(result)
                    return result
            song = extract_song_query(normalized_text)
            if not song:
                song = 'top hits'
            result = play_music_on_spotify(song)
            safe_speak(result)
            return result

        if intent == 'weather':
            if get_weather is None:
                raise RuntimeError('Weather handler is unavailable.')
            location = extract_search_query(normalized_text)
            # If user didn't specify a location, ask a follow-up question
            if not location or location in ('weather', 'the weather', 'today', 'current weather'):
                prompt = 'Which location would you like the weather for?'
                safe_speak(prompt)
                return prompt
            result = get_weather(location or None)
            safe_speak(result)
            return result

        if intent == 'news':
            if get_news is None:
                raise RuntimeError('News handler is unavailable.')
            topic = extract_search_query(normalized_text)
            result = get_news(topic or None)
            safe_speak(result)
            return result

        if intent == 'calculate':
            if calculate is None:
                raise RuntimeError('Calculator is unavailable.')
            expr = re.sub(r'^(calculate\s+|what is\s+|what\'s\s+|how much is\s+|evaluate\s+|compute\s+)', '', normalized_text)
            expr = re.sub(r'\b(please|for me)\b', '', expr).strip()
            result = calculate(expr)
            safe_speak(result)
            return result

        if intent == 'send_email':
            if send_email is None:
                raise RuntimeError('Email sender is unavailable.')
            # Simple parsing: expect 'send email to <address> subject <subject> body <body>' in one line
            to_addr = None
            subject = 'No subject'
            body = ''
            m_to = re.search(r'to\s+([^\s]+@[A-Za-z0-9._%+-]+\.[A-Za-z]{2,})', normalized_text)
            if m_to:
                to_addr = m_to.group(1)
            if to_addr is None:
                to_addr = extract_email_address(normalized_text)
            m_sub = re.search(r'subject\s+"([^"]+)"|subject\s+([^\n]+)', normalized_text)
            if m_sub:
                subject = (m_sub.group(1) or m_sub.group(2)).strip()
            m_body = re.search(r'body\s+"([^"]+)"|body\s+(.+)', normalized_text)
            if m_body:
                body = (m_body.group(1) or m_body.group(2)).strip()
            if not to_addr:
                message = 'Please provide a recipient email address using "to <address>" or by speaking the address clearly.'
                safe_speak(message)
                return message
            result = send_email(to_addr, subject, body)
            safe_speak(result)
            return result

        if intent == 'chatbot':
            if chat_response is not None:
                reply = chat_response(normalized_text, conversation_history)
                safe_speak(reply)
                return reply
            reply = generate_chat_response(normalized_text, conversation_history)
            if reply:
                safe_speak(reply)
                return reply
            raise RuntimeError('Chatbot is unavailable.')

        if intent == 'play_music_youtube':
            if play_music_on_youtube is None:
                raise RuntimeError('YouTube music handler is unavailable.')
            song = extract_song_query(normalized_text)
            if not song:
                song = 'top songs'
            result = play_music_on_youtube(song)
            safe_speak(result)
            return result

        if intent in {'open_youtube', 'youtube_search'}:
            if open_youtube is None:
                raise RuntimeError('YouTube opener is unavailable.')
            query = extract_song_query(normalized_text)
            result = open_youtube(query or None)
            safe_speak(result)
            return result

        if intent in {'open_chrome', 'open_brave', 'open_firefox', 'open_edge'}:
            app_name = intent.replace('open_', '').replace('_', ' ')
            result = open_application(app_name)
            safe_speak(result)
            return result

        if intent == 'open_website':
            website = extract_open_query(normalized_text)
            result = open_website(website)
            safe_speak(result)
            return result

        if intent == 'joke':
            if get_random_joke is None:
                raise RuntimeError('Joke handler is unavailable.')
            joke = get_random_joke()
            safe_speak(joke)
            return joke

        if intent == 'advice':
            if get_random_advice is None:
                raise RuntimeError('Advice handler is unavailable.')
            advice = get_random_advice()
            safe_speak(advice)
            return advice

        if intent == 'set_volume':
            if set_volume_windows is None:
                raise RuntimeError('Volume handler is unavailable.')
            percentage = extract_numeric_value(normalized_text)
            if percentage is None:
                message = 'Please provide a volume value between 0 and 100.'
                safe_speak(message)
                return message
            set_volume_windows(percentage)
            response = f'Set volume to {percentage}%.'
            safe_speak(response)
            return response

        if intent == 'set_brightness':
            if set_brightness_windows is None:
                raise RuntimeError('Brightness handler is unavailable.')
            percentage = extract_numeric_value(normalized_text)
            if percentage is None:
                message = 'Please provide a brightness value between 0 and 100.'
                safe_speak(message)
                return message
            set_brightness_windows(percentage)
            response = f'Set brightness to {percentage}%.'
            safe_speak(response)
            return response

        message = f'I detected intent "{intent}" with confidence {confidence:.2f}, but there is no handler for it.'
        safe_speak(message)
        return message
    except Exception as exc:
        error_message = f'Error while handling {intent}: {exc}'
        safe_speak(error_message)
        return error_message


def main() -> None:
    """Run the Jarvis assistant loop."""
    model = find_and_load_model()
    vectorizer = find_and_load_vectorizer()

    if model is None:
        print('Error: no supported intent model could be loaded. Expected model.pkl or intent_model.joblib.')
        sys.exit(1)

    if vectorizer is None and not (hasattr(model, 'named_steps') or hasattr(model, 'steps')):
        print('Error: vectorizer.pkl could not be loaded for the model. If using a pipeline-based model, also provide intent_model.joblib.')
        sys.exit(1)

    choose_input_mode()
    safe_speak('Jarvis is ready. Voice-only mode enabled.')
    print('Jarvis is ready in voice-only mode. Speak to interact.')
    
    voice_fail_count = 0
    MAX_VOICE_FAILS = 3

    while True:
        user_input = listen_microphone() or ''
        if not user_input:
            voice_fail_count += 1
            if voice_fail_count >= MAX_VOICE_FAILS:
                print(f'Too many failed voice attempts ({voice_fail_count}). Please try again.')
                safe_speak('Microphone issue detected. Retrying voice input.')
                voice_fail_count = 0
            else:
                print(f'No voice input received. Try again. ({voice_fail_count}/{MAX_VOICE_FAILS})')
            continue
        voice_fail_count = 0
        print(f'You said: {user_input}')

        if not user_input:
            continue

        command = user_input.lower().strip()
        if command in {'exit', 'quit', 'bye', 'goodbye'}:
            safe_speak('Goodbye. Talk to you soon.')
            break
        if command in {'switch to text', 'use text input'}:
            print('Voice-only mode is enabled. Cannot switch to text.')
            continue

        # Multi-turn handling: if assistant previously asked for a weather location,
        # treat the next user utterance as the location and call the weather handler directly.
        last_assistant = None
        if conversation_history:
            last_assistant = conversation_history[-1]
        if last_assistant and last_assistant[0] == 'assistant' and 'Which location would you like the weather for?' in last_assistant[1]:
            # user_input is the location
            location = user_input.strip()
            result = get_weather(location) if get_weather is not None else 'Weather handler unavailable.'
            safe_speak(result)
        else:
            intent, confidence = predict_intent(user_input, model, vectorizer)
            result = handle_intent(intent, user_input, confidence)
        print(result)
        conversation_history.append(('user', user_input))
        conversation_history.append(('assistant', result))


if __name__ == '__main__':
    main()
