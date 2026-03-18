import random
from game.rules import get_valid_moves

def get_bot_bid(bot_player, current_bid):
    hand_points = sum(c.value for c in bot_player.hand)
    max_safe_bid = 14 + hand_points
    if max_safe_bid > current_bid and current_bid < 20:
        return current_bid + 1
    return 0

def get_bot_trump(bot_player):
    suit_counts = {}
    for c in bot_player.hand:
        suit_counts[c.suit] = suit_counts.get(c.suit, 0) + c.value * 10 + c.strength
    return max(suit_counts.keys(), key=lambda s: suit_counts[s])

def get_bot_move(bot_player, lead_suit, current_trick):
    """
    Returns the card chosen by the bot based on its difficulty level.
    """
    valid_moves = get_valid_moves(bot_player.hand, lead_suit)
    
    if bot_player.difficulty == 'Easy':
        # Random valid move
        return random.choice(valid_moves)
        
    elif bot_player.difficulty == 'Medium':
        # Rule-based logic
        # If leading the trick, play a strong card to try to win, or random
        if not lead_suit:
            # Play a random high-strength card
            return max(valid_moves, key=lambda c: c.strength)
        
        # If following suit, see if we can win
        if any(c.suit == lead_suit for c in valid_moves):
            # We must follow suit. 
            # Find the current winning card
            winning_card = current_trick[0][1]
            for p, c in current_trick:
                if c.suit == lead_suit and c.strength > winning_card.strength:
                    winning_card = c
            
            # Can we beat the winning card?
            beating_cards = [c for c in valid_moves if c.strength > winning_card.strength]
            if beating_cards:
                # Play the highest card to win
                return max(beating_cards, key=lambda c: c.strength)
            else:
                # Play the lowest card to lose and save points
                return min(valid_moves, key=lambda c: c.strength)
        else:
            # Can't follow suit, must play something else (cannot win trick)
            # Dump the lowest value card (or 0 point card)
            return min(valid_moves, key=lambda c: c.strength)
            
    elif bot_player.difficulty == 'Hard':
        # For this simplified version, Hard acts like Medium but slightly more aggressive when leading
        if not lead_suit:
            # Lead with the highest value card (preferably J or 9)
            return max(valid_moves, key=lambda c: c.value if c.value > 0 else c.strength)
            
        winning_card = current_trick[0][1]
        for p, c in current_trick:
            if c.suit == lead_suit and c.strength > winning_card.strength:
                winning_card = c
                
        beating_cards = [c for c in valid_moves if c.suit == lead_suit and c.strength > winning_card.strength]
        if beating_cards:
            # Win with the lowest card that still beats the current winner
            return min(beating_cards, key=lambda c: c.strength)
        else:
            # Dump the card with the lowest value/strength
            return min(valid_moves, key=lambda c: c.value * 10 + c.strength)
            
    # Fallback
    return random.choice(valid_moves)
