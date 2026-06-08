import os
import webbrowser
import urllib.parse

try:
    import requests
except Exception:
    requests = None


def _fetch_headlines_from_api(topic: str = None, limit: int = 3) -> str:
    """Fetch headlines from GNews API (free tier available, no auth required).

    Returns a formatted string of headlines suitable for voice output.
    For higher rate limits, set GNEWS_API_KEY env var from https://gnews.io
    """
    if requests is None:
        return None

    try:
        url = 'https://gnews.io/api/v4/top-headlines'
        params = {
            'country': 'us',
            'max': limit,
        }
        if topic:
            params['q'] = topic

        api_key = os.environ.get('GNEWS_API_KEY')
        if api_key:
            params['apikey'] = api_key

        resp = requests.get(url, params=params, timeout=7)
        resp.raise_for_status()
        data = resp.json()
        articles = data.get('articles', [])

        if not articles:
            return None

        headlines = []
        for i, article in enumerate(articles[:limit], 1):
            title = article.get('title', 'Untitled')
            source = article.get('source', {}).get('name', 'Unknown')
            headlines.append(f'{i}. {title} from {source}.')

        result = ' '.join(headlines)
        return result if result else None
    except Exception:
        return None


def _fetch_google_news_rss(topic: str = None, limit: int = 3) -> str:
    """Fetch headlines from Google News RSS, optionally filtered by topic."""
    if requests is None:
        return None

    try:
        if topic:
            encoded = urllib.parse.quote(topic)
            url = f'https://news.google.com/rss/search?q={encoded}&hl=en-US&gl=US&ceid=US:en'
        else:
            url = 'https://news.google.com/rss?hl=en-US&gl=US&ceid=US:en'

        resp = requests.get(url, timeout=7)
        resp.raise_for_status()

        import xml.etree.ElementTree as ET
        root = ET.fromstring(resp.content)

        headlines = []
        for i, item in enumerate(root.findall('.//item')[:limit], 1):
            title = item.findtext('title', 'Untitled')
            source = item.findtext('source')
            if source:
                headlines.append(f'{i}. {title} from {source}.')
            else:
                headlines.append(f'{i}. {title}.')

        return ' '.join(headlines) if headlines else None
    except Exception:
        return None


def _fetch_headlines_fallback(topic: str = None, limit: int = 3) -> str:
    """Fallback: fetch from BBC News RSS (no API key required)."""
    if requests is None:
        return None

    try:
        url = 'https://feeds.bbci.co.uk/news/rss.xml'
        resp = requests.get(url, timeout=5)
        resp.raise_for_status()

        try:
            import xml.etree.ElementTree as ET
            root = ET.fromstring(resp.content)

            headlines = []
            for i, item in enumerate(root.findall('.//item')[:limit], 1):
                title_elem = item.find('title')
                if title_elem is not None and title_elem.text:
                    headlines.append(f'{i}. {title_elem.text}.')

            return ' '.join(headlines) if headlines else None
        except Exception:
            return None
    except Exception:
        return None


def get_news(topic: str = None) -> str:
    """Fetch and return headlines as a string suitable for voice output.

    Tries GNews API first, falls back to BBC RSS, then opens Google News in browser as final fallback.
    """
    # Try to fetch headlines from GNews API
    headlines = _fetch_headlines_from_api(topic, limit=3)
    if headlines:
        prefix = f'Here are the top headlines about {topic}: ' if topic else 'Here are the top headlines: '
        return prefix + headlines

    # Fallback to Google News RSS if the API path fails
    headlines = _fetch_google_news_rss(topic, limit=3)
    if headlines:
        prefix = f'Here are the Google News headlines about {topic}: ' if topic else 'Here are the top Google News headlines: '
        return prefix + headlines

    # Fallback to BBC RSS
    headlines = _fetch_headlines_fallback(topic, limit=3)
    if headlines:
        prefix = f'Here are the BBC headlines about {topic}: ' if topic else 'Here are the BBC headlines: '
        return prefix + headlines

    # Final fallback: open Google News in browser
    if topic:
        webbrowser.open(f'https://news.google.com/search?q={urllib.parse.quote(topic)}')
        return f'Opened Google News for {topic}.'

    webbrowser.open('https://news.google.com')
    return 'Opened Google News.'
