
import chess
import time

PIECE_VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 20000
}

TIME_LIMIT = 0.65


def evaluate_board(board):

    if board.is_checkmate():
        return -100000 if board.turn == chess.WHITE else 100000

    if board.is_game_over():
        return 0

    score = 0

    for square, piece in board.piece_map().items():

        value = PIECE_VALUES[piece.piece_type]

        file_distance = abs(3.5 - chess.square_file(square))
        rank_distance = abs(3.5 - chess.square_rank(square))

        centre_bonus = int(10 * (7 - file_distance - rank_distance))

        pawn_bonus = 0

        if piece.piece_type == chess.PAWN:
            if piece.color == chess.WHITE:
                pawn_bonus = chess.square_rank(square) * 3
            else:
                pawn_bonus = (7 - chess.square_rank(square)) * 3

        total_value = value + centre_bonus + pawn_bonus

        if piece.color == chess.WHITE:
            score += total_value
        else:
            score -= total_value

    return score


def minimax(board, depth, alpha, beta, maximizing_player, deadline):

    if time.monotonic() >= deadline:
        raise TimeoutError

    if depth == 0 or board.is_game_over():
        return evaluate_board(board)

    legal_moves = list(board.legal_moves)

    def move_score(move):

        score = 0

        if board.is_capture(move):

            victim = board.piece_type_at(move.to_square)

            if board.is_en_passant(move):
                victim = chess.PAWN

            attacker = board.piece_type_at(move.from_square)

            score += 10 * PIECE_VALUES.get(victim, 0)
            score -= PIECE_VALUES.get(attacker, 0)

        if move.promotion:
            score += PIECE_VALUES[move.promotion]

        return score

    legal_moves.sort(key=move_score, reverse=True)

    if maximizing_player:

        max_eval = -float("inf")

        for move in legal_moves:

            if time.monotonic() >= deadline:
                raise TimeoutError

            board.push(move)

            try:
                evaluation = minimax(
                    board, depth - 1, alpha, beta, False, deadline
                )
            finally:
                board.pop()

            max_eval = max(max_eval, evaluation)
            alpha = max(alpha, evaluation)

            if beta <= alpha:
                break

        return max_eval

    else:

        min_eval = float("inf")

        for move in legal_moves:

            if time.monotonic() >= deadline:
                raise TimeoutError

            board.push(move)

            try:
                evaluation = minimax(
                    board, depth - 1, alpha, beta, True, deadline
                )
            finally:
                board.pop()

            min_eval = min(min_eval, evaluation)
            beta = min(beta, evaluation)

            if beta <= alpha:
                break

        return min_eval


def find_best_move(board, depth=3, time_limit=TIME_LIMIT):

    if board.is_game_over():
        return None

    legal_moves = list(board.legal_moves)

    if not legal_moves:
        return None

    best_move = legal_moves[0]
    deadline = time.monotonic() + time_limit

    maximizing = board.turn == chess.WHITE

    for current_depth in range(1, depth + 1):

        iteration_best = None

        if time.monotonic() >= deadline:
            break

        try:

            if maximizing:
                best_score = -float("inf")
            else:
                best_score = float("inf")

            for move in legal_moves:

                if time.monotonic() >= deadline:
                    raise TimeoutError

                board.push(move)

                try:
                    score = minimax(
                        board,
                        current_depth - 1,
                        -float("inf"),
                        float("inf"),
                        not maximizing,
                        deadline
                    )
                finally:
                    board.pop()

                if maximizing and score > best_score:
                    best_score = score
                    iteration_best = move

                elif not maximizing and score < best_score:
                    best_score = score
                    iteration_best = move

            if iteration_best is not None:
                best_move = iteration_best

        except TimeoutError:
            break

    return best_move


def get_move(fen: str) -> str:

    board = chess.Board(fen)

    move = find_best_move(board, depth=3)

    if move is None:
        return ""

    return move.uci()
