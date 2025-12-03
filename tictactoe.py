"""
Tic Tac Toe Player
"""

import math
import copy

X = "X"
O = "O"
EMPTY = None

def initial_state():
    return [[EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY]]


def player(board):
    x_count = 0
    o_count = 0
    for i in range(0, 3):
        for n in range(0, 3):
            if board[i][n] == X:
                x_count += 1
            if board[i][n] == O:
                o_count += 1
    if x_count <= o_count:
        return X
    else:
        return O

def actions(board):
    result = set()
    for i in range(0, 3):
        for n in range(0, 3):
            if board[i][n] == EMPTY:
                result.add((i, n))
    return result


def result(board, action):
    try:
        i, j = action
    except (TypeError, ValueError):
        raise ValueError("Action must be [i, j] or (i, j) format.")
    
    if not isinstance(i, int):
        raise ValueError("Must be a integer.")
    if not isinstance(j, int):
        raise ValueError("Must be a integer.")
    if i < 0 or i > 2 or j < 0 or j > 2:
        raise IndexError("Must Be [0...2]")
    
    if board[i][j] is not EMPTY:
        raise ValueError("Invalid Move, Cell Must Be Empty.")
    
    modified_board = copy.deepcopy(board)
    modified_board[i][j] = player(modified_board)
    return modified_board

def horizontal(board, player):
    for i in range(0, 3):
        if board[i][0] == player and board[i][1] == player and board[i][2] == player:
            return True
    return False

def vertical(board, player):
    for n in range(0, 3):
        if board[0][n] == player and board[1][n] == player and board[2][n] == player:
            return True
    return False

def diagonal(board, player):
    if board[0][0] == player and board[1][1] == player and board[2][2] == player:
        return True
    if board[2][0] == player and board[1][1] == player and board[0][2] == player:
        return True
    return False
    
def winner(board):
    """
    Returns the winner of the game, if there is one.
    """
    if horizontal(board, X):
        return X
    if horizontal(board, O):
        return O
    if vertical(board, X):
        return X
    if vertical(board, O):
        return O
    if diagonal(board, X):
        return X
    if diagonal(board, O):
        return O
    return None


def terminal(board):
    """
    Returns True if game is over, False otherwise.
    """
    if winner(board):
        return True
    for i in range(0, 3):
        for j in range(0, 3):
            if board[i][j] == EMPTY:
                return False
    return True

"""
def utility(board):
    _winner = winner(board)
    if _winner == X:
        return 1
    elif _winner == O:
        return -1
    else:
        return 0

def min_value(board):
    if terminal(board):
        return utility(board)
    v = math.inf
    for a in actions(board):
        v = min(v, max_value(result(board, a)))
        if v == -1:  # alpha beta pruning.
            break
    return v

def max_value(board):
    if terminal(board):
        return utility(board)
    v = -math.inf
    for a in actions(board):
        v = max(v, min_value(result(board, a)))
        if v == 1:  # alpha beta pruning.
            break
    return v

def minimax(board):
    if not terminal(board):
        _player = player(board)
        _actions = actions(board)
        if _player == X:
            best = -math.inf
            solution = None
            for action in _actions:
                modified_board = result(board, action)
                score = min_value(modified_board)
                if score > best:
                    solution = action
                    best = score
            return solution

        elif _player == O:
            best = math.inf
            solution = None
            for action in _actions:
                modified_board = result(board, action)
                score = max_value(modified_board)
                if score < best:
                    solution = action
                    best = score
            return solution
    return None
"""