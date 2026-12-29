"""Pure game-rule helpers for Tic-Tac-To."""


WINNING_COMBINATIONS = (
    (0, 1, 2),
    (3, 4, 5),
    (6, 7, 8),
    (0, 3, 6),
    (1, 4, 7),
    (2, 5, 8),
    (0, 4, 8),
    (2, 4, 6),
)


def get_winning_cells(board):
    for a, b, c in WINNING_COMBINATIONS:
        if board[a] and board[a] == board[b] == board[c]:
            return a, b, c
    return ()


def get_winner(board):
    winning_cells = get_winning_cells(board)
    return board[winning_cells[0]] if winning_cells else None


def is_draw(board):
    return "" not in board


def is_valid_board(board):
    return (
        isinstance(board, (list, tuple))
        and len(board) == 9
        and all(mark in ("", "X", "O") for mark in board)
    )
