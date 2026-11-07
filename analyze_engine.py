# 엔진 분석 후 평가치랑 추천수 출력

import threading
import time

import chess
import chess.engine

STOCKFISH_PATH = "/usr/games/stockfish"

THREADS = 8
HASH = 1024
DEPTH = 28

PIECE_NAMES = {
    chess.PAWN: "폰",
    chess.KNIGHT: "나이트",
    chess.BISHOP: "비숍",
    chess.ROOK: "룩",
    chess.QUEEN: "퀸",
    chess.KING: "킹",
}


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
            "explanation": "포지션을 분석하면 추천수의 이유가 여기에 표시됩니다.",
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

    def _explain_best_move(self, board: chess.Board, move, eval_value):
        if move is None:
            return "아직 추천수가 없습니다. 분석이 끝날 때까지 잠시 기다려 주세요."

        piece = board.piece_at(move.from_square)

        if piece is None:
            return "추천수를 해석하지 못했습니다."

        reasons = []

        try:
            san = board.san(move)
        except Exception:
            san = move.uci()

        moving_piece = PIECE_NAMES.get(piece.piece_type, "기물")

        if board.is_capture(move):
            captured_piece = board.piece_at(move.to_square)

            if captured_piece is None and board.is_en_passant(move):
                captured_piece = chess.Piece(chess.PAWN, not piece.color)

            captured_name = (
                PIECE_NAMES.get(captured_piece.piece_type, "기물")
                if captured_piece
                else "기물"
            )
            reasons.append(f"상대 {captured_name}을 잡습니다")

        if board.gives_check(move):
            reasons.append("상대 킹에 체크를 걸어 주도권을 잡습니다")

        if board.is_castling(move):
            reasons.append("캐슬링으로 왕을 안전하게 두고 룩을 연결합니다")

        if move.promotion:
            promoted = PIECE_NAMES.get(move.promotion, "기물")
            reasons.append(f"{promoted}으로 승격해 결정적인 전력을 만듭니다")

        from_rank = chess.square_rank(move.from_square)
        to_file = chess.square_file(move.to_square)
        to_rank = chess.square_rank(move.to_square)

        if (
            piece.piece_type in (chess.KNIGHT, chess.BISHOP)
            and from_rank in (0, 7)
        ):
            reasons.append(f"{moving_piece}을 전개해 다음 공격과 수비에 참여시킵니다")

        if piece.piece_type == chess.PAWN and to_file in (3, 4) and to_rank in (3, 4):
            reasons.append("중앙 칸을 차지해 공간을 넓힙니다")

        next_board = board.copy()
        next_board.push(move)

        if next_board.is_checkmate():
            reasons = ["체크메이트로 바로 게임을 끝냅니다"]
        elif not reasons:
            if eval_value >= 200:
                reasons.append("유리한 평가를 유지하면서 상대 반격을 줄입니다")
            elif eval_value <= -200:
                reasons.append("불리한 포지션에서 피해를 줄이고 버틸 기회를 만듭니다")
            else:
                reasons.append("균형을 유지하면서 기물 활동성을 개선합니다")

        return f"{san}: " + ", ".join(reasons[:2]) + "."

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
                        explanation = self._explain_best_move(
                            board,
                            best_move,
                            eval_value,
                        )

                        with self.lock:
                            if self.requested_fen == fen:
                                self.latest_result = {
                                    "eval_text": eval_text,
                                    "eval_value": eval_value,
                                    "best_move": best_move,
                                    "explanation": explanation,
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
                        "explanation": "Stockfish 분석 중 오류가 발생했습니다.",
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
