import tictactoe as ttt
import random
import copy

class Agent:
    def __init__(self, alpha=0.5, epsilon=0.1):
        self.q = dict()
        self.alpha = alpha
        self.epsilon = epsilon

    def update(self, old_state, action, new_state, reward):
        old = self.get_q_value(old_state, action)
        best_future = self.best_future_reward(new_state)
        self.update_q_value(old_state, action, old, reward, best_future)

    def get_q_key(self, state, action):
        # state is a list-of-lists board; action is (i, j)
        return str(state) + "$" + str(action)

    def get_q_value(self, state, action):
        key = self.get_q_key(state, action)
        return self.q.get(key, 0)

    def update_q_value(self, state, action, old_q, reward, future_rewards):
        new_value_estimate = reward + future_rewards
        key = self.get_q_key(state, action)
        self.q[key] = old_q + self.alpha * (new_value_estimate - old_q)

    def best_future_reward(self, state):
        actions = list(ttt.actions(state))
        if not actions:
            return 0
        q_values = [self.get_q_value(state, action) for action in actions]
        return max(q_values)

    def choose_action(self, state, epsilon=True):
        actions = list(ttt.actions(state))
        if not actions:
            return None

        # Explore
        if epsilon and random.random() <= self.epsilon:
            return random.choice(actions)

        # Exploit
        sort_key = lambda action: self.get_q_value(state, action)
        return max(actions, key=sort_key)

        

def train(n):
    """
    Train an AI by playing `n` games of Tic-Tac-Toe against itself.
    Returns the trained Agent.
    """

    agent = Agent()

    for i in range(n):

        if (i % 1000) == 999:
            print(f"Playing training game {i + 1}")

        board = ttt.initial_state()

        # Track last (state, action) for each player symbol
        last = {
            ttt.X: {"state": None, "action": None},
            ttt.O: {"state": None, "action": None},
        }

        # Play one game
        while not ttt.terminal(board):

            current_player = ttt.player(board)

            # Copy current state for Q-learning key stability
            # (deepcopy is safe; board is a list-of-lists)
            state = copy.deepcopy(board)

            # Choose action (with exploration during training)
            action = agent.choose_action(state, epsilon=True)
            if action is None:
                # No actions (should only happen if terminal, but just in case)
                break

            # If this player has a previous move, update it with reward 0
            if last[current_player]["state"] is not None:
                agent.update(
                    last[current_player]["state"],
                    last[current_player]["action"],
                    state,   # new_state before the current move
                    0        # no immediate reward
                )

            # Save this move as the last move for this player
            last[current_player]["state"] = state
            last[current_player]["action"] = action

            # Apply move to get new board
            board = ttt.result(board, action)

        # Game is over; assign final rewards
        winner = ttt.winner(board)

        if winner is None:
            # Tie: both get 0 reward for last move
            for p in (ttt.X, ttt.O):
                if last[p]["state"] is not None:
                    agent.update(
                        last[p]["state"],
                        last[p]["action"],
                        board,
                        0
                    )
        else:
            # Winner gets +1, loser gets -1
            loser = ttt.O if winner == ttt.X else ttt.X

            if last[winner]["state"] is not None:
                agent.update(
                    last[winner]["state"],
                    last[winner]["action"],
                    board,
                    1
                )
            if last[loser]["state"] is not None:
                agent.update(
                    last[loser]["state"],
                    last[loser]["action"],
                    board,
                    -1
                )

    print("Done training")
    return agent
