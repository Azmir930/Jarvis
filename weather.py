import webbrowser
import urllib.parse
try:
    import requests
except Exception:
    requests = None


def get_weather(location: str = None) -> str:
    """Return a short weather summary for the given location.

    Uses wttr.in for a quick text summary if `requests` is available, otherwise opens the browser.
    """
    loc = (location or '').strip() or 'your location'
    if requests is not None:
        try:
            target = urllib.parse.quote(location or '')
            url = f'https://wttr.in/{target}?format=3'
            resp = requests.get(url, timeout=5)
            if resp.status_code == 200:
                return resp.text.strip()
        except Exception:
            pass

    # fallback: open browser
    if location:
        webbrowser.open(f'https://www.google.com/search?q=weather+{urllib.parse.quote(location)}')
        return f'Opened browser to show weather for {location}.'
    webbrowser.open('https://www.google.com/search?q=weather')
    return 'Opened browser to show local weather.'
