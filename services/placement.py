from src.domain.board import Board
from src.domain.plane import Plane
from src.domain.point import Point
from src.domain.orientation import Orientation
import random


class PlacementService:
    def __init__(self, board: Board):
        self._board = board

    def check_placing(self, plane: Plane) -> bool:
        """
        Validates if a plane can be placed at the desired location.

        :param plane: The Plane object to validate.
        :return: True if placement is valid.
        :raises ValueError: If the plane is out of bounds or overlaps with another plane.
        """
        cells = plane.get_occupied_cells()
        for c in cells:
            if not self._board.is_valid_position(c.x, c.y):
                raise ValueError('Plane is outside the board.')

            for existing_plane in self._board.planes:
                for occupied in existing_plane.get_occupied_cells():
                    if c.x == occupied.x and c.y == occupied.y:
                        raise ValueError('Plane overlaps another plane.')
        return True

    def place_plane(self, x: int, y: int, orientation: Orientation):
        """
        Places a single plane on the board manually.

        :param x: Head row coordinate.
        :param y: Head column coordinate.
        :param orientation: Orientation enum (UP, DOWN, LEFT, RIGHT).
        :raises ValueError: If placement is invalid.
        """
        plane = Plane(Point(x, y), orientation)
        if self.check_placing(plane):
            self._board.place_plane(plane)

    def place_random_planes(self, count=3):
        """
        Randomly places a specified number of planes on the board.
        It tries to find valid positions up to a limit of attempts.

        :param count: Number of planes to place (default 3).
        :raises Exception: If it fails to place all planes after many attempts.
        """
        placed = 0
        attempts = 0
        while placed < count and attempts < 1000:
            attempts += 1
            x = random.randint(0, self._board.rows - 1)
            y = random.randint(0, self._board.cols - 1)
            orientation = random.choice(list(Orientation))

            plane = Plane(Point(x, y), orientation)
            try:
                if self.check_placing(plane):
                    self._board.place_plane(plane)
                    placed += 1
            except ValueError:
                continue

        if placed < count:
            raise Exception("Could not place all planes correctly.")