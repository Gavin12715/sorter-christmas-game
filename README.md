# Conveyor Sorter (Pygame)

Simple small game where items travel on a conveyor belt and you sort them into WORKING or DEFECT bins.

Controls
- LEFT arrow: sort into WORKING bin (left)
- RIGHT arrow: sort into DEFECT bin (right)
- ESC: quit

Run (macOS / zsh)
1. Create a Python virtual environment (recommended):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Run the game:

```bash
python3 "sorter game.py"
```

Notes
- If Pygame fails to install, make sure you have pip and a working Python 3 installation.
- The game file is `sorter game.py` in this folder.
