import tkinter as tk
class TicTacTo :
    def __init__(self,root):
        self.root=root
        self.root.title("Tic Tac Toe")
        self.root.geometry("500x600")
        self.root.configure(bg="#10101c")
        
        self.create_board()
        self.create_cells()
        self.create_status()
        self.create_scoreboard()
        self.current_players ="X"
        self.game_over =False
        self.board = [""] *9 # it creates a liist containg 9 empty strings
        self.scores ={"X": 0, "O": 0,"Draw":0}
    def create_board(self):
        self.board_frame = tk.Frame(
            self.root,
            bg="#10101c"
        )
        self.board_frame.pack(pady=30)
     
    def create_cells(self):
        self.cells = []
        for i in range(9):
            button = tk.Button(
                self.board_frame,
                text="",
                font=("Arial", 25, "bold"),
                width=5,
                height=2,
                bg="#1b1b2d",
                fg="white",
                relief="flat",
                command=lambda index=i: self.player_move(index)
            )
            button.grid(
                row=i // 3,
                column=i % 3,
                padx=5,
                pady=5)
            self.cells.append(button)   
            
    def player_move(self, index):

        if self.game_over:
            return

        if self.board[index] != "":
            return

        self.board[index] = self.current_players

        self.cells[index].config(
            text=self.current_players,
            fg="#22d3ee" if self.current_players == "X" else "#a855f7"
        )

        self.check_game_status()
        
    def switch_player(self):
        self.current_players ="O" if  self.current_players =="X" else "X"
        
    def check_winner(self):
        winning_combinations = [
            (0, 1, 2),
            (3, 4, 5),
            (6, 7, 8),
            (0, 3, 6),
            (1, 4, 7),
            (2, 5, 8),
            (0, 4, 8),
            (2, 4, 6)
        ]
        for a, b, c in winning_combinations:
            if (self.board[a] == self.board[b] == self.board[c]  and self.board[a] != ""):
                return self.board[a]

    def check_draw(self):
        return "" not in self.board
    
    def check_game_status(self):

        winner = self.check_winner()

        if winner:
            self.game_over = True
            self.scores[winner] += 1

            self.status_label.config(
                text=f"Player {winner} Wins! 🎉",
                fg="#a855f7"
            )

            self.update_scoreboard()
            return

        if self.check_draw():
            self.game_over = True
            self.scores["Draw"] += 1

            self.status_label.config(
                text="It's a Draw!",
                fg="#22d3ee"
            )

            self.update_scoreboard()
            return

        self.switch_player()

        self.status_label.config(
            text=f"Player {self.current_players}'s Turn",
            fg="#22d3ee" if self.current_players == "X" else "#a855f7"
        )
    
    def create_status(self):

        self.status_label = tk.Label(
            self.root,
            text="Player X's Turn",
            font=("Arial", 15, "bold"),
            bg="#10101c",
            fg="#22d3ee"
        )
        self.status_label.pack(pady=10)
    
    def create_scoreboard(self):
        self.score_label = tk.Label(
            self.root,
            text="X: 0     O: 0     Draws: 0",
            font=("Arial", 12, "bold"),
            bg="#1b1b2d",
            fg="white",
            padx=15,
            pady=12
        )
        self.score_label.pack(pady=10)
    
    def update_scoreboard(self):
        self.score_label.config(
            text=(
                f"X: {self.scores['X']}     "
                f"O: {self.scores['O']}     "
                f"Draws: {self.scores['Draw']}"
            )
        )
        
  
def main():
    root=tk.Tk()
    game =TicTacTo(root)
    root.mainloop()
if __name__=="__main__":
    main()