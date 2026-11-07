# analyze_engine.py에서 분석한 결과(평가치, 추천수)를 화면에 출력

import math
import sys

import chess
import chess.pgn
import pygame

from get_recent_game import fetch_latest_game
from analyze_engine import StockfishAnalyzer

PGN_PATH = "game/latest_game.pgn"
KOREAN_FONT_PATH = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"

BOARD_SIZE = 640
SQUARE_SIZE = BOARD_SIZE // 8
EVAL_BAR_WIDTH = 50
INFO_HEIGHT = 160
INFO_PADDING = 12

BOARD_X = EVAL_BAR_WIDTH
BOARD_Y = 0

WIDTH = BOARD_SIZE + EVAL_BAR_WIDTH
HEIGHT = BOARD_SIZE + INFO_HEIGHT

LIGHT = (240, 217, 181)
DARK = (181, 136, 99)
HIGHLIGHT = (246, 246, 105)
TEXT = (20, 20, 20)
ARROW = (50, 120, 255)

PIECES = {
    "P": "♙",
    "N": "♘",
    "B": "♗",
    "R": "♖",
    "Q": "♕",
    "K": "♔",
    "p": "♟",
    "n": "♞",
    "b": "♝",
    "r": "♜",
    "q": "♛",
    "k": "♚",
}


def load_game():
    with open(PGN_PATH, encoding="utf-8") as f:
        game = chess.pgn.read_game(f)

    if game is None:
        raise ValueError("PGN 파일을 읽지 못했습니다.")

    return game, list(game.mainline_moves())


def make_board_at_move(moves, index):
    board = chess.Board()

    for move in moves[:index]:
        board.push(move)

    return board


def draw_eval_bar(screen, eval_value, info_font):
    eval_value = max(min(eval_value, 1000), -1000)

    ratio = (eval_value + 1000) / 2000

    white_height = int(BOARD_SIZE * ratio)

    pygame.draw.rect(
        screen,
        (30, 30, 30),
        pygame.Rect(0, 0, EVAL_BAR_WIDTH, BOARD_SIZE),
    )

    pygame.draw.rect(
        screen,
        (240, 240, 240),
        pygame.Rect(
            0,
            BOARD_SIZE - white_height,
            EVAL_BAR_WIDTH,
            white_height,
        ),
    )

    pygame.draw.line(
        screen,
        (120, 120, 120),
        (0, BOARD_SIZE // 2),
        (EVAL_BAR_WIDTH, BOARD_SIZE // 2),
        2,
    )

    label = f"{eval_value / 100:.1f}"

    color = (
        (255, 255, 255)
        if eval_value < 0
        else (0, 0, 0)
    )

    text = info_font.render(
        label,
        True,
        color,
    )

    screen.blit(
        text,
        text.get_rect(
            center=(EVAL_BAR_WIDTH // 2, BOARD_SIZE // 2),
        ),
    )


def square_center(square):
    file = chess.square_file(square)

    rank = 7 - chess.square_rank(square)

    return (
        BOARD_X + file * SQUARE_SIZE + SQUARE_SIZE // 2,
        BOARD_Y + rank * SQUARE_SIZE + SQUARE_SIZE // 2,
    )


def draw_arrow(screen, start, end):
    pygame.draw.line(
        screen,
        ARROW,
        start,
        end,
        8,
    )

    angle = math.atan2(
        end[1] - start[1],
        end[0] - start[0],
    )

    arrow_len = 24
    arrow_angle = math.pi / 7

    p1 = (
        end[0] - arrow_len * math.cos(angle - arrow_angle),
        end[1] - arrow_len * math.sin(angle - arrow_angle),
    )

    p2 = (
        end[0] - arrow_len * math.cos(angle + arrow_angle),
        end[1] - arrow_len * math.sin(angle + arrow_angle),
    )

    pygame.draw.polygon(
        screen,
        ARROW,
        [end, p1, p2],
    )


def draw_bestmove_arrow(screen, best_move):
    if best_move is None:
        return

    start = square_center(best_move.from_square)

    end = square_center(best_move.to_square)

    draw_arrow(
        screen,
        start,
        end,
    )


def draw_board(screen, board, piece_font, last_move=None):
    for rank in range(8):
        for file in range(8):
            square = chess.square(file, 7 - rank)

            color = (
                LIGHT
                if (rank + file) % 2 == 0
                else DARK
            )

            if last_move and square in (
                last_move.from_square,
                last_move.to_square,
            ):
                color = HIGHLIGHT

            rect = pygame.Rect(
                BOARD_X + file * SQUARE_SIZE,
                BOARD_Y + rank * SQUARE_SIZE,
                SQUARE_SIZE,
                SQUARE_SIZE,
            )

            pygame.draw.rect(
                screen,
                color,
                rect,
            )

            piece = board.piece_at(square)

            if piece:
                text = piece_font.render(
                    PIECES[piece.symbol()],
                    True,
                    TEXT,
                )

                screen.blit(
                    text,
                    text.get_rect(center=rect.center),
                )


def draw_wrapped_text(
    screen,
    font,
    text,
    color,
    x,
    y,
    max_width,
    line_height,
    max_lines,
):
    words = text.split()
    lines = []
    current = ""
    overflowed = False

    for word in words:
        candidate = f"{current} {word}".strip()

        if font.size(candidate)[0] <= max_width:
            current = candidate
            continue

        if current:
            lines.append(current)

        current = word

        if len(lines) == max_lines:
            overflowed = True
            break

    if current and len(lines) < max_lines:
        lines.append(current)

    if len(lines) == max_lines and " ".join(words) != " ".join(lines):
        overflowed = True

    for index, line in enumerate(lines):
        if index == max_lines - 1 and overflowed:
            while font.size(line + "...")[0] > max_width and line:
                line = line[:-1]

            line = line.rstrip() + "..."

        screen.blit(
            font.render(line, True, color),
            (x, y + index * line_height),
        )


def draw_info(
    screen,
    info_font,
    game,
    move_index,
    total_moves,
    analysis,
):
    pygame.draw.rect(
        screen,
        (230, 230, 230),
        pygame.Rect(
            0,
            BOARD_SIZE,
            WIDTH,
            INFO_HEIGHT,
        ),
    )

    white = game.headers.get("White", "White")
    black = game.headers.get("Black", "Black")
    result = game.headers.get("Result", "*")

    best_move = analysis["best_move"]

    best = (
        best_move.uci()
        if best_move
        else "-"
    )

    thinking = (
        "분석 중..."
        if analysis["thinking"]
        else "완료"
    )

    lines = [
        f"{white} vs {black}   결과: {result}",
        f"수순: {move_index} / {total_moves}    ← 이전    → 다음    ESC 종료",
        (
            f"평가치: {analysis['eval_text']}  "
            f"추천수: {best}  "
            f"depth: {analysis['depth']}  "
            f"상태: {thinking}"
        ),
    ]

    for i, line in enumerate(lines):
        screen.blit(
            info_font.render(
                line,
                True,
                TEXT,
            ),
            (
                15,
                BOARD_SIZE + 10 + i * 32,
            ),
        )

    draw_wrapped_text(
        screen,
        info_font,
        f"해설: {analysis['explanation']}",
        TEXT,
        INFO_PADDING,
        BOARD_SIZE + 103,
        WIDTH - INFO_PADDING * 2,
        28,
        2,
    )


def main():
    fetch_latest_game() # 최근 게임 불러오기
    
    game, moves = load_game()

    analyzer = StockfishAnalyzer()

    pygame.init()

    screen = pygame.display.set_mode(
        (WIDTH, HEIGHT),
    )

    pygame.display.set_caption(
        "체스닷컴 최근 경기 + 실시간 Stockfish 분석",
    )

    piece_font = pygame.font.SysFont(
        "DejaVu Sans",
        58,
    )

    info_font = pygame.font.Font(
        KOREAN_FONT_PATH,
        22,
    )

    move_index = 0

    last_requested_index = None

    clock = pygame.time.Clock()

    try:
        while True:
            board = make_board_at_move(
                moves,
                move_index,
            )

            last_move = (
                moves[move_index - 1]
                if move_index > 0
                else None
            )

            if move_index != last_requested_index:
                analyzer.request_analysis(board)

                last_requested_index = move_index

            analysis = analyzer.get_latest_result()

            screen.fill((255, 255, 255))

            draw_eval_bar(
                screen,
                analysis["eval_value"],
                info_font,
            )

            draw_board(
                screen,
                board,
                piece_font,
                last_move,
            )

            if analysis["fen"] == board.fen():
                draw_bestmove_arrow(
                    screen,
                    analysis["best_move"],
                )

            draw_info(
                screen,
                info_font,
                game,
                move_index,
                len(moves),
                analysis,
            )

            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return

                    if event.key == pygame.K_RIGHT:
                        move_index = min(
                            move_index + 1,
                            len(moves),
                        )

                    if event.key == pygame.K_LEFT:
                        move_index = max(
                            move_index - 1,
                            0,
                        )

            clock.tick(60)

    finally:
        analyzer.close()

        pygame.quit()

        sys.exit()


if __name__ == "__main__":
    main()
