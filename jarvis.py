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

from chatbot import chat_response

try:
    from get_jokes import get_random_joke
except Exception:
    get_random_joke = None

try:
    from knowledge_base import get_static_answer
except Exception:
    get_static_answer = None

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

# Local FAQ to answer common factual questions without external calls
LOCAL_FAQ = {
    'capital of bangladesh': 'Dhaka is the capital and largest city of Bangladesh.',
    'why is the sky blue': 'The sky appears blue because molecules in Earth\'s atmosphere scatter shorter blue wavelengths of sunlight more than longer red wavelengths, a process called Rayleigh scattering.',
    'who invented the telephone': 'Alexander Graham Bell is widely credited with inventing the first practical telephone in 1876.',
    'largest ocean': 'The Pacific Ocean is the largest ocean on Earth.',
    'explain photosynthesis': 'Photosynthesis is the process by which plants, algae, and some bacteria convert sunlight, carbon dioxide, and water into chemical energy stored as glucose, releasing oxygen as a byproduct.',
    'what causes earthquakes': 'Earthquakes are caused by sudden movements along faults in Earth\'s crust, usually when stress builds up from tectonic plate motion and then releases.',
    'speed of light': 'The speed of light in a vacuum is approximately 299,792,458 meters per second.',
    'who wrote hamlet': 'Hamlet was written by William Shakespeare.',
    'tallest mountain': 'Mount Everest is the Earth\'s highest mountain above sea level, located in the Himalayas.',
    'difference between weather and climate': 'Weather describes short-term atmospheric conditions in a place, while climate describes long-term patterns and averages of weather over years or decades.',
    'why do seasons occur': 'Seasons occur because Earth is tilted on its axis as it orbits the Sun, so different hemispheres receive more direct sunlight at different times of the year.',
    'what is dna': 'DNA, or deoxyribonucleic acid, is the molecule that carries genetic information in living organisms and is organized into genes.',
    'purpose of the united nations': 'The United Nations was founded to promote peace, security, cooperation, and human rights around the world.',
    'how does a computer work': 'A computer processes input data using hardware like a CPU and memory, executes programs stored in memory, and produces output through devices like screens or speakers.',
    'what is the internet': 'The internet is a global network of connected computers and servers that exchange data using standard communication protocols.',
    'define artificial intelligence': 'Artificial intelligence is the field of computer science focused on creating systems that can perform tasks that normally require human intelligence, such as learning, reasoning, and problem-solving.',
    'why do we dream': 'Scientists believe dreams help process emotions, consolidate memories, and rehearse responses, though the exact purpose of dreaming is still being studied.',
    'what is gravity': 'Gravity is the force that attracts objects with mass toward one another; on Earth, it pulls objects toward the planet\'s center.',
    'explain the water cycle': 'The water cycle describes how water evaporates from surfaces, condenses into clouds, and returns as precipitation, continuously moving through Earth\'s atmosphere and surface.',
    'what is a black hole': 'A black hole is an object with gravity so strong that not even light can escape from within its event horizon.',
    'why is the moon visible': 'The Moon is visible because it reflects sunlight toward Earth while it orbits our planet.',
    'what is renewable energy': 'Renewable energy comes from natural sources that are replenished, such as sunlight, wind, water, geothermal heat, and biomass.',
    'explain blockchain technology': 'Blockchain is a distributed ledger technology where records are grouped into blocks, cryptographically linked, and shared across a network to ensure transparency and tamper resistance.',
    'what is quantum computing': 'Quantum computing uses the principles of quantum mechanics, such as superposition and entanglement, to perform certain calculations more efficiently than classical computers.',
    'what is cybersecurity': 'Cybersecurity is the practice of protecting computer systems, networks, and data from unauthorized access, attack, or damage.',
    'what is probability': 'Probability measures the likelihood of an event occurring, usually expressed as a number between 0 and 1.',
    'explain bayes theorem': 'Bayes\' theorem describes how to update the probability of a hypothesis based on new evidence, using prior probability and the likelihood of the evidence.',
    'what is the fibonacci sequence': 'The Fibonacci sequence is a series of numbers where each number is the sum of the two preceding ones, starting with 0 and 1.',
    'what is a matrix': 'A matrix is a rectangular array of numbers arranged in rows and columns, often used in linear algebra to represent transformations and systems of equations.',
    'what is calculus': 'Calculus is the branch of mathematics that studies change, using derivatives to describe rates of change and integrals to measure accumulation.',
    'what is pi': 'The value of π (pi) is approximately 3.141592653589793, and it is the ratio of a circle\'s circumference to its diameter.',
    'what is an atom': 'An atom is the smallest unit of a chemical element, consisting of a nucleus of protons and neutrons surrounded by electrons.',
    'what is a molecule': 'A molecule is a group of two or more atoms held together by chemical bonds.',
    'what is evolution': 'Evolution is the process by which populations of organisms change over generations through variation, natural selection, and genetic inheritance.',
    'what is natural selection': 'Natural selection is the process where organisms better adapted to their environment tend to survive and reproduce, passing beneficial traits to offspring.',
    'what is the periodic table': 'The periodic table is a chart that organizes elements by increasing atomic number and recurring chemical properties.',
    'what is nuclear fusion': 'Nuclear fusion is a reaction where atomic nuclei combine to form heavier nuclei, releasing energy.',
    'what is nuclear fission': 'Nuclear fission is a reaction where a heavy atomic nucleus splits into smaller parts, releasing energy.',
    'why do objects fall': 'Objects fall because gravity attracts them toward Earth\'s center.',
    'what is entropy': 'Entropy is a measure of disorder or randomness in a system; in thermodynamics, it often increases over time.',
    'what is relativity': 'Relativity refers to Einstein\'s theories that describe the relationships between space, time, and gravity, including special relativity and general relativity.',
    'what is energy': 'Energy is the capacity to do work or produce change, and it comes in many forms such as kinetic, potential, thermal, and electrical.',
    'what is momentum': 'Momentum is the product of an object\'s mass and velocity; it describes how difficult it is to stop the object.',
    'why is the earth round': 'Earth is roughly spherical because gravity pulls matter toward the center, forming a shape with the least gravitational potential energy.',
    'what causes tides': 'Tides are caused by the gravitational pull of the Moon and Sun on Earth\'s oceans.',
    'what is climate change': 'Climate change refers to long-term shifts in temperature and weather patterns, often driven by human activities such as burning fossil fuels.',
    'who was napoleon': 'Napoleon Bonaparte was a French military leader who rose to power during the French Revolution and became Emperor of the French in the early 19th century.',
    'what caused world war i': 'World War I was triggered by the assassination of Archduke Franz Ferdinand of Austria and fueled by militarism, alliances, imperialism, and nationalism.',
    'what caused world war ii': 'World War II was caused by aggressive expansion by Nazi Germany, Italy, and Japan, unresolved issues from World War I, and the failure of appeasement.',
    'what was the cold war': 'The Cold War was a period of political tension between the United States and the Soviet Union after World War II, fought through proxy wars, arms races, and ideology rather than direct conflict.',
    'what is morality': 'Morality is a system of principles that distinguish right from wrong and guide behavior based on values such as fairness and harm reduction.',
    'what is free will': 'Free will is the idea that people can make choices independently of certain forms of external or deterministic control.',
    'can ai be conscious': 'Whether AI can be conscious is a philosophical question; current systems do not have subjective awareness, though researchers debate future possibilities.',
}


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

    if any(keyword in normalized for keyword in ['time', 'what time', 'what is the time', 'current time', 'tell me the time', 'what time is it', 'what is time']):
        return 'time'

    if any(keyword in normalized for keyword in ['news', 'headlines', "what's new", 'latest news', 'match', 'world cup', 'fifa', 'sports']):
        return 'news'

    if any(keyword in normalized for keyword in ['off the laptop', 'turn off the laptop', 'shut down', 'turn off computer', 'power off', 'turn off the computer', 'shutdown']):
        return 'shutdown_laptop'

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
    has_operator = bool(re.search(r'(?<![\w])(?:\+|\-|\*|/|%)(?![\w])', normalized))
    has_number = bool(re.search(r'\d', normalized))

    explicit_math_patterns = [
        r'\b\d+(?:\.\d+)?\b.*\b(?:plus|minus|times|multiplied|multiply|divided|divide|division|over|into|power|mod|modulo|sum|addition|subtraction|difference|product|quotient)\b.*\b\d+(?:\.\d+)?\b',
        r'\b(?:plus|minus|times|multiplied|multiply|divided|divide|division|over|into|power|mod|modulo|sum|addition|subtraction|difference|product|quotient)\b.*\b\d+(?:\.\d+)?\b.*\b\d+(?:\.\d+)?\b',
        r'\b\d+(?:\.\d+)?\b.*\b(?:square|squared|cubed|square root|sqrt|factorial)\b',
        r'\b(?:square|squared|cubed|square root|sqrt|factorial)\b.*\b\d+(?:\.\d+)?\b'
    ]
    if 'calculate' in normalized:
        return 'calculate'

    if has_operator and has_number:
        return 'calculate'

    if any(re.search(pattern, normalized) for pattern in explicit_math_patterns):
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

    # Detect simple counting/arithmetic questions like "how many" or "how much" with numbers.
    # Only treat these as calculator requests when the question explicitly asks about quantity.
    if any(phrase in normalized for phrase in ['how many', 'how much', 'how many are', 'how many left', 'how many more']):
        return 'calculate'

    if any(keyword in normalized for keyword in [
        'who is ', 'what is ', 'tell me about ', 'wikipedia ', 'what are ', 'search for '
    ]):
        return 'wikipedia'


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
    desktop_app_aliases = {
        'notepad', 'calculator', 'calc', 'paint', 'mspaint',
        'cmd', 'command prompt', 'powershell', 'terminal',
        'file explorer', 'explorer', 'task manager', 'taskmgr',
        'settings', 'control panel', 'word', 'excel', 'powerpoint',
        'outlook', 'teams', 'discord', 'telegram', 'slack', 'notion',
        'spotify', 'vs code', 'visual studio code', 'vscode', 'code editor'
    }

    if any(browser in normalized for browser in ['chrome', 'brave', 'firefox', 'edge', 'web browser', 'browser']):
        return open_application(query)
    if normalized in desktop_app_aliases or normalized.startswith('vs ') or normalized.startswith('visual studio code'):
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
        'notepad': 'notepad',
        'calculator': 'calc',
        'calc': 'calc',
        'paint': 'mspaint',
        'mspaint': 'mspaint',
        'command prompt': 'cmd',
        'cmd': 'cmd',
        'powershell': 'powershell',
        'terminal': 'wt',
        'file explorer': 'explorer',
        'explorer': 'explorer',
        'task manager': 'taskmgr',
        'taskmgr': 'taskmgr',
        'settings': 'ms-settings',
        'control panel': 'control',
        'word': 'winword',
        'excel': 'excel',
        'powerpoint': 'powerpnt',
        'outlook': 'outlook',
        'teams': 'teams',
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
        # Try a generic launch for unknown desktop app names first.
        # Only fall back to website logic if the text looks like a URL/site.
        if normalized.startswith('http://') or normalized.startswith('https://') or normalized.startswith('www.'):
            return open_website(name)
        try:
            subprocess.Popen(['cmd', '/c', 'start', '', name], shell=False)
            return f'Opening {name}.'
        except Exception:
            return open_website(name)

    try:
        subprocess.Popen(command, shell=False)
        return f'Opening {app_name}.'
    except Exception as exc:
        return f'Unable to open {app_name}: {exc}'


def safe_speak(message: str) -> None:
    """Print text to console only. Browser handles TTS via Web Speech API."""
    print(f"[JARVIS] {message}")


def search_wikipedia(query: str, sentences: int = 2) -> str:
    """Search Wikipedia for a short summary of a query."""
    original_query = query
    query = extract_search_query(query)
    if not query:
        return 'Unable to search Wikipedia because no query was provided.'

    # Check local FAQ first
    qnorm = normalize_text(query)
    for key, answer in LOCAL_FAQ.items():
        if key in qnorm or qnorm in key:
            return answer

    # Try python-wikipedia library first
    if WIKIPEDIA_AVAILABLE:
        try:
            result = wikipedia.summary(query, sentences=sentences, auto_suggest=True, redirect=True)
            if result and len(result) > 50:
                return result.strip()
        except wikipedia.exceptions.DisambiguationError as e:
            if e.options:
                skip_keywords = ['rivalry', 'comparison', 'vs', 'versus', 'debate', 'mess', 'military', 'disambiguation']
                best_option = next((opt for opt in e.options if not any(kw in opt.lower() for kw in skip_keywords)), e.options[0])
                try:
                    result = wikipedia.summary(best_option, sentences=sentences, auto_suggest=False, redirect=True)
                    if result and len(result) > 50:
                        return result.strip()
                except Exception:
                    pass
        except Exception as e:
            print(f"Wikipedia error for '{query}': {type(e).__name__}")

    # Robust REST fallback with retries
    if requests is not None:
        encoded = urllib.parse.quote(query)
        url = f'https://en.wikipedia.org/api/rest_v1/page/summary/{encoded}'
        backoffs = [0.5, 1.0, 2.0]
        for wait in backoffs:
            try:
                response = requests.get(url, timeout=5, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'})
                if response.status_code == 200:
                    try:
                        data = response.json()
                    except Exception as je:
                        print(f'Wikipedia REST JSON error: {je}')
                        data = None
                    if data:
                        api_result = data.get('extract') or data.get('description')
                        if api_result and len(api_result) > 20:
                            return api_result.strip()
                elif response.status_code == 404:
                    break
            except Exception as e:
                print(f'Wikipedia API fallback error: {type(e).__name__}')
            import time
            time.sleep(wait)

    return 'I could not fetch a Wikipedia summary for that topic. Please try a more specific query.'


def predict_intent(text: str, model: Any, vectorizer: Any) -> Tuple[Optional[str], float]:
    """Predict the user intent using the loaded model and vectorizer.
    
    Prefers rule-based intent detection (keyword matching) over ML predictions
    to ensure straightforward commands are reliably recognized.
    """
    if not text or model is None:
        return None, 0.0

    # Debug: show the text being predicted
    try:
        print(f'Predicting intent for: "{text}"')
    except Exception:
        pass

    # Check rule-based intent first (keyword matching) - takes priority
    rule_intent = rule_based_intent(text)
    if rule_intent:
        try:
            print(f'Rule-based intent detected: {rule_intent}')
        except Exception:
            pass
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
        try:
            print(f'Model predicted intent: {predicted_intent} (confidence={confidence:.2f})')
        except Exception:
            pass
        return predicted_intent, confidence

    try:
        print('No confident intent detected; falling back to chat/Wikipedia.')
    except Exception:
        pass
    return None, 0.0

def listen_microphone(timeout: int = 8, phrase_time_limit: int = 15) -> Optional[str]:
    """Listen for voice input from the default microphone with improved timeout handling.
    
    Args:
        timeout: Maximum seconds to wait for phrase to start (default 8)
        phrase_time_limit: Maximum seconds for phrase duration (default 15)
    
    Returns:
        Recognized text or None if recognition failed
    """
    if sr is None:
        return None

    recognizer = sr.Recognizer()
    # Tune recognizer for ambient conditions
    recognizer.dynamic_energy_threshold = True
    recognizer.pause_threshold = 0.8

    try:
        with sr.Microphone() as source:
            # Give a bit more time to sample ambient noise for noisy environments
            recognizer.adjust_for_ambient_noise(source, duration=1.5)
            print('Listening for voice input...')
            try:
                audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
            except sr.WaitTimeoutError:
                print('Listening timed out waiting for phrase to start.')
                return None
    except sr.RequestError as exc:
        print(f'Microphone error: {exc}')
        return None
    except sr.UnknownValueError:
        print('Could not understand speech.')
        return None
    except Exception as exc:
        print(f'Audio error: {exc}')
        return None

    try:
        # Explicitly request English recognition; change if user needs other locale
        return recognizer.recognize_google(audio, language='en-US')
    except sr.UnknownValueError:
        print('Could not understand speech. Please speak clearly.')
        return None
    except sr.RequestError as exc:
        print(f'Speech recognition service error: {exc}')
        return None
    except Exception as exc:
        print(f'Recognition error: {exc}')
        return None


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
        'open_chrome', 'open_brave', 'open_firefox', 'open_edge', 'weather', 'time', 'news',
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
        'time',
        'news',
        'calculate',
        'send_email',
        'chatbot',
        'joke',
        'advice',
        'set_volume',
        'set_brightness',
        'wikipedia',
        'shutdown_laptop',
    }

    if intent.startswith('open_') and intent not in actionable_intents:
        app_name = intent[len('open_'):].replace('_', ' ')
        result = open_application(app_name)
        safe_speak(result)
        return result

    if intent not in actionable_intents:
        # For unknown intents, try (1) math calculation, (2) local FAQ, (3) Wikipedia, (4) chatbot
        # 1) Math attempt
        try:
            # If there are obvious math tokens, try the calculator
            if calculate is not None and re.search(r"\d|plus|minus|times|divided|calculate|how many|what is", normalized_text.lower()):
                calc_result = calculate(normalized_text)
                if calc_result and not calc_result.lower().startswith('calculation error'):
                    safe_speak(calc_result)
                    return calc_result
        except Exception:
            pass

        # 2) static knowledge base fallback
        if get_static_answer is not None:
            static_answer = get_static_answer(normalized_text)
            if static_answer:
                safe_speak(static_answer)
                return static_answer

        # 3) local FAQ
        qnorm = normalize_text(normalized_text)
        for key, answer in LOCAL_FAQ.items():
            if key in qnorm or qnorm in key:
                safe_speak(answer)
                return answer

        # 4) Wikipedia / factual lookup
        if not intent or confidence < CONFIDENCE_THRESHOLD:
            summary = search_wikipedia(normalized_text)
            if summary and 'Unable to search Wikipedia' not in summary and 'could not fetch' not in summary.lower():
                safe_speak(summary)
                return summary

        # 4) Chatbot fallback
        if chat_response is not None:
            fallback_reply = chat_response(normalized_text, conversation_history)
        else:
            fallback_reply = generate_chat_response(normalized_text, conversation_history)
            
        if fallback_reply:
            safe_speak(fallback_reply)
            return fallback_reply

        # Last resort
        last_resort = 'I am not sure how to help with that. Could you rephrase your question?'
        safe_speak(last_resort)
        return last_resort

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

        if intent == 'time':
            current_time = datetime.datetime.now().strftime('%I:%M %p')
            current_date = datetime.datetime.now().strftime('%A, %B %d, %Y')
            result = f'The current time is {current_time}. Today is {current_date}.'
            safe_speak(result)
            return result

        if intent == 'shutdown_laptop':
            result = 'Shutting down the laptop now.'
            safe_speak(result)
            if os.name == 'nt':
                os.system('shutdown /s /t 5')
            else:
                os.system('shutdown -h +1')
            sys.exit(0)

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

        if intent == 'wikipedia':
            summary = search_wikipedia(normalized_text)
            if summary and 'Unable to search Wikipedia' not in summary and 'could not fetch' not in summary.lower() and "I couldn't find any information" not in summary:
                safe_speak(summary)
                return summary
            else:
                # Fall back to advanced LLM if Wikipedia fails
                if chat_response is not None:
                    reply = chat_response(normalized_text, conversation_history)
                    safe_speak(reply)
                    return reply
                msg = "I couldn't find any information on that."
                safe_speak(msg)
                return msg

        message = f'I detected intent "{intent}" with confidence {confidence:.2f}, but there is no handler for it.'
        safe_speak(message)
        return message
    except Exception as exc:
        error_message = f'Error while handling {intent}: {exc}'
        safe_speak(error_message)
        return error_message


def main() -> None:
    """Run the Jarvis assistant loop with voice input and optional text fallback."""
    model = find_and_load_model()
    vectorizer = find_and_load_vectorizer()

    if model is None:
        print('Error: no supported intent model could be loaded. Expected model.pkl or intent_model.joblib.')
        sys.exit(1)

    if vectorizer is None and not (hasattr(model, 'named_steps') or hasattr(model, 'steps')):
        print('Error: vectorizer.pkl could not be loaded for the model. If using a pipeline-based model, also provide intent_model.joblib.')
        sys.exit(1)

    # Determine input mode
    use_voice = sr is not None
    if use_voice:
        safe_speak('Jarvis is ready. Voice mode enabled. Say "switch to text" to use text input.')
        print('Jarvis is ready. Voice mode enabled. (Say "switch to text" to use text input, or type text anytime by pressing Ctrl+C)')
    else:
        print('Jarvis is ready. Text mode (voice not available).')
    
    voice_fail_count = 0
    MAX_VOICE_FAILS = 5
    text_mode = False

    while True:
        try:
            # Attempt voice input if enabled and not in text mode
            if use_voice and not text_mode:
                # Increase timeout to allow more time to start speaking and longer phrase window
                user_input = listen_microphone(timeout=12, phrase_time_limit=20)
                if user_input:
                    voice_fail_count = 0
                    print(f'You said: {user_input}')
                else:
                    voice_fail_count += 1
                    if voice_fail_count >= MAX_VOICE_FAILS:
                        print(f'\n⚠ Voice recognition failed {voice_fail_count} times.')
                        print('Switching to text input mode. Type your commands or say "switch to voice" to retry.')
                        print('(Type "help" for available commands)')
                        text_mode = True
                        voice_fail_count = 0
                    else:
                        print(f'No input received. Try again. ({voice_fail_count}/{MAX_VOICE_FAILS})')
                    continue
            else:
                # Text input mode
                if not use_voice or text_mode:
                    try:
                        user_input = input('You: ').strip()
                    except EOFError:
                        continue
                    if not user_input:
                        continue
                    print(f'You typed: {user_input}')

            if not user_input:
                continue

            command = user_input.lower().strip()
            
            # Handle mode switching
            if command in {'exit', 'quit', 'bye', 'goodbye'}:
                safe_speak('Goodbye. Talk to you soon.')
                break
            if command == 'switch to voice' and use_voice:
                text_mode = False
                voice_fail_count = 0
                print('Switched to voice mode.')
                safe_speak('Switched to voice mode. Go ahead and speak.')
                continue
            if command == 'switch to text':
                text_mode = True
                print('Switched to text mode.')
                continue
            if command == 'help':
                help_text = '''
Available commands:
  - "switch to text" / "switch to voice" : toggle input mode
  - "exit" / "quit" / "bye" : close Jarvis
  - "what can you do" : list capabilities
  - Or just ask/say anything!
                '''
                print(help_text)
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
        
        except KeyboardInterrupt:
            # Allow switching to text input with Ctrl+C
            if use_voice and not text_mode:
                print('\n(Ctrl+C: Switching to text mode. Type your commands.)')
                text_mode = True
            else:
                print('\nGoodbye!')
                safe_speak('Goodbye.')
                break
        except Exception as exc:
            print(f'Unexpected error: {exc}')
            safe_speak('Sorry, I encountered an error. Please try again.')


if __name__ == '__main__':
    main()
