import unittest
from src.domain.board import Board
from src.domain.plane import Plane
from src.domain.point import Point
from src.domain.orientation import Orientation
from src.domain.cell_state import CellState
from src.services.placement import PlacementService
from src.services.game import GameService, GameOverException
from src.services.ai_service import AIService


class TestBoard(unittest.TestCase):
    def setUp(self):
        self.board = Board(10, 10)

    def test_is_valid_position(self):
        self.assertTrue(self.board.is_valid_position(0, 0))
        self.assertTrue(self.board.is_valid_position(9, 9))
        self.assertFalse(self.board.is_valid_position(-1, 0))
        self.assertFalse(self.board.is_valid_position(0, 10))

    def test_receive_shot_miss(self):
        res = self.board.receive_shot(0, 0)
        self.assertEqual(res, 'MISS')
        self.assertEqual(self.board.shots[0][0], CellState.MISS)

    def test_receive_shot_invalid(self):
        self.board.receive_shot(0, 0)
        # Try shooting same spot twice
        with self.assertRaises(ValueError):
            self.board.receive_shot(0, 0)
        # Try shooting out of bounds
        with self.assertRaises(ValueError):
            self.board.receive_shot(11, 11)

    def test_kill_and_destroyed_marking(self):
        # Place a plane manually to test killing logic
        # Using UP orientation at 0,2 (Head). Body extends to rows 1, 2, 3.
        p = Plane(Point(0, 2), Orientation.UP)
        self.board.place_plane(p)

        # Hit the head directly
        res = self.board.receive_shot(0, 2)
        self.assertEqual(res, 'KILL')

        # Check if head is KILL
        self.assertEqual(self.board.shots[0][2], CellState.KILL)

        # Check if body parts are marked as DESTROYED automatically
        # Example body part: Row 2, Col 2 (Body center)
        self.assertEqual(self.board.shots[2][2], CellState.DESTROYED)


class TestPlacementService(unittest.TestCase):
    def setUp(self):
        self.board = Board(10, 10)
        self.service = PlacementService(self.board)

    def test_place_plane_valid(self):
        # Valid placement
        self.service.place_plane(0, 5, Orientation.UP)
        self.assertEqual(len(self.board.planes), 1)

    def test_place_plane_out_of_bounds(self):
        # Head at 9,9 with UP orientation -> Body goes to 10, 11... -> Out of bounds
        with self.assertRaises(ValueError):
            self.service.place_plane(9, 9, Orientation.UP)

    def test_place_plane_overlap(self):
        self.service.place_plane(0, 5, Orientation.UP)
        # Try to place another plane that overlaps the first one (same head)
        with self.assertRaises(ValueError):
            self.service.place_plane(0, 5, Orientation.RIGHT)

    def test_random_placement(self):
        self.service.place_random_planes(3)
        self.assertEqual(len(self.board.planes), 3)


class TestGameService(unittest.TestCase):
    def setUp(self):
        self.human_board = Board(10, 10)
        self.comp_board = Board(10, 10)
        self.service = GameService(self.human_board, self.comp_board)

        # Place one plane on each board for testing
        self.human_board.place_plane(Plane(Point(0, 2), Orientation.UP))
        self.comp_board.place_plane(Plane(Point(0, 2), Orientation.UP))

    def test_human_shoot_hit(self):
        # Shoot at a body part of the computer's plane (Row 2, Col 2 is body for UP at 0,2)
        res = self.service.human_shoot(2, 2)
        self.assertEqual(res, 'HIT')

    def test_game_over(self):
        # Kill the only plane on computer board
        with self.assertRaises(GameOverException) as context:
            self.service.human_shoot(0, 2)  # Hit the head

        self.assertTrue("Human wins" in str(context.exception))


class TestAIService(unittest.TestCase):
    def setUp(self):
        self.board = Board(10, 10)
        self.ai = AIService(self.board)

    def test_make_move_hunt(self):
        # AI should return a valid coordinate
        x, y = self.ai.make_move()
        self.assertTrue(self.board.is_valid_position(x, y))

    def test_make_move_target_logic(self):
        # Simulate that AI hit something at 5,5
        self.ai.report_result(5, 5, 'HIT')

        # Next move should be a neighbor of 5,5 (e.g., 4,5; 6,5; 5,4; 5,6)
        x, y = self.ai.make_move()
        neighbors = [(4, 5), (6, 5), (5, 4), (5, 6)]
        self.assertIn((x, y), neighbors)

    def test_no_duplicate_moves(self):
        # Make AI fill the board (or try many moves)
        moves = set()
        for _ in range(100):
            move = self.ai.make_move()
            if move is None: break  # Board full
            self.assertNotIn(move, moves)
            moves.add(move)
            # Mark shot on board so AI knows it's taken
            self.board.shots[move[0]][move[1]] = CellState.MISS


if __name__ == '__main__':
    unittest.main()