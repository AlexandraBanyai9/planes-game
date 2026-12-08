from src.domain.cell_state import CellState
from src.domain.plane import Plane


class Board:
    def __init__(self, rows=10, cols=10):
        """
        Initializes the game board.
        :param rows: Number of rows (default 10).
        :param cols: Number of columns (default 10).
        """
        self.rows = rows
        self.cols = cols
        self.planes = []

        # 'grid': Internal representation (Where planes are hidden)
        self.grid = [[CellState.EMPTY for _ in range(cols)] for _ in range(rows)]
        # 'shots': External representation (What players see: MISS, HIT, KILL)
        self.shots = [[CellState.EMPTY for _ in range(cols)] for _ in range(rows)]

    def place_plane(self, plane: Plane):
        """
        Places a plane on the board's internal grid.
        :param plane: The Plane object to be placed.
        :return: None
        """
        self.planes.append(plane)
        for cell in plane.get_occupied_cells():
            if cell.x == plane.get_head()[0] and cell.y == plane.get_head()[1]:
                self.grid[cell.x][cell.y] = CellState.HEAD
            else:
                self.grid[cell.x][cell.y] = CellState.BODY

    def is_valid_position(self, x: int, y: int) -> bool:
        """
        Checks if a coordinate is within the board boundaries.
        :param x: Row index.
        :param y: Column index.
        :return: True if (x, y) is inside the board, False otherwise.
        """
        return 0 <= x < self.rows and 0 <= y < self.cols

    def receive_shot(self, x: int, y: int) -> str:
        """
        Processes a shot fired at coordinates (x, y).

        :param x: Row coordinate of the shot.
        :param y: Column coordinate of the shot.
        :return: A string representing the result: 'MISS', 'HIT', or 'KILL'.
        :raises ValueError: If coordinates are out of bounds or if the cell was already shot.
        """
        if not self.is_valid_position(x, y):
            raise ValueError("Shot out of bounds.")

        current_status = self.shots[x][y]
        if current_status != CellState.EMPTY:
            raise ValueError("Already shot here.")

        cell_content = self.grid[x][y]

        if cell_content == CellState.EMPTY:
            self.shots[x][y] = CellState.MISS
            return 'MISS'

        elif cell_content == CellState.BODY:
            self.shots[x][y] = CellState.HIT
            return 'HIT'

        elif cell_content == CellState.HEAD:
            self.shots[x][y] = CellState.KILL
            self._mark_plane_destroyed(x, y)
            return 'KILL'

    def _mark_plane_destroyed(self, head_x: int, head_y: int):
        """
        Marks all body parts of a plane as DESTROYED when its head is hit.

        :param head_x: X coordinate of the hit head.
        :param head_y: Y coordinate of the hit head.
        :return: None
        """
        target_plane = None
        for plane in self.planes:
            h = plane.get_head()
            if h[0] == head_x and h[1] == head_y:
                target_plane = plane
                break

        if target_plane:
            for cell in target_plane.get_occupied_cells():
                if not (cell.x == head_x and cell.y == head_y):
                    self.shots[cell.x][cell.y] = CellState.DESTROYED