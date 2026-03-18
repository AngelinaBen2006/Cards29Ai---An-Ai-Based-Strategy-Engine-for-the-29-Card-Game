let gameId = null;
let gameState = null;
let isAnimating = false;

// DOM Elements
const eStartOverlay = document.getElementById('start-overlay');
const eStartBtn = document.getElementById('start-init-btn');
const eHumanHand = document.getElementById('human-hand');
const eTrickContainer = document.getElementById('trick-container');
const eScores = document.getElementById('scores-container');
const eTurnIndicator = document.getElementById('turn-indicator');
const eStatusFeed = document.getElementById('status-feed');
const eWinnerBanner = document.getElementById('trick-winner-banner');
const eRestartBtn = document.getElementById('restart-btn');
const eBiddingOverlay = document.getElementById('bidding-overlay');
const eTrumpOverlay = document.getElementById('trump-overlay');
const eBidDisp = document.getElementById('bid-amount-disp');
const eBiddingInfo = document.getElementById('bidding-info');
const eGameInfo = document.getElementById('game-info');

let currentBidSelection = 15;

const opponents = {
    'Bot 1': { hand: document.getElementById('bot1-hand'), count: document.getElementById('bot1-cards') },
    'Bot 2': { hand: document.getElementById('bot2-hand'), count: document.getElementById('bot2-cards') },
    'Bot 3': { hand: document.getElementById('bot3-hand'), count: document.getElementById('bot3-cards') },
};

// Start Game
eStartBtn.addEventListener('click', async () => {
    eStartBtn.innerText = "Loading...";
    try {
        const res = await fetch('/start-game', { method: 'POST' });
        const data = await res.json();
        gameId = data.game_id;
        gameState = data;
        
        eStartOverlay.style.opacity = '0';
        setTimeout(() => eStartOverlay.classList.add('hidden'), 500);
        
        logFeed("Game Started!");
        render();
        checkBotTurn();
    } catch (e) {
        console.error(e);
        eStartBtn.innerText = "Failed";
    }
});

eRestartBtn.addEventListener('click', async () => {
    eRestartBtn.innerText = "Starting...";
    try {
        const res = await fetch('/start-game', { method: 'POST' });
        const data = await res.json();
        gameId = data.game_id;
        gameState = data;
        logFeed("New Round Started!");
        eRestartBtn.classList.add('hidden');
        eRestartBtn.innerText = "Play New Round";
        render();
        checkBotTurn();
    } catch (e) {
        console.error(e);
    }
});

// Logs
function logFeed(msg) {
    const p = document.createElement('div');
    p.innerText = msg;
    eStatusFeed.appendChild(p);
    eStatusFeed.scrollTop = eStatusFeed.scrollHeight;
}

// Render Engine
function render() {
    if (!gameState) return;

    // Check Phase
    if (gameState.phase === 'BIDDING') {
        eGameInfo.innerHTML = `<div>Phase: Bidding</div>`;
        if (gameState.bidding_turn_index === 0 && !isAnimating) {
            eBiddingOverlay.classList.remove('hidden');
            let minBid = gameState.current_bid + 1;
            if (minBid < 15) minBid = 15;
            currentBidSelection = minBid;
            eBidDisp.innerText = currentBidSelection;
            eBiddingInfo.innerText = `Current Highest Bid: ${gameState.current_bid === 14 ? 'None' : gameState.current_bid}`;
        } else {
            eBiddingOverlay.classList.add('hidden');
        }
        eTrumpOverlay.classList.add('hidden');
    } else if (gameState.phase === 'TRUMP_SELECTION') {
        const bidderName = gameState.players[gameState.highest_bidder_index].name;
        eGameInfo.innerHTML = `<div>Bid Winner: ${bidderName} (${gameState.current_bid})</div><div>Trump: <span class="text-2xl">?</span></div>`;
        eBiddingOverlay.classList.add('hidden');
        if (gameState.highest_bidder_index === 0 && !isAnimating) {
            eTrumpOverlay.classList.remove('hidden');
        } else {
            eTrumpOverlay.classList.add('hidden');
        }
    } else {
        const bidderName = gameState.players[gameState.highest_bidder_index] ? gameState.players[gameState.highest_bidder_index].name : "None";
        const trumpStr = gameState.trump_suit ? THEME.suitSymbols[gameState.trump_suit] : "?";
        const trumpColor = (gameState.trump_suit === 'Hearts' || gameState.trump_suit === 'Diamonds') ? 'text-rose-500' : 'text-gray-200';
        eGameInfo.innerHTML = `
            <div>Bid Winner: ${bidderName} (${gameState.current_bid})</div>
            <div>Trump: <span class="text-3xl ${trumpColor}">${trumpStr}</span></div>
        `;
        eBiddingOverlay.classList.add('hidden');
        eTrumpOverlay.classList.add('hidden');
    }

    // 1. Scores
    eScores.innerHTML = '';
    gameState.players.forEach(p => {
        let isWinning = gameState.players.every(op => op.score <= p.score) && p.score > 0;
        let c = isWinning ? 'text-yellow-400' : 'text-gray-200';
        eScores.innerHTML += `<div class="flex justify-between border-b border-white/10 pb-1 pt-1"><span>${p.name}</span> <span class="${c}">${p.score} pt</span></div>`;
    });

    // 2. Opponent Hands
    gameState.players.slice(1).forEach(bot => {
        const ui = opponents[bot.name];
        if (ui) {
            ui.count.innerText = `${bot.hand_size} 🂠`;
            ui.hand.innerHTML = '';
            for(let i=0; i<bot.hand_size; i++) {
                ui.hand.innerHTML += `<div class="card-back" style="z-index: ${i}"></div>`;
            }
        }
    });

    // 3. Human Hand
    eHumanHand.innerHTML = '';
    const human = gameState.players[0];
    const isHumanTurn = (gameState.current_player_index === 0) && !isAnimating && !gameState.is_round_over && gameState.phase === 'PLAYING';
    
    // Spread math for fan effect
    const totalCards = human.hand.length;
    human.hand.forEach((card, i) => {
        // Reduced rotation to keep it clean
        const rotation = (i - (totalCards - 1) / 2) * 4; 
        const translate = Math.abs(i - (totalCards - 1) / 2) * 2; // slight arc down
        
        const cardDiv = createCardHTML(card, isHumanTurn);
        cardDiv.style.transform = `rotate(${rotation}deg) translateY(${translate}px)`;
        cardDiv.style.zIndex = i;
        
        if (isHumanTurn) {
            // Hover override via JS to prevent overriding the rotation completely without inline conflict
            cardDiv.onmouseenter = () => {
                cardDiv.style.transform = `translateY(-30px) scale(1.15) rotate(0deg)`;
                cardDiv.style.zIndex = 50;
            };
            cardDiv.onmouseleave = () => {
                cardDiv.style.transform = `rotate(${rotation}deg) translateY(${translate}px)`;
                cardDiv.style.zIndex = i;
            };
            cardDiv.onclick = () => playHumanCard(card);
        } else {
            cardDiv.classList.add('disabled-card');
        }
        
        eHumanHand.appendChild(cardDiv);
    });

    // 4. Center Trick Area
    renderTrick();

    // 5. Turn Indicator
    if (gameState.is_round_over) {
        eTurnIndicator.innerText = `Game Over! Winner: ${gameState.winner}`;
        eTurnIndicator.className = "bg-yellow-500/90 text-black px-6 py-2 rounded-full shadow-[0_0_30px_#eab308] border border-yellow-300 transform scale-110 transition-all font-black uppercase";
        eRestartBtn.classList.remove('hidden');
    } else {
        let msg = "";
        let isHuman = false;
        if (gameState.phase === 'BIDDING') {
            const currP = gameState.players[gameState.bidding_turn_index];
            msg = currP.name === "You" ? "Your Turn to Bid" : `${currP.name} is Bidding...`;
            isHuman = (currP.name === "You");
        } else if (gameState.phase === 'TRUMP_SELECTION') {
            const currP = gameState.players[gameState.highest_bidder_index];
            msg = currP.name === "You" ? "Choose Trump Suit" : `${currP.name} is choosing Trump...`;
            isHuman = (currP.name === "You");
        } else {
            const currP = gameState.players[gameState.current_player_index];
            msg = currP.name === "You" ? "Your Turn" : `${currP.name} is thinking...`;
            isHuman = (currP.name === "You");
        }

        eTurnIndicator.innerText = msg;
        eTurnIndicator.className = isHuman 
            ? "bg-emerald-600/90 px-6 py-2 rounded-full shadow-[0_0_20px_#059669] border border-emerald-400 font-bold" 
            : "bg-black/60 px-6 py-2 rounded-full shadow-lg border border-white/10 text-gray-300";
    }
}

// Trick Renderer
function renderTrick(trickArray = null, forceRender = false) {
    if (isAnimating && !forceRender) return; // Managed manually during animations
    
    eTrickContainer.innerHTML = '';
    const trickToRender = trickArray || (gameState.current_trick.length > 0 ? gameState.current_trick : gameState.last_trick);
    
    // Only render last_trick if current_trick is empty AND it's not the very beginning
    if (trickToRender.length === 0) return; 
    if (!trickArray && gameState.current_trick.length === 0) return; // Normally don't render last_trick after clear
    
    trickToRender.forEach(tc => {
        const cUI = createCardHTML(tc, false);
        cUI.classList.add('trick-card');
        
        // Dynamic position mapping based on player
        if (tc.player_name === 'You') cUI.classList.add('pos-south');
        if (tc.player_name === 'Bot 1') cUI.classList.add('pos-west');
        if (tc.player_name === 'Bot 2') cUI.classList.add('pos-north');
        if (tc.player_name === 'Bot 3') cUI.classList.add('pos-east');
        
        eTrickContainer.appendChild(cUI);
    });
}

// HTML Generator
function createCardHTML(card, interactive=true) {
    const div = document.createElement('div');
    div.className = `playing-card ${card.color}`;
    
    const suitSym = THEME.suitSymbols[card.suit];
    div.innerHTML = `
        <div class="card-top-left"><span>${card.rank}</span><span>${suitSym}</span></div>
        <div class="card-center-suit">${suitSym}</div>
        <div class="card-bottom-right"><span>${card.rank}</span><span>${suitSym}</span></div>
    `;
    return div;
}

// Interaction
async function playHumanCard(card) {
    if (isAnimating) return;
    
    try {
        const res = await fetch('/play-card', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ game_id: gameId, suit: card.suit, rank: card.rank })
        });
        const data = await res.json();
        
        if (data.error) {
            // Flash red on invalid move
            eTurnIndicator.innerText = "Invalid Move! Must follow suit.";
            eTurnIndicator.className = "bg-rose-600/90 text-white px-6 py-2 rounded-full shadow-lg border border-rose-400";
            setTimeout(render, 1500); // restore
            return;
        }
        
        logFeed(`You played ${card.rank} of ${card.suit}`);
        await updateStateWithAnimation(data);
        
    } catch(e) { console.error(e); }
}

function changeBid(delta) {
    let minBid = gameState.current_bid + 1;
    if (minBid < 15) minBid = 15;
    currentBidSelection += delta;
    if (currentBidSelection < minBid) currentBidSelection = minBid;
    if (currentBidSelection > 28) currentBidSelection = 28;
    eBidDisp.innerText = currentBidSelection;
}

async function submitBid() {
    await sendBid(currentBidSelection);
}
async function passBid() {
    await sendBid(0);
}

async function sendBid(amt) {
    if (isAnimating) return;
    try {
        const res = await fetch('/place-bid', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ game_id: gameId, bid_amount: amt })
        });
        const data = await res.json();
        if (data.error) {
            alert(data.error); return;
        }
        if (amt > 0) logFeed(`You bid ${amt}`);
        else logFeed(`You passed bidding.`);
        
        await updateStateWithAnimation(data);
    } catch(e) { console.error(e); }
}

async function submitTrump(suit) {
    if (isAnimating) return;
    try {
        const res = await fetch('/set-trump', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ game_id: gameId, suit: suit })
        });
        const data = await res.json();
        if (data.error) {
            alert(data.error); return;
        }
        logFeed(`You set Trump as ${suit}`);
        await updateStateWithAnimation(data);
    } catch(e) { console.error(e); }
}

async function checkBotTurn() {
    if (!gameState || gameState.is_round_over || isAnimating) return;
    
    let isBotTurn = false;
    
    if (gameState.phase === 'BIDDING' && gameState.bidding_turn_index !== 0) {
        if (gameState.active_bidders.includes(gameState.bidding_turn_index)) {
            isBotTurn = true;
        }
    } else if (gameState.phase === 'TRUMP_SELECTION' && gameState.highest_bidder_index !== 0) {
        isBotTurn = true;
    } else if (gameState.phase === 'PLAYING' && gameState.current_player_index !== 0) {
        isBotTurn = true;
    }
    
    if (isBotTurn) {
        // Bot turn! Delay for readability
        isAnimating = true;
        render(); // Update UI to show 'thinking...'
        
        setTimeout(async () => {
            try {
                const res = await fetch('/play-bot', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({ game_id: gameId })
                });
                const data = await res.json();
                
                if (data.action === 'bid') {
                    if (data.amount === 0) logFeed(`${data.bot_name} passed bidding.`);
                    else logFeed(`${data.bot_name} bid ${data.amount}`);
                } else if (data.action === 'trump') {
                    logFeed(`${data.bot_name} set Trump as ${data.suit}`);
                } else if (data.action === 'play' && data.played_card) {
                    logFeed(`${data.bot_name} played ${data.played_card.rank} of ${data.played_card.suit}`);
                }
                
                await updateStateWithAnimation(data);
                
            } catch(e) { console.error(e); isAnimating = false; checkBotTurn(); }
        }, 1200); // 1.2s thinking time
    }
}

async function updateStateWithAnimation(responseData) {
    gameState = responseData.state;
    
    if (responseData.trick_winner) {
        // A trick was completed!
        logFeed(`${responseData.trick_winner} won the trick!`);
        
        // Show the 4th card being played by rendering the last trick temporarily
        eTrickContainer.innerHTML = '';
        renderTrick(gameState.last_trick, true); // True to bypass isAnimating lock
        
        await new Promise(r => setTimeout(r, 1500)); // Show full 4 cards for 1.5s
        
        // Show winner banner
        eWinnerBanner.innerText = `★ ${responseData.trick_winner} Wins Trick ★`;
        eWinnerBanner.style.opacity = '1';
        eWinnerBanner.style.transform = 'translate(-50%, -50%) scale(1.1)';
        
        let clearClass = 'trick-clearing-south';
        if (responseData.trick_winner === 'Bot 1') clearClass = 'trick-clearing-west';
        if (responseData.trick_winner === 'Bot 2') clearClass = 'trick-clearing-north';
        if (responseData.trick_winner === 'Bot 3') clearClass = 'trick-clearing-east';
        
        // Float cards out
        Array.from(eTrickContainer.children).forEach(c => {
            c.classList.add(clearClass);
        });
        
        await new Promise(r => setTimeout(r, 800)); // clear animation
        
        // Hide banner
        eWinnerBanner.style.opacity = '0';
        eWinnerBanner.style.transform = 'translate(-50%, -50%) scale(0.5)';
        eTrickContainer.innerHTML = '';
    }
    
    isAnimating = false;
    render();
    checkBotTurn();
}
