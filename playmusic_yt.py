try:
    import pywhatkit as pw
except ImportError:
    pw = None


def play_music_on_youtube(song_name: str) -> str:
    """Play a song on YouTube using pywhatkit."""
    if pw is None:
        return 'YouTube playback is unavailable because pywhatkit is not installed.'
    try:
        pw.playonyt(song_name)
        return f'Opening YouTube to play: {song_name}'
    except Exception as exc:
        return f'Unable to play on YouTube: {exc}'
