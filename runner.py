import sys
import time

import tkinter as tk
from tkinter import font
import tictactoe as ttt
from agent import train

WINDOW_WIDTH = 600
WINDOW_HEIGHT = 400

class TicTacToeApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Tic Tac Toe")
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.resizable(False, False)

        # State
        self.user = None          # ttt.X or ttt.O
        self.board = ttt.initial_state()
        self.ai_thinking = False  # like ai_turn flag

        # Fonts (rough equivalents to your pygame fonts)
        self.large_font = font.Font(family="Helvetica", size=24, weight="bold")
        self.medium_font = font.Font(family="Helvetica", size=16)
        self.move_font = font.Font(family="Helvetica", size=32, weight="bold")

        # Top title label
        self.title_label = tk.Label(
            root,
            text="Play Tic-Tac-Toe",
            font=self.large_font
        )
        self.title_label.pack(pady=20)

        # Container frame for screens
        self.container = tk.Frame(root)
        self.container.pack(expand=True, fill="both")

        # Start screen (choose X or O)
        self.start_frame = tk.Frame(self.container)
        self.play_x_button = tk.Button(
            self.start_frame,
            text="Play as X",
            font=self.medium_font,
            width=12,
            command=lambda: self.choose_player(ttt.X),
        )
        self.play_o_button = tk.Button(
            self.start_frame,
            text="Play as O",
            font=self.medium_font,
            width=12,
            command=lambda: self.choose_player(ttt.O),
        )

        # Game screen
        self.game_frame = tk.Frame(self.container)
        self.board_frame = tk.Frame(self.game_frame)
        self.cells = [[None for _ in range(3)] for _ in range(3)]

        # Play again button (shown when game over)
        self.play_again_button = tk.Button(
            self.game_frame,
            text="Play Again",
            font=self.medium_font,
            command=self.reset_game,
        )

        self.create_start_screen()
        self.create_game_screen()

        # Show start screen initially
        self.show_start_screen()

        self.agent = train(120000)
        print(f"\nLearned {len(self.agent.q)} Q-values\n")


    # -------------------------------------------------
    # Screen setups
    # -------------------------------------------------
    def create_start_screen(self):
        self.play_x_button.pack(pady=10)
        self.play_o_button.pack(pady=10)

    def create_game_screen(self):
        self.board_frame.pack(pady=20)

        for i in range(3):
            for j in range(3):
                btn = tk.Button(
                    self.board_frame,
                    text="",
                    font=self.move_font,
                    width=3,
                    height=1,
                    command=lambda i=i, j=j: self.on_cell_click(i, j),
                )
                btn.grid(row=i, column=j, padx=5, pady=5)
                self.cells[i][j] = btn

        self.play_again_button.pack(pady=10)

    def show_start_screen(self):
        self.game_frame.pack_forget()
        self.start_frame.pack(expand=True)

        self.title_label.config(text="Play Tic-Tac-Toe")

    def show_game_screen(self):
        self.start_frame.pack_forget()
        self.game_frame.pack(expand=True)
        self.update_ui()

    # -------------------------------------------------
    # Game logic wiring
    # -------------------------------------------------
    def choose_player(self, player_symbol):
        # Mimic small delay used in pygame (0.2s) but non-blocking
        def _set_player():
            self.user = player_symbol
            self.board = ttt.initial_state()
            self.ai_thinking = False
            self.show_game_screen()
            self.maybe_start_ai_turn()

        self.root.after(200, _set_player)

    def on_cell_click(self, i, j):
        if self.ai_thinking:
            return

        if ttt.terminal(self.board):
            return

        current_player = ttt.player(self.board)
        if current_player != self.user:
            return

        if self.board[i][j] is not ttt.EMPTY:
            return

        # Human move
        self.board = ttt.result(self.board, (i, j))
        self.update_ui()

        # Then AI move (with delay)
        self.maybe_start_ai_turn()

    def maybe_start_ai_turn(self):
        if ttt.terminal(self.board):
            self.update_ui()
            return

        current_player = ttt.player(self.board)
        if self.user is None or current_player == self.user:
            return

        # It's the AI's turn
        if not self.ai_thinking:
            self.ai_thinking = True
            self.update_title()
            # Mimic pygame's 0.5 second delay
            self.root.after(500, self.ai_move)

    def ai_move(self):
        if ttt.terminal(self.board):
            self.ai_thinking = False
            self.update_ui()
            return

        current_player = ttt.player(self.board)
        if current_player == self.user:
            self.ai_thinking = False
            self.update_ui()
            return

        #move = ttt.minimax(self.board)
        move = self.agent.choose_action(self.board, epsilon=False)

        if move is not None:
            self.board = ttt.result(self.board, move)

        self.ai_thinking = False
        self.update_ui()
        # If game continues and for some reason AI should move again,
        # you could call maybe_start_ai_turn() here.
        # For human vs AI, that's not needed.

    def reset_game(self):
        # Mimic minimal delay like pygame againButton
        def _reset():
            self.user = None
            self.board = ttt.initial_state()
            self.ai_thinking = False
            self.show_start_screen()

        self.root.after(200, _reset)

    # -------------------------------------------------
    # UI updates
    # -------------------------------------------------
    def update_ui(self):
        self.update_board_buttons()
        self.update_title()

    def update_board_buttons(self):
        game_over = ttt.terminal(self.board)

        for i in range(3):
            for j in range(3):
                value = self.board[i][j]
                btn = self.cells[i][j]

                btn.config(text=value if value is not None else "")

                # Disable all buttons if game over
                if game_over:
                    btn.config(state="disabled")
                else:
                    # Disable filled cells, enable empty ones
                    if value is None:
                        btn.config(state="normal")
                    else:
                        btn.config(state="disabled")

        # Show or hide Play Again button
        if game_over:
            self.play_again_button.config(state="normal")
        else:
            self.play_again_button.config(state="disabled")

    def update_title(self):
        game_over = ttt.terminal(self.board)

        if game_over:
            _winner = ttt.winner(self.board)
            if _winner is None:
                title_text = "Game Over: Tie."
            else:
                title_text = f"Game Over: {_winner} wins."
        else:
            current_player = ttt.player(self.board)
            if self.user is None:
                title_text = "Play Tic-Tac-Toe"
            else:
                if current_player == self.user:
                    title_text = f"Play as {self.user}"
                else:
                    title_text = "Computer thinking..."

        self.title_label.config(text=title_text)


def main():
    root = tk.Tk()
    app = TicTacToeApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

