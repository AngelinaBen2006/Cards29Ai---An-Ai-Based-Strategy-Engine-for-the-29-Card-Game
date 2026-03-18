import sys
import os
import uuid
from flask import Flask, request, jsonify, render_template

# Ensure the root directory is accessible for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from game.game_engine import GameEngine
from ai.bot_logic import get_bot_move, get_bot_bid, get_bot_trump

app = Flask(__name__)
app.secret_key = 'super_secret_deckai_key'

# In-memory store for game sessions (for simplicity)
GAMES_STORE = {}

def get_game_state(game_id):
    if game_id not in GAMES_STORE:
        return None
    game = GAMES_STORE[game_id]
    
    # Serialize players
    players_data = []
    for p in game.players:
        players_data.append({
            'name': p.name,
            'is_bot': p.is_bot,
            'score': p.score,
            'hand': [{'suit': c.suit, 'rank': c.rank, 'color': 'red' if c.suit in ['Hearts', 'Diamonds'] else 'black'} for c in p.hand],
            'hand_size': len(p.hand)
        })
        
    return {
        'game_id': game_id,
        'players': players_data,
        'current_player_index': game.current_player_index,
        'lead_suit': game.lead_suit,
        'current_trick': [{'player_name': p.name, 'suit': c.suit, 'rank': c.rank, 'color': 'red' if c.suit in ['Hearts', 'Diamonds'] else 'black'} for p, c in game.current_trick],
        'last_trick': [{'player_name': p.name, 'suit': c.suit, 'rank': c.rank, 'color': 'red' if c.suit in ['Hearts', 'Diamonds'] else 'black'} for p, c in game.last_trick],
        'is_round_over': game.is_round_over(),
        'winner': game.get_winner().name if game.is_round_over() else None,
        'phase': game.phase,
        'current_bid': game.current_bid,
        'highest_bidder_index': game.highest_bidder_index,
        'bidding_turn_index': game.bidding_turn_index,
        'active_bidders': game.active_bidders,
        'trump_suit': game.trump_suit
    }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/start-game', methods=['POST'])
def start_game():
    game_id = str(uuid.uuid4())
    game = GameEngine(human_name="You", bot_difficulties=["Easy", "Medium", "Hard"])
    game.start_new_round()
    GAMES_STORE[game_id] = game
    return jsonify(get_game_state(game_id))

@app.route('/game-state/<game_id>', methods=['GET'])
def game_state(game_id):
    state = get_game_state(game_id)
    if not state:
        return jsonify({'error': 'Game not found'}), 404
    return jsonify(state)

@app.route('/play-card', methods=['POST'])
def play_card():
    data = request.json
    game_id = data.get('game_id')
    suit = data.get('suit')
    rank = data.get('rank')
    
    game = GAMES_STORE.get(game_id)
    if not game:
        return jsonify({'error': 'Game not found'}), 404
        
    human_player = game.players[0]
    
    # Check if it's actually the human's turn
    if game.current_player_index != 0:
        return jsonify({'error': 'Not your turn'}), 400
        
    # Find card
    target_card = None
    for c in human_player.hand:
        if c.suit == suit and c.rank == rank:
            target_card = c
            break
            
    if not target_card:
        return jsonify({'error': 'Card not in hand'}), 400
        
    try:
        trick_winner, points = game.play_card(0, target_card)
        
        # After human plays, check if the game immediately ended
        state_data = get_game_state(game_id)
        
        return jsonify({
            'state': state_data,
            'trick_winner': trick_winner.name if trick_winner else None,
            'points_won': points
        })
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@app.route('/place-bid', methods=['POST'])
def place_bid():
    data = request.json
    game_id = data.get('game_id')
    bid_amount = data.get('bid_amount')
    game = GAMES_STORE.get(game_id)
    if not game:
        return jsonify({'error': 'Game not found'}), 404
        
    try:
        game.place_bid(0, bid_amount)
        return jsonify({'state': get_game_state(game_id)})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/set-trump', methods=['POST'])
def set_trump():
    data = request.json
    game_id = data.get('game_id')
    suit = data.get('suit')
    game = GAMES_STORE.get(game_id)
    if not game:
        return jsonify({'error': 'Game not found'}), 404
        
    try:
        game.set_trump(0, suit)
        return jsonify({'state': get_game_state(game_id)})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/play-bot', methods=['POST'])
def play_bot():
    data = request.json
    game_id = data.get('game_id')
    game = GAMES_STORE.get(game_id)
    
    if not game:
        return jsonify({'error': 'Game not found'}), 404
        
    if game.phase == 'BIDDING':
        idx = game.bidding_turn_index
        bot = game.players[idx]
        if not bot.is_bot:
            return jsonify({'error': 'Not bot turn'}), 400
        bid = get_bot_bid(bot, game.current_bid)
        game.place_bid(idx, bid)
        return jsonify({'state': get_game_state(game_id), 'action': 'bid', 'bot_name': bot.name, 'amount': bid})
        
    elif game.phase == 'TRUMP_SELECTION':
        idx = game.highest_bidder_index
        bot = game.players[idx]
        suit = get_bot_trump(bot)
        game.set_trump(idx, suit)
        return jsonify({'state': get_game_state(game_id), 'action': 'trump', 'bot_name': bot.name, 'suit': suit})
        
    elif game.phase == 'PLAYING':
        current_player = game.players[game.current_player_index]
        if not current_player.is_bot:
            return jsonify({'error': 'Not a bots turn'}), 400
            
        if game.is_round_over():
            return jsonify({'state': get_game_state(game_id)})
            
        card_to_play = get_bot_move(current_player, game.lead_suit, game.current_trick)
        trick_winner, points = game.play_card(game.current_player_index, card_to_play)
        
        return jsonify({
            'state': get_game_state(game_id),
            'action': 'play',
            'played_card': {'suit': card_to_play.suit, 'rank': card_to_play.rank},
            'bot_name': current_player.name,
            'trick_winner': trick_winner.name if trick_winner else None,
            'points_won': points
        })

if __name__ == '__main__':
    # Run the web server
    app.run(debug=True, host='127.0.0.1', port=5000)
