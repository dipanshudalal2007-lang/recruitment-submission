# Chess Bot - Task 2

## Description
A chess-playing bot implemented in Python using minimax search and alpha-beta pruning.

## Features
- Iterative deepening up to depth 3
- Alpha-beta pruning
- Material-based board evaluation
- Basic piece positioning and pawn advancement evaluation
- Capture move ordering
- Time-limited search

## Requirements
Python 3.13+
python-chess==1.11.2

## Interface
The bot provides the following function:

get_move(fen: str) -> str

It accepts a FEN position and returns the selected move in UCI format.

## Run
Install dependencies:

pip install -r requirements.txt
