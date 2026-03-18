import tkinter as tk
from tkinter import messagebox
from game.game_engine import GameEngine
from ai.bot_logic import get_bot_move

class Cards29AiApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Cards29Ai - 29 Card Game")
        self.root.geometry("800x600")
        self.root.configure(bg="#2E8B57")
        
        self.game = None
        self.show_start_screen()
        
    # ✅ NEW: Overlay function
    def show_overlay_message(self, text):
        self.overlay = tk.Frame(self.root, bg="black")
        self.overlay.place(relx=0, rely=0, relwidth=1, relheight=1)

        msg = tk.Label(
            self.overlay,
            text=text,
            fg="white",
            bg="black",
            font=("Helvetica", 26, "bold"),
            justify="center"
        )
        msg.place(relx=0.5, rely=0.5, anchor="center")

        self.root.after(2000, self.overlay.destroy)

    def show_start_screen(self):
        self.clear_window()
        
        frame = tk.Frame(self.root, bg="#2E8B57")
        frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        
        title = tk.Label(frame, text="Cards29Ai", font=("Helvetica", 36, "bold"), bg="#2E8B57", fg="white")
        title.pack(pady=20)
        
        subtitle = tk.Label(frame, text="Simplified 29 Card Game", font=("Helvetica", 14), bg="#2E8B57", fg="white")
        subtitle.pack(pady=10)
        
        start_btn = tk.Button(frame, text="Start Game", font=("Helvetica", 16), command=self.start_game, width=15)
        start_btn.pack(pady=20)
        
    def start_game(self):
        self.game = GameEngine(human_name="You", bot_difficulties=["Easy", "Medium", "Hard"])
        self.game.start_new_round()
        self.init_game_ui()
        self.update_ui()
        
    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()
            
    def init_game_ui(self):
        self.clear_window()
        
        self.top_frame = tk.Frame(self.root, bg="#2E8B57")
        self.top_frame.pack(side=tk.TOP, fill=tk.X, pady=10)
        
        self.left_frame = tk.Frame(self.root, bg="#2E8B57")
        self.left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10)
        
        self.right_frame = tk.Frame(self.root, bg="#2E8B57")
        self.right_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=10)
        
        self.center_frame = tk.Frame(self.root, bg="#1a5232", bd=2, relief=tk.SUNKEN, width=400, height=300)
        self.center_frame.pack(expand=True)
        self.center_frame.pack_propagate(False)
        
        self.bottom_frame = tk.Frame(self.root, bg="#2E8B57")
        self.bottom_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=20)
        
        self.bot2_lbl = tk.Label(self.top_frame, text="Bot 2 (Medium)\nCards: 8", font=("Helvetica", 12), bg="#2E8B57", fg="white")
        self.bot2_lbl.pack()
        
        self.bot1_lbl = tk.Label(self.left_frame, text="Bot 1 (Easy)\nCards: 8", font=("Helvetica", 12), bg="#2E8B57", fg="white")
        self.bot1_lbl.pack(pady=100)
        
        self.bot3_lbl = tk.Label(self.right_frame, text="Bot 3 (Hard)\nCards: 8", font=("Helvetica", 12), bg="#2E8B57", fg="white")
        self.bot3_lbl.pack(pady=100)
        
        self.human_lbl = tk.Label(self.bottom_frame, text="You\nScore: 0", font=("Helvetica", 12), bg="#2E8B57", fg="white")
        self.human_lbl.pack()
        
        self.hand_frame = tk.Frame(self.bottom_frame, bg="#2E8B57")
        self.hand_frame.pack(pady=10)
        
        self.trick_lbl = tk.Label(self.center_frame, text="Current Trick", font=("Helvetica", 14), bg="#1a5232", fg="white")
        self.trick_lbl.pack(pady=10)
        
        self.center_cards_frame = tk.Frame(self.center_frame, bg="#1a5232")
        self.center_cards_frame.pack(expand=True)
        
        self.status_lbl = tk.Label(self.center_frame, text="Your turn!", font=("Helvetica", 12, "italic"), bg="#1a5232", fg="yellow")
        self.status_lbl.pack(pady=10)
        
    def get_color(self, suit):
        return "red" if suit in ["Hearts", "Diamonds"] else "black"
        
    def update_ui(self, show_last_trick=False):
        if not self.game: return
        
        self.bot1_lbl.config(text=f"{self.game.players[1].name}\nCards: {len(self.game.players[1].hand)}\nScore: {self.game.players[1].score}")
        self.bot2_lbl.config(text=f"{self.game.players[2].name}\nCards: {len(self.game.players[2].hand)}\nScore: {self.game.players[2].score}")
        self.bot3_lbl.config(text=f"{self.game.players[3].name}\nCards: {len(self.game.players[3].hand)}\nScore: {self.game.players[3].score}")
        self.human_lbl.config(text=f"You\nScore: {self.game.players[0].score}")
        
        for widget in self.hand_frame.winfo_children():
            widget.destroy()
            
        human_player = self.game.players[0]
        for idx, card in enumerate(human_player.hand):
            btn = tk.Button(self.hand_frame, text=str(card), font=("Helvetica", 14, "bold"),
                            fg=self.get_color(card.suit), width=5, height=3,
                            command=lambda c=card: self.human_play_card(c))
            
            if self.game.current_player_index != 0:
                btn.config(state=tk.DISABLED)
                
            btn.grid(row=0, column=idx, padx=5)
            
        for widget in self.center_cards_frame.winfo_children():
            widget.destroy()
            
        trick_to_show = self.game.last_trick if show_last_trick else self.game.current_trick
        for player, card in trick_to_show:
            lbl = tk.Label(self.center_cards_frame, text=f"{player.name}\n{str(card)}", 
                           font=("Helvetica", 12, "bold"), fg=self.get_color(card.suit), bg="white", 
                           width=8, height=4, relief=tk.RAISED)
            lbl.pack(side=tk.LEFT, padx=5)
            
        if self.game.is_round_over():
            winner = self.game.get_winner()
            self.status_lbl.config(text=f"Round Over! Winner: {winner.name}")
            tk.messagebox.showinfo("Game Over", f"Round Over!\nWinner: {winner.name} with {winner.score} points.")
            self.show_start_screen()
            return
            
        if show_last_trick:
            return

        current_player = self.game.players[self.game.current_player_index]
        if current_player.is_bot:
            self.status_lbl.config(text=f"{current_player.name} is thinking...")
            self.root.after(1000, self.bot_turn)
        else:
            self.status_lbl.config(text="Your turn! Select a card.")
            
    def human_play_card(self, card):
        try:
            trick_winner, points = self.game.play_card(0, card)
            
            if trick_winner:
                self.update_ui(show_last_trick=True)

                # ✅ overlay added
                self.show_overlay_message(f"{trick_winner.name} won the trick!\n{points} points")

                self.root.after(2000, self.update_ui) 
            else:
                self.update_ui()

        except ValueError as e:
            tk.messagebox.showwarning("Invalid Move", str(e))
            
    def bot_turn(self):
        current_player = self.game.players[self.game.current_player_index]
        if not current_player.is_bot:
            return
            
        card_to_play = get_bot_move(current_player, self.game.lead_suit, self.game.current_trick)
        
        trick_winner, points = self.game.play_card(self.game.current_player_index, card_to_play)
        
        if trick_winner:
            self.update_ui(show_last_trick=True)

            # ✅ overlay added
            self.show_overlay_message(f"{trick_winner.name} won the trick!\n{points} points")

            self.root.after(2000, self.update_ui)
        else:
            self.update_ui()