import requests


def search_music(query: str, limit: int = 20):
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
            release_date = item.get("releaseDate", "Не указано")

            if release_date != "Не указано" and len(release_date) >= 4:
                release_date = release_date[:4]

            results.append({
                "track": item.get("trackName", "Не указано"),
                "artist": item.get("artistName", "Не указано"),
                "album": item.get("collectionName", "Не указано"),
                "year": release_date,
                "preview": item.get("previewUrl", ""),
                "image": item.get("artworkUrl100", "")
            })

        return results

    except requests.RequestException as e:
        print("Ошибка API:", e)
        return None