"""Medium-difficulty AI logic for Tic-Tac-To."""

import random

from .game_logic import WINNING_COMBINATIONS, is_valid_board

POSITION_WEIGHTS = (2, 1, 2, 1, 3, 1, 2, 1, 2)


def choose_basic_move(board):
    """Choose a basic legal move for compatibility with existing Phase 4 code."""
    if not is_valid_board(board) or _has_winner(board) or _is_full(board):
        return None
    preferred_positions = (4, 0, 2, 6, 8, 1, 3, 5, 7)
    return next(
        (index for index in preferred_positions if board[index] == ""),
        None,
    )


def choose_medium_move(board, rng=None):
    """Choose an intelligent but beatable move for Player O."""
    if not is_valid_board(board) or _has_winner(board) or _is_full(board):
        return None

    immediate_win = _find_tactical_move(board, "O")
    if immediate_win is not None:
        return immediate_win

    block = _find_tactical_move(board, "X")
    if block is not None:
        return block

    available = [index for index, mark in enumerate(board) if mark == ""]
    if not available:
        return None

    rng = rng or random
    center = 4
    if center in available and rng.random() < 0.82:
        return center

    ranked_moves = []
    for index in available:
        candidate = list(board)
        candidate[index] = "O"
        score = _minimax(candidate, False, 4)
        score += POSITION_WEIGHTS[index] * 2
        ranked_moves.append((score, index))

    ranked_moves.sort(key=lambda item: (-item[0], item[1]))
    best_score = ranked_moves[0][0]
    reasonable = [
        item
        for item in ranked_moves
        if best_score - item[0] <= 4
    ]
    if len(reasonable) > 1 and rng.random() < 0.24:
        return rng.choice(reasonable)[1]
    return ranked_moves[0][1]


def choose_ai_status_message(rng=None):
    """Return an occasional personality message for the AI."""
    rng = rng or random
    messages = (
        "Analyzing...",
        "Interesting move!",
        "Your move was predictable.",
        "Calculating a response...",
    )
    return rng.choice(messages)


def _find_tactical_move(board, player):
    for index, mark in enumerate(board):
        if mark != "":
            continue
        candidate = list(board)
        candidate[index] = player
        if _winner_for(candidate) == player:
            return index
    return None


def _minimax(board, maximizing, depth):
    winner = _winner_for(board)
    if winner == "O":
        return 100 + depth
    if winner == "X":
        return -100 - depth
    if _is_full(board) or depth == 0:
        return _evaluate_position(board)

    available = [index for index, mark in enumerate(board) if mark == ""]
    if maximizing:
        best = -10_000
        for index in available:
            candidate = list(board)
            candidate[index] = "O"
            best = max(best, _minimax(candidate, False, depth - 1))
        return best

    best = 10_000
    for index in available:
        candidate = list(board)
        candidate[index] = "X"
        best = min(best, _minimax(candidate, True, depth - 1))
    return best


def _evaluate_position(board):
    score = 0
    for line in WINNING_COMBINATIONS:
        marks = [board[index] for index in line]
        if "X" not in marks:
            score += marks.count("O") ** 2
        if "O" not in marks:
            score -= marks.count("X") ** 2
    return score


def _winner_for(board):
    for a, b, c in WINNING_COMBINATIONS:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a]
    return None


def _has_winner(board):
    return _winner_for(board) is not None


def _is_full(board):
    return all(mark != "" for mark in board)

