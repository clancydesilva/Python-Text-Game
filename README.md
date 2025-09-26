Text-Based Game
- A simple text-based adventure game played in the terminal. The player controls a hero who battles enemies across a randomly generated map. The game demonstrates object-oriented programming concepts such as classes, inheritance, and modular code structure.

Features
- Playable directly in the terminal.
- Hero class for the player character (currently premade; custom character creation planned).
- Monster classes (Goblin, Skeleton) inherit from a base Monster class. Future plans: mini-bosses and bosses.
- Map class creates a random sequence of battles each run. Future expansion: more randomness, special areas, and events.
- Rest areas allow the hero to recover health. Planned: shops to sell loot and buy potions/upgrades.

File Breakdown
- game.py – runs the main program (testing core methods).
- hero.py – defines the Hero class (player character).
- monster.py – defines the Monster base class and its child classes Goblin and Skeleton.
- map.py – defines Map and Rest classes to generate the adventure.
- index.py – contains shared values and utility functions.

How to Run
- python final_ver/game.py

Future Improvements
- Add custom character creation directly in the terminal.
- Expand monster types with mini-bosses and bosses.
- Introduce shops and loot upgrades in Rest areas.
- More map variety and special zones.
