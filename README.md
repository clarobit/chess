# Chess.com Game Viewer

Chess.com에서 최근 게임 PGN을 가져오고, Pygame 화면에서 수순을 넘겨 보면서 Stockfish 분석을 확인하는 프로젝트입니다.

## 1. Chess.com 유저네임 설정

프로그램은 `CHESS_COM_USERNAME` 환경변수에서 Chess.com 유저네임을 읽습니다.

매번 직접 입력하지 않으려면 `~/.bashrc`에 alias를 추가합니다.

```bash
alias set_chess_user='export CHESS_COM_USERNAME=여기에_체스닷컴_유저네임'
```

예시:

```bash
alias set_chess_user='export CHESS_COM_USERNAME=llaayy54'
```

저장한 뒤 터미널을 새로 열거나 아래 명령으로 설정을 다시 불러옵니다.

```bash
source ~/.bashrc
```

그리고 프로젝트를 실행하기 전에 alias를 한 번 실행합니다.

```bash
set_chess_user
```

환경변수가 제대로 들어갔는지 확인하려면 다음 명령을 사용합니다.

```bash
echo $CHESS_COM_USERNAME
```

## 2. 최근 게임 불러오기

`get_recent_game.py`는 Chess.com API에서 설정된 유저의 가장 최근 게임을 가져옵니다.

```bash
python3 get_recent_game.py
```

가져온 PGN은 아래 위치에 저장됩니다.

```text
game/latest_game.pgn
```

이미 같은 파일이 있으면 최신 게임 내용으로 덮어씁니다.

## 3. 게임 재생하기

`view_game.py`를 실행하면 최근 게임을 불러온 뒤, Pygame 화면에서 실제 게임을 재생할 수 있습니다.

```bash
python3 view_game.py
```

조작 방법:

- 오른쪽 방향키: 다음 수
- 왼쪽 방향키: 이전 수
- ESC: 종료

화면에는 체스판, 마지막 수 하이라이트, Stockfish 평가바, 추천수가 함께 표시됩니다.
