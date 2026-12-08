# Planes Strategy Game

An interactive graphical implementation of the classic grid-based **Planes** strategy game, built in **Python** as an academic project for the Fundamentals of Programming course.

## Overview
The application pits the player against a computer opponent on a 10×10 grid, structured with a **layered architecture** that separates board state and game rules from the graphical user interface.

## Key Features
* **Plane Placement & Validation:** Interactive grid placement with boundary, overlap, and orientation checks for multiple planes.
* **Turn-Based Combat:** Real-time feedback distinguishing between misses, body hits, and cabin hits (destroying the entire plane).
* **Computer AI Opponent:** Automated opponent logic combining grid exploration with targeted follow-up moves after a hit.
* **Modular Design & Testing:** Clean separation between domain/board logic, game service, and UI rendering, supported by unit tests.

## Technologies Used
* **Language:** Python
* **GUI Library:** Pygame
