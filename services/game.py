from src.domain.board import Board
from src.domain.cell_state import CellState


class GameOverException(Exception):
    pass


class GameService:
    def __init__(self, human_board: Board, computer_board: Board):
        self.human_board = human_board
        self.computer_board = computer_board

    def human_shoot(self, x: int, y: int) -> str:
        """
        Executes a shot from the Human player targeting the Computer's board.

        :param x: Target row.
        :param y: Target column.
        :return: Result of the shot ('MISS', 'HIT', 'KILL').
        :raises GameOverException: If the shot wins the game.
        :raises ValueError: If the shot is invalid.
        """
        result = self.computer_board.receive_shot(x, y)
        self.check_game_over(self.computer_board, "Human")
        return result

    def computer_shoot(self, x: int, y: int) -> str:
        """
        Executes a shot from the Computer targeting the Human's board.

        :param x: Target row.
        :param y: Target column.
        :return: Result of the shot.
        :raises GameOverException: If the shot wins the game.
        """
        result = self.human_board.receive_shot(x, y)
        self.check_game_over(self.human_board, "Computer")
        return result

    def check_game_over(self, board: Board, winner_name: str):
        """
        Checks if all planes on the given board are destroyed.

        :param board: The board to check.
        :param winner_name: The name of the player who fired the last shot.
        :raises GameOverException: If all planes are destroyed.
        """
        destroyed_count = 0
        for plane in board.planes:
            head = plane.get_head()
            if board.shots[head[0]][head[1]] == CellState.KILL:
                destroyed_count += 1

        if destroyed_count == len(board.planes):
            raise GameOverException(f"{winner_name} wins!")