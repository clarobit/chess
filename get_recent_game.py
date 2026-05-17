import os
import requests

USERNAME = "llaayy54"
SAVE_PATH = "game/latest_game.pgn"


def fetch_latest_game():
    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    archives_url = f"https://api.chess.com/pub/player/{USERNAME}/games/archives"

    res = requests.get(archives_url, headers=headers)
    res.raise_for_status()

    archives = res.json()["archives"]

    if not archives:
        raise ValueError("가져올 게임 기록이 없습니다.")

    latest_archive = archives[-1]

    games_res = requests.get(latest_archive, headers=headers)
    games_res.raise_for_status()

    games = games_res.json()["games"]

    if not games:
        raise ValueError("최근 월에 게임이 없습니다.")

    latest_game = games[-1]
    pgn = latest_game["pgn"]

    os.makedirs("game", exist_ok=True)

    with open(SAVE_PATH, "w", encoding="utf-8") as f:
        f.write(pgn)

    print("최근 게임 저장 완료:", SAVE_PATH)

    return SAVE_PATH


if __name__ == "__main__":
    fetch_latest_game()