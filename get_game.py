import os
import requests

USERNAME = "USERNAME"  # 여기에 체스닷컴 사용자 이름을 입력하세요
YEAR = 2026
MONTH = 4

url = f"https://api.chess.com/pub/player/{USERNAME}/games/{YEAR}/{MONTH:02d}/pgn"

headers = {
    "User-Agent": "Mozilla/5.0"
}

res = requests.get(url, headers=headers)

if res.status_code != 200:
    print("가져오기 실패:", res.status_code)
    exit()

# games/2026/04 폴더 생성
folder = f"games/{YEAR}/{MONTH:02d}"
os.makedirs(folder, exist_ok=True)

# 파일 저장
filename = f"{folder}/{USERNAME}.pgn"

with open(filename, "w", encoding="utf-8") as f:
    f.write(res.text)

print("저장 완료:", filename)