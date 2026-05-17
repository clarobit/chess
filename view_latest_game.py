import sys

import chess
import chess.pgn
import pygame

PGN_PATH = "game/latest_game.pgn"

BOARD_SIZE = 640
SQUARE_SIZE = BOARD_SIZE // 8
INFO_HEIGHT = 80
WIDTH = BOARD_SIZE
HEIGHT = BOARD_SIZE + INFO_HEIGHT

LIGHT = (240, 217, 181)
DARK = (181, 136, 99)
HIGHLIGHT = (246, 246, 105)
TEXT = (20, 20, 20)

# 설치한 한글 폰트 경로
KOREAN_FONT_PATH = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"

PIECES = {
    "P": "♙", "N": "♘", "B": "♗", "R": "♖", "Q": "♕", "K": "♔",
    "p": "♟", "n": "♞", "b": "♝", "r": "♜", "q": "♛", "k": "♚",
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


def draw_board(screen, board, piece_font, last_move=None):
    for rank in range(8):
        for file in range(8):
            square = chess.square(file, 7 - rank)

            color = LIGHT if (rank + file) % 2 == 0 else DARK

            if last_move and square in (last_move.from_square, last_move.to_square):
                color = HIGHLIGHT

            rect = pygame.Rect(
                file * SQUARE_SIZE,
                rank * SQUARE_SIZE,
                SQUARE_SIZE,
                SQUARE_SIZE,
            )

            pygame.draw.rect(screen, color, rect)

            piece = board.piece_at(square)

            if piece:
                text = piece_font.render(
                    PIECES[piece.symbol()],
                    True,
                    TEXT,
                )

                text_rect = text.get_rect(center=rect.center)
                screen.blit(text, text_rect)


def draw_info(screen, info_font, game, move_index, total_moves):
    pygame.draw.rect(
        screen,
        (230, 230, 230),
        pygame.Rect(0, BOARD_SIZE, WIDTH, INFO_HEIGHT),
    )

    white = game.headers.get("White", "White")
    black = game.headers.get("Black", "Black")
    result = game.headers.get("Result", "*")

    info = f"{white} vs {black}   결과: {result}"

    move_text = (
        f"수순: {move_index} / {total_moves}    "
        "← 이전    → 다음    ESC 종료"
    )

    screen.blit(info_font.render(info, True, TEXT), (15, BOARD_SIZE + 12))
    screen.blit(info_font.render(move_text, True, TEXT), (15, BOARD_SIZE + 42))


def main():
    game, moves = load_game()

    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))

    pygame.display.set_caption("체스닷컴 최근 경기 뷰어")

    piece_font = pygame.font.SysFont("DejaVu Sans", 58)

    info_font = pygame.font.Font(
        KOREAN_FONT_PATH,
        22,
    )

    move_index = 0

    clock = pygame.time.Clock()

    while True:
        board = make_board_at_move(moves, move_index)

        last_move = None

        if move_index > 0:
            last_move = moves[move_index - 1]

        screen.fill((255, 255, 255))

        draw_board(
            screen,
            board,
            piece_font,
            last_move,
        )

        draw_info(
            screen,
            info_font,
            game,
            move_index,
            len(moves),
        )

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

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

        clock.tick(30)


if __name__ == "__main__":
    main()