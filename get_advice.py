"""Advice helper module for Jarvis.

This module fetches advice from Advice Slip API when possible and falls back to local advice.
"""
import random

try:
    import requests
except ImportError:
    requests = None

API_URL = 'https://api.adviceslip.com/advice'

ADVICES = [
    "If you have the chance, take it!",
    "Trust yourself and keep moving forward.",
    "Small steps every day lead to big changes.",
    "Focus on what you can control and let the rest go.",
    "When in doubt, choose kindness.",
    "Stay curious and keep learning.",
    "Break big tasks into smaller, manageable pieces.",
    "Remember to take breaks and recharge.",
    "Listen more than you speak when you're unsure.",
    "Keep a positive mindset and handle setbacks as lessons.",
]


def _fetch_advice_from_api() -> str | None:
    if requests is None:
        return None

    try:
        response = requests.get(API_URL, timeout=7)
        if response.status_code != 200:
            return None
        data = response.json()
        slip = data.get('slip') if isinstance(data, dict) else None
        if isinstance(slip, dict):
            return slip.get('advice')
    except Exception:
        return None
    return None


def get_random_advice() -> str:
    advice = _fetch_advice_from_api()
    if advice:
        return advice
    return random.choice(ADVICES)
