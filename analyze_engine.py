# 엔진 분석 후 평가치랑 추천수 출력

import threading
import time

import chess
import chess.engine

STOCKFISH_PATH = "/usr/games/stockfish"

THREADS = 8
HASH = 1024
DEPTH = 28


class StockfishAnalyzer:
    def __init__(self):
        self.engine = chess.engine.SimpleEngine.popen_uci(STOCKFISH_PATH)

        self.engine.configure(
            {
                "Threads": THREADS,
                "Hash": HASH,
            }
        )

        self.lock = threading.Lock()
        self.requested_fen = None
        self.current_fen = None
        self.running = True

        self.latest_result = {
            "eval_text": "분석 대기",
            "eval_value": 0,
            "best_move": None,
            "fen": None,
            "depth": 0,
            "thinking": False,
        }

        self.worker = threading.Thread(
            target=self._worker_loop,
            daemon=True,
        )
        self.worker.start()

    def request_analysis(self, board: chess.Board):
        with self.lock:
            fen = board.fen()

            if fen == self.requested_fen:
                return

            self.requested_fen = fen
            self.latest_result["thinking"] = True
            self.latest_result["depth"] = 0
            self.latest_result["fen"] = fen

    def get_latest_result(self):
        with self.lock:
            return self.latest_result.copy()

    def _score_to_result(self, score):
        score = score.white()

        if score.is_mate():
            mate = score.mate()
            eval_text = f"메이트 {mate}"
            eval_value = 1000 if mate and mate > 0 else -1000
        else:
            cp = score.score()
            eval_text = f"{cp / 100:.2f}"
            eval_value = cp

        return eval_text, eval_value

    def _worker_loop(self):
        while self.running:
            with self.lock:
                fen = self.requested_fen

            if fen is None:
                time.sleep(0.03)
                continue

            if fen == self.current_fen:
                time.sleep(0.03)
                continue

            self.current_fen = fen
            board = chess.Board(fen)

            try:
                with self.engine.analysis(
                    board,
                    chess.engine.Limit(depth=DEPTH),
                ) as analysis:
                    for info in analysis:
                        if not self.running:
                            return

                        with self.lock:
                            if self.requested_fen != fen:
                                break

                        if "score" not in info:
                            continue

                        eval_text, eval_value = self._score_to_result(
                            info["score"]
                        )

                        pv = info.get("pv", [])
                        best_move = pv[0] if pv else None
                        depth = info.get("depth", 0)

                        with self.lock:
                            if self.requested_fen == fen:
                                self.latest_result = {
                                    "eval_text": eval_text,
                                    "eval_value": eval_value,
                                    "best_move": best_move,
                                    "fen": fen,
                                    "depth": depth,
                                    "thinking": depth < DEPTH,
                                }

            except Exception as e:
                with self.lock:
                    self.latest_result = {
                        "eval_text": f"분석 오류: {e}",
                        "eval_value": 0,
                        "best_move": None,
                        "fen": fen,
                        "depth": 0,
                        "thinking": False,
                    }

            with self.lock:
                if self.requested_fen == fen:
                    self.latest_result["thinking"] = False

    def close(self):
        self.running = False

        try:
            self.engine.quit()
        except Exception:
            pass

        self.worker.join(timeout=1)