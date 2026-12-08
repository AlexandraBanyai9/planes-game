class CellState:
    """
    Enum-like class for the state of a cell on the board.
    """
    EMPTY = '0'      # Empty water
    HEAD = 'A'       # Plane Head (Hidden)
    BODY = 'B'       # Plane Body (Hidden)
    MISS = 'M'       # Shot fired but hit nothing
    HIT = 'H'        # Shot hit a part of the plane (body)
    DESTROYED = 'X'  # Part of a plane that has been killed
    KILL = 'K'       # The head shot that killed the plane