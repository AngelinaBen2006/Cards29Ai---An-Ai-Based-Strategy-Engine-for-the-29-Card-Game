class Card:
    SUIT_SYMBOLS = {
        'Hearts': '♥',
        'Diamonds': '♦',
        'Clubs': '♣',
        'Spades': '♠'
    }

    VALUES = {
        'J': 3,
        '9': 2,
        'A': 1,
        '10': 1,
        'K': 0,
        'Q': 0,
        '8': 0,
        '7': 0
    }
    
    # Hierarchy for comparing ranks to win a trick (higher index = stronger)
    HIERARCHY = ['7', '8', 'Q', 'K', '10', 'A', '9', 'J']

    def __init__(self, suit, rank):
        self.suit = suit
        self.rank = rank
        self.value = self.VALUES[rank]
        self.strength = self.HIERARCHY.index(rank)

    def __str__(self):
        return f"{self.rank}{self.SUIT_SYMBOLS[self.suit]}"

    def __repr__(self):
        return f"Card({self.suit}, {self.rank})"
        
    def __eq__(self, other):
        if not isinstance(other, Card):
            return False
        return self.suit == other.suit and self.rank == other.rank
