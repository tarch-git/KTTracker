# Kill Team Tracker

A simple Python program for tracking Warhammer 40,000: Kill Team players, teams, match results, and statistics.

## Requirements
- Python 3
- Matplotlib

Install Matplotlib:

```bash
pip install matplotlib
```

## How to Run

Run the following command in the project folder:

```bash
python main.py
```

## Features
- Add and view players.
- Add and remove Kill Teams from players.
- Record matches between 2–4 players.
- Track wins and losses.
- View player and Kill Team statistics.
- Generate win/loss graphs.
- Edit and delete saved match records.
- Manage player information.

## Data Storage

The program automatically creates a `data` folder containing:

- `players.json` – Stores player names and registered Kill Teams.
- `matches.csv` – Stores match history and results.

Keep these files in the same project folder as the program.

## Technologies
- Python
- JSON
- CSV
- Matplotlib
