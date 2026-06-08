import os
from typing import Optional
import urllib.parse
import webbrowser
import time
import base64

try:
    import pyautogui as ui
except ImportError:
    ui = None

try:
    from playsound import playsound
except ImportError:
    playsound = None

AUDIO_EXTENSIONS = {'.mp3', '.wav', '.ogg', '.m4a'}


def play_music_on_spotify(song_name: str) -> str:
    """Open Spotify search and attempt to play the first result."""
    search_query = song_name.strip() if song_name else 'top hits'
    # Try API-based search and playback first (requires SPOTIFY_CLIENT_ID and SPOTIFY_CLIENT_SECRET env vars)
    api_result = _spotify_search_and_play_via_api(search_query)
    if api_result:
        return api_result

    encoded_query = urllib.parse.quote(search_query)
    spotify_uri = f'spotify:search:{encoded_query}'

    opened = False
    try:
        if hasattr(os, 'startfile'):
            os.startfile(spotify_uri)
            opened = True
    except Exception:
        opened = False

    if not opened:
        opened = webbrowser.open(spotify_uri)

    if not opened:
        url = f'https://open.spotify.com/search/{encoded_query}'
        webbrowser.open(url)

    if ui is None:
        return f'Opened Spotify search for "{search_query}". Click a result to play it.'

    time.sleep(7)
    try:
        ui.hotkey('alt', 'tab')
        time.sleep(1)
        ui.press('enter')
    except Exception:
        pass

    return f'Opened Spotify search for "{search_query}" and attempted playback of the first result.'


def is_audio_file(path: str) -> bool:
    _, ext = os.path.splitext(path.lower())
    return ext in AUDIO_EXTENSIONS


def play_local_music(path: str = None) -> str:
    """Play a local audio file or open the user's music folder."""
    if path and os.path.exists(path) and is_audio_file(path):
        try:
            if hasattr(os, 'startfile'):
                os.startfile(path)
                return f'Playing local music file: {path}'
            if playsound is not None:
                playsound(path)
                return f'Playing local music file: {path}'
        except Exception as exc:
            return f'Unable to play local music file: {exc}'

    music_folder = os.path.join(os.path.expanduser('~'), 'Music')
    if os.path.isdir(music_folder):
        try:
            if hasattr(os, 'startfile'):
                os.startfile(music_folder)
                return f'Opened music folder: {music_folder}'
        except Exception:
            pass
    return 'Local music playback is unavailable. Provide a valid path to an audio file.'


def _spotify_search_and_play_via_api(query: str) -> Optional[str]:
    """Use Spotify Web API client credentials flow to search for a track and open its URI.

    Requires environment variables `SPOTIFY_CLIENT_ID` and `SPOTIFY_CLIENT_SECRET` to be set.
    If these are not available or the request fails, returns None.
    """
    try:
        import requests
    except Exception:
        return None

    client_id = os.environ.get('SPOTIFY_CLIENT_ID')
    client_secret = os.environ.get('SPOTIFY_CLIENT_SECRET')
    if not client_id or not client_secret:
        return None

    try:
        token_url = 'https://accounts.spotify.com/api/token'
        auth_header = base64.b64encode(f"{client_id}:{client_secret}".encode()).decode()
        headers = {'Authorization': f'Basic {auth_header}', 'Content-Type': 'application/x-www-form-urlencoded'}
        data = {'grant_type': 'client_credentials'}
        resp = requests.post(token_url, headers=headers, data=data, timeout=5)
        resp.raise_for_status()
        token = resp.json().get('access_token')
        if not token:
            return None

        search_url = 'https://api.spotify.com/v1/search'
        params = {'q': query, 'type': 'track', 'limit': 1}
        headers = {'Authorization': f'Bearer {token}'}
        res = requests.get(search_url, headers=headers, params=params, timeout=5)
        res.raise_for_status()
        items = res.json().get('tracks', {}).get('items', [])
        if not items:
            return None
        track_uri = items[0].get('uri')
        if track_uri and hasattr(os, 'startfile'):
            try:
                os.startfile(track_uri)
                return f'Playing "{query}" on Spotify.'
            except Exception:
                return None
    except Exception:
        return None
    return None


def click_spotify_play_button(template_path: str = 'spotify_play_button.png', timeout: float = 8.0, confidence: float = 0.8) -> bool:
    """Try to locate and click the Spotify play button using an on-screen template image.

    - `template_path` should point to a small cropped image of the green play button as shown in your Spotify client.
    - Returns True if clicked, False otherwise.
    """
    if ui is None:
        return False

    end = time.time() + timeout
    try:
        while time.time() < end:
            try:
                # Use confidence (requires OpenCV installed). Fall back if not supported.
                pos = ui.locateCenterOnScreen(template_path, confidence=confidence)
            except Exception:
                try:
                    pos = ui.locateCenterOnScreen(template_path)
                except Exception:
                    pos = None

            if pos:
                try:
                    ui.click(pos.x, pos.y)
                except Exception:
                    try:
                        ui.click(pos)
                    except Exception:
                        pass
                return True
            time.sleep(0.6)
    except Exception:
        return False
    return False
