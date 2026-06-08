import requests


def get_random_joke() -> str:
    """Fetch a random joke from icanhazdadjoke.com."""
    headers = {'Accept': 'application/json'}
    try:
        response = requests.get('https://icanhazdadjoke.com/', headers=headers, timeout=7)
        response.raise_for_status()
        data = response.json()
        return data.get('joke', 'I could not fetch a joke right now.')
    except Exception:
        return 'I could not fetch a joke at the moment. Please try again later.'
