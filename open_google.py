"""Google opener and searcher - opens Google and searches for queries"""
import webbrowser
import urllib.parse


def open_google(search_query=None):
    """
    Open Google in default browser.
    If search_query provided, search for it on Google.
    """
    try:
        if search_query:
            # URL encode the search query
            encoded_query = urllib.parse.quote(search_query)
            url = f"https://www.google.com/search?q={encoded_query}"
            webbrowser.open(url)
            return f"Searching Google for: {search_query}"
        else:
            webbrowser.open("https://www.google.com")
            return "Opening Google"
    except Exception as e:
        return f"Error opening Google: {e}"


def google_search(query):
    """Search Google for specific content"""
    return open_google(query)
