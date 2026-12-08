from src.domain.board import Board
from src.services.game import GameService
from src.services.placement import PlacementService
from src.services.ai_service import AIService
from src.ui.gui import PyGameUI
from src.ui.ui import ConsoleUI


def main():
    # 1. Initialize Components
    human_board = Board(10, 10)
    comp_board = Board(10, 10)

    # Services
    place_human = PlacementService(human_board)
    place_comp = PlacementService(comp_board)
    game_service = GameService(human_board, comp_board)
    ai_service = AIService(human_board)  # AI needs access to human board to know where to shoot

    # 2. Setup Computer Board
    try:
        place_comp.place_random_planes(3)
    except Exception as e:
        print(f"Critical Error during setup: {e}")
        return

    # 3. Choose Interface
    print("=== PLANES GAME ===")
    print("Choose Interface:")
    print("1. Console")
    print("2. GUI (PyGame)")

    choice = input("> ")

    if choice == "2":
        ui = PyGameUI(game_service, ai_service, place_human)
        ui.start()
    else:
        ui = ConsoleUI(game_service, ai_service, place_human)
        ui.start()


if __name__ == "__main__":
    main()