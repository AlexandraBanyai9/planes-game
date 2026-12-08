from src.domain.point import Point
from src.domain.orientation import Orientation

class Plane:
    """
        Define the standard plane shape (10 cells)
        Relative offsets from the HEAD (0, 0) for the UP orientation.
        X = Row (vertical), Y = Col (horizontal)
        UP means the nose is at the top, so the body goes down (X increases).
    """
    offsets_up = [
        (0, 0),   # Head
        (1, 0),   # Neck (immediately below head)
        (1, -1), (1, -2), # Left Wing (2 cells to the left of the neck)
        (1, 1), (1, 2),   # Right Wing (2 cells to the right of the neck)
        (2, 0),   # Body
        (3, 0),   # Tail (middle)
        (3, -1), (3, 1) # Small tail wings
    ]

    def __init__(self, head: Point, orientation: Orientation):
        self._head = head
        self._orientation = orientation

    def get_head(self):
        return self._head.x, self._head.y

    def get_orientation(self):
        return self._orientation

    def get_occupied_cells(self):
        """Calculates absolute coordinates on the board."""
        cells = []
        offsets = self.get_offsets_for_orientation()
        for dx, dy in offsets:
            # Add offset to the head coordinate
            cells.append(Point(self._head.x + dx, self._head.y + dy))
        return cells

    def get_offsets_for_orientation(self):
        """
        Rotates coordinates (dx, dy) based on orientation.
        Matrix system: x=row, y=col.
        """
        if self._orientation == Orientation.UP:
            return self.offsets_up
        elif self._orientation == Orientation.RIGHT:
            # Rotate 90 degrees clockwise: (x, y) -> (y, -x)
            # Head is left, body goes right
            return [(dy, -dx) for dx, dy in self.offsets_up]
        elif self._orientation == Orientation.DOWN:
            # Rotate 180 degrees: (x, y) -> (-x, -y)
            # Head is down, body goes up
            return [(-dx, -dy) for dx, dy in self.offsets_up]
        elif self._orientation == Orientation.LEFT:
            # Rotate 270 degrees clockwise: (x, y) -> (-y, x)
            # Head is right, body goes left
            return [(-dy, dx) for dx, dy in self.offsets_up]
        return []