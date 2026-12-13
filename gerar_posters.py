import csv
import json
import os
import time
import urllib.request
import urllib.error

API_KEY = os.environ["TMDB_API_KEY"]
CSV_PATH = "filmes.csv"
POSTERS_PATH = "posters.json"
IMAGE_BASE = "https://image.tmdb.org/t/p/w200"


def carregar_posters_existentes() -> dict:
    if os.path.exists(POSTERS_PATH):
        with open(POSTERS_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def buscar_poster_tmdb(imdb_id: str) -> str | None:
    url = (
        f"https://api.themoviedb.org/3/find/{imdb_id}"
        f"?api_key={API_KEY}&external_source=imdb_id&language=pt-BR"
    )
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.URLError:
        return None

    for key in ("movie_results", "tv_results"):
        items = data.get(key) or []
        if items and items[0].get("poster_path"):
            return f"{IMAGE_BASE}{items[0]['poster_path']}"
    return None


def main():
    posters = carregar_posters_existentes()
    novos = 0

    with open(CSV_PATH, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            const = (row.get("Const") or "").strip()
            if not const or const in posters:
                continue

            url_poster = buscar_poster_tmdb(const)
            posters[const] = url_poster or ""
            novos += 1
            time.sleep(0.05)  # Respeita o limite de pedidos por segundo

    with open(POSTERS_PATH, "w", encoding="utf-8") as f:
        json.dump(posters, f, ensure_ascii=False, indent=2)

    print(f"Concluído: {novos} novos filmes consultados. Total em cache: {len(posters)}.")


if __name__ == "__main__":
    main()
