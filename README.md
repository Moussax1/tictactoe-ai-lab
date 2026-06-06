<div align="center">

<img src="tic_tac_toe_logo.svg" alt="TicTacToe Logo" width="600"/>

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?style=flat-square)](https://www.python.org/)
[![Pygame](https://img.shields.io/badge/Pygame-2.x-green?style=flat-square)](https://www.pygame.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)](LICENSE)

**Can you beat an Alpha-Beta AI that evaluates thousands of board states per move?**

**🔍 Tic-Tac-Toe with a real AI — Minimax, Alpha-Beta pruning, live position eval, and two difficulty modes ⚡**

[How the AI works](#how-the-ai-works) · [Quick start](#running-the-game) · [Controls](#controls)

<img src="tictactoe.gif" alt="Gameplay demo — Human vs Hard AI"/>

</div>

---

## Overview

**The Pain:** Most Tic-Tac-Toe implementations online use random AI or trivial logic — they're boring to play and teach nothing about game tree search. You click, you win, you close the tab.

**The Solution:** This game gives you two real AI modes (Minimax and Alpha-Beta with move ordering + opening book), live performance stats per move, and a position evaluation bar so you can *see* the AI thinking.

**The Result:** A playable, visual tool for understanding game tree search — the Hard AI is literally unbeatable, and the counter shows exactly how many board states it evaluated to prove it.

## Features

- **Two AI modes:** Easy (random) and Hard (Alpha-Beta pruning with opening book)
- **Algorithm toggle:** Switch between Minimax and Alpha-Beta mid-session
- **Position eval bar:** Visual score from -10 (you) to +10 (AI)
- **Performance stats:** States evaluated + computation time per AI move
- **Session scores:** Tracks wins, losses, and ties across rounds
- **Dark and Light themes**
- **Keyboard + mouse input:** Click cells or numpad 1–9
- **Configurable:** Toggle first move, swap X/O symbols

## How the AI Works

> **Optimal play guaranteed** | **Zero-loss strategy** | **Instant response**

On **Hard** difficulty, the AI runs Alpha-Beta pruning with:

- **Move ordering** — center-first heuristic to maximize early cutoffs
- **Opening book** — hardcoded optimal responses for the first two plies when the AI plays X
- **Depth-adjusted scoring** — earlier wins score higher than delayed ones (`10 - depth`)

On **Easy** difficulty, the AI picks a random legal move.

You can toggle to pure **Minimax** (no pruning) at runtime with `A` to watch the evaluated-states counter jump significantly — a useful comparison for anyone studying game tree search.

## Requirements

- Python 3.8+
- Pygame 2.x

```bash
pip install pygame
```

## Running the Game

```bash
python tic_tac_toe.py
```

## Controls

| Key | Action |
|-----|--------|
| `R` | Reset round |
| `A` | Toggle algorithm (Minimax / Alpha-Beta) |
| `D` | Toggle difficulty (Easy / Hard) |
| `T` | Toggle theme (Dark / Light) |
| `F` | Toggle who moves first (You / AI) |
| `S` | Swap symbols (X / O) |
| `1–9` | Place your piece (numpad layout, bottom-left = 1) |
| Mouse click | Place your piece |

**Numpad layout:**

```
7 | 8 | 9
---------
4 | 5 | 6
---------
1 | 2 | 3
```

## Project Structure

```
tic_tac_toe.py   # All game logic, AI, and rendering in a single file
```

## License

MIT

---

<div align="center">

**Try it** → `python tic_tac_toe.py`

📖 [Documentation](#how-the-ai-works) · 💬 [Open an issue](https://github.com/Moussax1/tictactoe-ai-lab/issues) · ⭐ **Star us on GitHub**

</div>
