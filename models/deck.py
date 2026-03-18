import random
from models.card import Card

class Deck:
    SUITS = ['Hearts', 'Diamonds', 'Clubs', 'Spades']
    RANKS = ['7', '8', '9', '10', 'J', 'Q', 'K', 'A']

    def __init__(self):
        self.reset()
        
    def reset(self):
        self.cards = [Card(suit, rank) for suit in self.SUITS for rank in self.RANKS]
        
    def shuffle(self):
        random.shuffle(self.cards)
        
    def deal(self, num_cards):
        dealt = []
        for _ in range(num_cards):
            if self.cards:
                dealt.append(self.cards.pop())
        return dealt
