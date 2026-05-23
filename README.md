# Chess.com Game Viewer

Chess.com에서 최근 게임 PGN을 가져오고, Pygame 화면에서 수순을 넘겨 보면서 Stockfish 분석을 확인하는 프로젝트입니다.

## 1. Chess.com 유저네임 설정

프로그램은 `CHESS_COM_USERNAME` 환경변수에서 Chess.com 유저네임을 읽습니다.

환경변수는 `~/.bashrc`나 `~/.profile`에 일반적으로 추가합니다.

```bash
export CHESS_COM_USERNAME=your_chess_com_username
```

파일을 수정한 뒤에는 터미널을 다시 열거나 아래 명령으로 설정을 불러옵니다.

```bash
source ~/.bashrc
```

환경변수가 제대로 설정되었는지 확인하려면 다음 명령을 사용합니다.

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

## 4. 추가 개발 아이디어

- 추천 수를 보여줄 때 단순히 수만 나열하지 말고, 그 수를 두어야 하는 이유를 함께 설명합니다.
- 예를 들어 공격, 수비, 기물 교환, 폰 구조 개선, 왕 안전 강화 등 구체적인 전략적 이유를 덧붙입니다.
- Stockfish 평가 변화나 대국 상황을 바탕으로 왜 해당 수가 더 좋은지 설명하는 기능을 추가하면 학습에 더 도움이 됩니다.
