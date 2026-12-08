from src.domain.cell_state import CellState
from src.domain.orientation import Orientation


class ConsoleUI:
    def __init__(self, game_service, ai_service, human_placement):
        self._game = game_service
        self._ai = ai_service
        self._placement = human_placement

    def start(self):
        print("=================================")
        print("   WELCOME TO PLANES!   ")
        print("=================================")
        print("The computer has placed its planes randomly.")

        # 1. Setup Phase
        self._setup_human_board()

        # 2. Game Phase
        while True:
            try:
                # Show boards at the start of each turn
                print("\n" + "=" * 40)
                print("YOUR BOARD (PLAYER):")
                self._print_board_ascii(self._game.human_board, hide_ships=False)

                print("\nENEMY BOARD (COMPUTER):")
                self._print_board_ascii(self._game.computer_board, hide_ships=True)
                print("=" * 40)

                # --- Human Turn ---
                print("\n>> YOUR TURN!")
                row_input = int(input("Row (1-10): "))
                col_input = int(input("Col (1-10): "))

                if not (1 <= row_input <= 10 and 1 <= col_input <= 10):
                    print("Invalid input! Please enter numbers between 1 and 10.")
                    continue

                x = row_input - 1
                y = col_input - 1

                res = self._game.human_shoot(x, y)
                print(f"You shot at ({row_input},{col_input}): {self._translate_result(res)}")

                # --- Computer Turn ---
                print("\n>> Computer is thinking...")
                cx, cy = self._ai.make_move()
                c_res = self._game.computer_shoot(cx, cy)
                self._ai.report_result(cx, cy, c_res)

                print(f"Computer shot at ({cx + 1},{cy + 1}): {self._translate_result(c_res)}")

            except Exception as e:
                # Check if game is over
                if "wins!" in str(e):
                    print("\n" + "!" * 30)
                    print(f"GAME OVER: {e}")
                    print("!" * 30)

                    # Finally show the full computer board
                    print("\nFinal Computer Board:")
                    self._print_board_ascii(self._game.computer_board, hide_ships=False)
                    break
                else:
                    print(f"Error: {e}")

    def _setup_human_board(self):
        print("\nYou must place your 3 planes.")
        count = 0
        while count < 3:
            # Show current board before placing, to see available space
            print(f"\n--- Placing Plane {count + 1}/3 ---")
            self._print_board_ascii(self._game.human_board, hide_ships=False)

            try:
                row_in = int(input("Head Row X (1-10): "))
                col_in = int(input("Head Col Y (1-10): "))

                if not (1 <= row_in <= 10 and 1 <= col_in <= 10):
                    raise ValueError("Coordinates must be between 1 and 10.")

                x = row_in - 1
                y = col_in - 1

                o_str = input("Orientation (UP, DOWN, LEFT, RIGHT): ").upper()

                orient_map = {
                    'UP': Orientation.UP,
                    'DOWN': Orientation.DOWN,
                    'LEFT': Orientation.LEFT,
                    'RIGHT': Orientation.RIGHT
                }

                if o_str not in orient_map:
                    raise ValueError("Unknown orientation. Use: UP, DOWN, LEFT, RIGHT.")

                orient = orient_map[o_str]

                self._placement.place_plane(x, y, orient)
                count += 1
                print("Plane placed successfully!")

            except Exception as e:
                print(f"Placement error: {e}")

        print("\nAll planes placed!")

    def _print_board_ascii(self, board, hide_ships=False):
        """
        Helper function that draws the matrix in the console.
        """
        rows = board.rows
        cols = board.cols

        # 1. Column header (1 2 3 ... 10)
        # Use string formatting for alignment
        header = "    " + " ".join([f"{i + 1}".ljust(2) for i in range(cols)])
        print(header)
        print("   " + "-" * (len(header) - 3))

        for r in range(rows):
            # 2. Row header (1, 2... 10 on the left)
            row_label = f"{r + 1}".rjust(2)  # Right align (e.g., " 1", "10")
            line = f"{row_label} |"

            for c in range(cols):
                state = board.grid[r][c]
                shot = board.shots[r][c]

                symbol = '.'  # Default symbol (water)

                # Display logic (priority shots -> then ships)
                if shot == CellState.MISS:
                    symbol = 'M'  # Miss
                elif shot == CellState.HIT:
                    symbol = 'H'  # Hit (body hit)
                elif shot == CellState.KILL:
                    symbol = 'K'  # Kill (head hit)
                elif shot == CellState.DESTROYED:
                    symbol = 'X'  # Destroyed (rest of plane dead)

                # If not shot here, decide whether to show the ship
                elif shot == CellState.EMPTY:
                    if not hide_ships:
                        if state == CellState.HEAD:
                            symbol = 'A'  # Plane Head
                        elif state == CellState.BODY:
                            symbol = 'B'  # Plane Body
                        else:
                            symbol = '.'  # Water
                    else:
                        symbol = '.'  # Hidden (looks like water)

                line += f" {symbol} "  # Add spaces for airy look

            print(line)

    def _translate_result(self, res):
        """Translates results to English for display."""
        if res == 'MISS': return "MISS (Air)"
        if res == 'HIT': return "HIT"
        if res == 'KILL': return "KILLED (Plane Head!)"
        return res