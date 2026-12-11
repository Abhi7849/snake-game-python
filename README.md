# 🐍 Snake Game — Python

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Dependencies](https://img.shields.io/badge/Dependencies-None%20(stdlib%20only)-brightgreen)
![Tests](https://img.shields.io/badge/Tests-unittest-orange)

The classic Snake game in pure Python — **zero dependencies**.
Play it in a tkinter window, in your terminal, or import the game logic
and build your own front end on top of it.

## ✨ Features
- **Tkinter GUI** with a dark theme, checkerboard board, score / level / length display
- **Terminal mode** (curses) for machines with no display
- **Pure logic module** (`snake_game/logic.py`) — no GUI imports, so every rule is unit-testable headlessly
- Eat food to grow and score **10 points**; speed rises every 5 foods (level up!)
- Wall and self collision end the game; reversing into your own neck is safely ignored
- Moving into the cell your tail is about to leave is allowed, just like the original
- **Deterministic food placement** with `--seed` — same seed, same game, every time
- Pause, instant restart, and a win state if you fill the whole board

## 🚀 Run

Requires Python 3.10+. Nothing to install.

```bash
git clone https://github.com/Abhi7849/snake-game-python.git
cd snake-game-python

python3 main.py              # GUI window (tkinter)
python3 main.py --terminal   # play in the terminal (curses, Linux/macOS)
python3 main.py --seed 42    # reproducible food placement
python3 main.py --demo       # headless logic demo, no window needed
```

> No display / no tkinter? `main.py` tells you and points you to
> `--terminal` or `--demo` instead of crashing.

## 🎮 Controls

| Key | Action |
| --- | --- |
| Arrow keys or `W` `A` `S` `D` | Move |
| `Space` or `P` | Pause / resume |
| `R` | Restart |
| `Q` or `Esc` | Quit |

## 📺 Sample Output

`python3 main.py --demo` plays scripted moves through the logic module
(`@` = head, `o` = body, `*` = food). Trimmed:

```text
Headless demo (seed=42) — @ head, o body, * food
............
............
............
............
............
....oo@.....
............
*...........
............
............

Move DOWN: score=10 length=4 alive=True
............
..*.........
............
............
............
............
ooo.........
@...........
............
............

Final score: 10 | foods eaten: 1 | alive: True
```

## 🧩 Use the Logic Yourself

```python
from snake_game.logic import Direction, SnakeGame

game = SnakeGame(width=20, height=20, seed=42)
game.set_direction(Direction.UP)
game.step()
print(game.score, game.length, game.alive)
print(game.render_ascii())
game.reset()          # restart (same seed replays the same food)
```

## 📁 Project Structure

```text
snake-game-python/
├── main.py                  # entry point: GUI / terminal / demo
├── snake_game/
│   ├── logic.py             # pure game rules (move, grow, collide, spawn)
│   ├── gui.py               # tkinter front end
│   └── terminal.py          # curses front end
├── examples/
│   └── headless_demo.py     # scripted demo, no window needed
└── tests/
    └── test_logic.py        # 16 headless unit tests
```

## 🧪 Tests

Standard-library `unittest` — no pytest required:

```bash
python3 -m unittest discover -s tests -v
```

```text
Ran 16 tests in 0.039s

OK
```

## 💡 Try This
- Beat your own score with `--seed 42`, then challenge a friend on the same seed — identical food, fair fight.
- Extension ideas: high-score file, wrap-around walls mode, or an auto-playing AI using `snake_game/logic.py`.

## 📄 Licence
MIT — free to use and modify. See [LICENSE](LICENSE).

Built by [Abhishek Pradhan G](https://github.com/Abhi7849) 🇮🇳
