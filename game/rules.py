def get_valid_moves(hand, lead_suit):
    """Returns a list of valid cards from the hand given the lead suit."""
    if not lead_suit:
        return hand
        
    following_suit = [card for card in hand if card.suit == lead_suit]
    if following_suit:
        return following_suit
    return hand

def determine_trick_winner(trick, lead_suit, trump_suit=None):
    """
    trick: list of tuples (player, card)
    Returns: player who won the trick, and the points in the trick
    Simplified rules: Highest card of the lead_suit wins, unless trump is played.
    """
    if not trick:
        return None, 0
        
    winner = trick[0][0]
    winning_card = trick[0][1]
    trick_points = sum(card.value for p, card in trick)
    
    for player, card in trick[1:]:
        if trump_suit and card.suit == trump_suit and winning_card.suit != trump_suit:
            winning_card = card
            winner = player
        elif card.suit == winning_card.suit:
            if card.strength > winning_card.strength:
                winning_card = card
                winner = player
                
    return winner, trick_points
