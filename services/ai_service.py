import random
from src.domain.cell_state import CellState

class AIService:
    def __init__(self, opponent_board):
        self._board = opponent_board
        self._target_stack = []  # Stack used when we find a hit (Target Mode)
        self._possible_moves = [] # List of all board coordinates (Hunt Mode)

        # Initialize all possible moves (0,0 to 9,9) and shuffle them for random hunting
        for r in range(opponent_board.rows):
            for c in range(opponent_board.cols):
                self._possible_moves.append((r, c))
        random.shuffle(self._possible_moves)

    def make_move(self):
        """
        AI Strategy:
        1. Target Mode: If we have pending targets (neighbors of a HIT), shoot there.
        2. Hunt Mode: Pick a random spot from the shuffled list of remaining moves.
        """
        # 1. Target Mode
        while self._target_stack:
            x, y = self._target_stack.pop()
            # Verify if valid and not already shot
            if self._board.is_valid_position(x, y) and self._board.shots[x][y] == CellState.EMPTY:
                return x, y

        # 2. Hunt Mode (Random)
        while self._possible_moves:
            x, y = self._possible_moves.pop()
            if self._board.shots[x][y] == CellState.EMPTY:
                return x, y

        return None  # Should technically not happen if game ends properly

    def report_result(self, x, y, result):
        """
        Updates AI state based on the result of the shot.
        """
        if result == 'HIT':
            # We hit a body part! We should check the neighbors to find the head/rest of body.
            # Add Up, Down, Left, Right to the target stack.
            neighbors = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
            for nx, ny in neighbors:
                if self._board.is_valid_position(nx, ny):
                    self._target_stack.append((nx, ny))

        elif result == 'KILL':
            # We killed the plane!
            self._target_stack.clear()


"""
Cum gândește computerul :

--> Hunt Mode (Vânătoare): 
Cât timp nu a lovit nimic, computerul alege o celulă aleatorie din lista _possible_moves. 
Important: Lista este amestecată (shuffle) la început, deci nu trage niciodată în același loc de două ori.

-->Target Mode (Țintire):
Când computerul dă un HIT (lovește un corp), metoda report_result se activează.
Ea adaugă vecinii celulei lovite (Sus, Jos, Stânga, Dreapta) într-o stivă (_target_stack).
La următoarea mutare (make_move), computerul verifică întâi stiva. 
Dacă are ținte în stivă, trage acolo cu prioritate.

-->Kill: 
Când dă KILL (găsește capul), șterge stiva (_target_stack.clear()) și revine la modul Vânătoare, 
deoarece a distrus avionul curent.
"""