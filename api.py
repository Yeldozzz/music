import requests


def search_music(query: str, limit: int = 5):
    url = "https://itunes.apple.com/search"
    params = {
        "term": query,
        "media": "music",
        "entity": "song",
        "limit": limit
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        results = []
        for item in data.get("results", []):
            track_name = item.get("trackName", "Не указано")
            artist_name = item.get("artistName", "Не указано")
            album_name = item.get("collectionName", "Не указано")
            release_date = item.get("releaseDate", "Не указано")
            preview_url = item.get("previewUrl", "")

            if release_date != "Не указано" and len(release_date) >= 4:
                release_date = release_date[:4]

            results.append({
                "track": track_name,
                "artist": artist_name,
                "album": album_name,
                "year": release_date,
                "preview": preview_url
            })

        return results

    except requests.RequestException as e:
        print("Ошибка API:", e)
        return None