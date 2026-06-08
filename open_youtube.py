"""YouTube opener - opens YouTube in default browser or searches for content"""
import webbrowser
import urllib.parse


def open_youtube(search_query=None):
    """
    Open YouTube in default browser.
    If search_query provided, search for it on YouTube.
    """
    try:
        if search_query:
            # URL encode the search query
            encoded_query = urllib.parse.quote(search_query)
            url = f"https://www.youtube.com/results?search_query={encoded_query}"
            webbrowser.open(url)
            return f"Searching YouTube for: {search_query}"
        else:
            webbrowser.open("https://www.youtube.com")
            return "Opening YouTube"
    except Exception as e:
        return f"Error opening YouTube: {e}"


def search_youtube(query):
    """Search YouTube for specific content"""
    return open_youtube(query)
