from urllib.parse import quote, urlsplit

import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json",
}


def _fetch_json(api_url: str) -> dict:
    """Fetch JSON from AzuraCast API with browser headers and SSL fallback."""
    try:
        response = requests.get(api_url, headers=_HEADERS, timeout=5)
    except requests.exceptions.SSLError:
        response = requests.get(api_url, headers=_HEADERS, verify=False, timeout=5)
    response.raise_for_status()
    return response.json()


def get_raxxla_track_info(stream_url: str) -> str:
    """Fetch the current track from the stream's AzuraCast now-playing API."""
    stream = urlsplit(stream_url)
    path_parts = stream.path.strip("/").split("/")
    if len(path_parts) < 3 or path_parts[0] != "listen":
        return ""

    shortcode = quote(path_parts[1], safe="")
    api_url = f"{stream.scheme}://{stream.netloc}/api/nowplaying/{shortcode}"
    data = _fetch_json(api_url)

    song = (data.get("now_playing") or {}).get("song") or {}
    artist = (song.get("artist") or "").strip()
    title = (song.get("title") or "").strip()
    if artist and title:
        return f"{artist} - {title}"
    return title or artist
