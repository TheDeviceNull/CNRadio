from urllib.parse import quote, urlsplit

import requests


def get_raxxla_track_info(stream_url: str) -> str:
    """Fetch the current track from the stream's AzuraCast now-playing API."""
    stream = urlsplit(stream_url)
    path_parts = stream.path.strip("/").split("/")
    if len(path_parts) < 3 or path_parts[0] != "listen":
        return ""

    shortcode = quote(path_parts[1], safe="")
    api_url = f"{stream.scheme}://{stream.netloc}/api/nowplaying/{shortcode}"
    response = requests.get(api_url, timeout=5)
    response.raise_for_status()

    song = response.json().get("now_playing", {}).get("song", {})
    artist = song.get("artist", "").strip()
    title = song.get("title", "").strip()
    if artist and title:
        return f"{artist} - {title}"
    return title or artist
