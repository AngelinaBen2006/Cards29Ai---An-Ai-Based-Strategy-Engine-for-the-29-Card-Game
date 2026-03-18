from models.deck import Deck
from models.player import Player
from game.rules import get_valid_moves, determine_trick_winner

class GameEngine:
    def __init__(self, human_name="Player", bot_difficulties=["Easy", "Medium", "Hard"]):
        self.players = [
            Player(human_name, is_bot=False),
            Player("Bot 1", is_bot=True, difficulty=bot_difficulties[0]),
            Player("Bot 2", is_bot=True, difficulty=bot_difficulties[1]),
            Player("Bot 3", is_bot=True, difficulty=bot_difficulties[2])
        ]
        self.deck = Deck()
        self.current_trick = [] # List of tuples: (player, card)
        self.last_trick = []
        self.lead_suit = None
        self.current_player_index = 0
        self.round_number = 1
        
        # Bidding and Trump state
        self.phase = 'BIDDING'  # BIDDING, TRUMP_SELECTION, PLAYING
        self.current_bid = 14
        self.highest_bidder_index = -1
        self.bidding_turn_index = 0
        self.active_bidders = [0, 1, 2, 3]
        self.trump_suit = None
        
    def start_new_round(self):
        for p in self.players:
            p.reset_for_new_round()
            
        self.deck.reset()
        self.deck.shuffle()
        
        # Deal all 32 cards (8 each)
        for p in self.players:
            p.receive_cards(self.deck.deal(8))
            
        self.current_trick = []
        self.last_trick = []
        self.lead_suit = None
        self.current_player_index = 0
        
        self.phase = 'BIDDING'
        self.current_bid = 14
        self.highest_bidder_index = -1
        self.bidding_turn_index = 0
        self.active_bidders = [0, 1, 2, 3]
        self.trump_suit = None
        
    def place_bid(self, player_index, bid_amount):
        if self.phase != 'BIDDING':
            raise ValueError("Not in bidding phase")
            
        if bid_amount == 0:
            if player_index in self.active_bidders:
                self.active_bidders.remove(player_index)
        else:
            if bid_amount <= self.current_bid:
                raise ValueError("Bid must be strictly higher than current bid")
            if bid_amount > 28:
                raise ValueError("Max bid is 28")
            self.current_bid = bid_amount
            self.highest_bidder_index = player_index
            
        if len(self.active_bidders) <= 1:
            if self.highest_bidder_index == -1:
                # Everyone passed without a bid! Force human to take base 15 bid
                self.current_bid = 15
                self.highest_bidder_index = 0
                
            self.phase = 'TRUMP_SELECTION'
            self.current_player_index = self.highest_bidder_index
            return
            
        # Find next bidder
        while True:
            self.bidding_turn_index = (self.bidding_turn_index + 1) % 4
            if self.bidding_turn_index in self.active_bidders:
                break
                
    def set_trump(self, player_index, suit):
        if self.phase != 'TRUMP_SELECTION':
            raise ValueError("Not in trump selection phase")
        if player_index != self.highest_bidder_index:
            raise ValueError("Only highest bidder can set trump")
            
        self.trump_suit = suit
        self.phase = 'PLAYING'
        self.current_player_index = self.highest_bidder_index

    def play_card(self, player_index, card):
        if self.phase != 'PLAYING':
            raise ValueError("Not in playing phase")
            
        player = self.players[player_index]
        
        # Validate move
        valid_moves = get_valid_moves(player.hand, self.lead_suit)
        if card not in valid_moves:
            raise ValueError("Invalid move. Must follow suit if possible.")
            
        played_card = player.play_card(card)
        self.current_trick.append((player, played_card))
        
        if not self.lead_suit:
            self.lead_suit = played_card.suit
            
        # Move to next player
        self.current_player_index = (self.current_player_index + 1) % 4
        
        # Check if trick is complete
        trick_winner, points = None, 0
        if len(self.current_trick) == 4:
            trick_winner, points = determine_trick_winner(self.current_trick, self.lead_suit, self.trump_suit)
            trick_winner.add_score(points, [c for p, c in self.current_trick])
            
            self.last_trick = list(self.current_trick)
            # Winner starts next trick
            self.current_player_index = self.players.index(trick_winner)
            self.current_trick = []
            self.lead_suit = None
            
        return trick_winner, points
        
    def is_round_over(self):
        return all(len(p.hand) == 0 for p in self.players)
        
    def get_winner(self):
        if not self.is_round_over():
            return None
        return max(self.players, key=lambda p: p.score)
