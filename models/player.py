class Player:
    def __init__(self, name, is_bot=False, difficulty='Easy'):
        self.name = name
        self.hand = []
        self.score = 0
        self.captured_cards = []
        self.is_bot = is_bot
        self.difficulty = difficulty
        
    def receive_cards(self, cards):
        self.hand.extend(cards)
        
    def play_card(self, card):
        if card in self.hand:
            self.hand.remove(card)
            return card
        raise ValueError(f"{card} not in {self.name}'s hand")
        
    def add_score(self, points, trick_cards):
        self.score += points
        self.captured_cards.extend(trick_cards)
        
    def reset_for_new_round(self):
        self.hand = []
        self.score = 0
        self.captured_cards = []
        
    def __str__(self):
        return self.name
