import time
import chess
import chess.engine

for d in range(17, 31):
    board = chess.Board()

    engine = chess.engine.SimpleEngine.popen_uci("/usr/games/stockfish")

    engine.configure({
        "Threads": 8,
        "Hash": 1024
    })

    start = time.time()
    info = engine.analyse(board, chess.engine.Limit(depth=d))
    print(d, round(time.time() - start, 2), "초", info["score"])

    engine.quit()