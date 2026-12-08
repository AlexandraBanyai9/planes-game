import pygame
import sys
from src.domain.cell_state import CellState
from src.domain.orientation import Orientation
from src.domain.plane import Plane
from src.domain.point import Point

# --- GRAPHIC CONSTANTS ---
CELL_SIZE = 35
MARGIN = 2
OFFSET_X = 50
OFFSET_Y = 100
WIDTH = 900
HEIGHT = 650  # Am mărit puțin înălțimea ferestrei pentru a avea loc jos

# Colors (R, G, B)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
BLUE = (100, 149, 237)  # Miss / Air
ORANGE = (255, 165, 0)  # Hit / Body
RED = (220, 20, 60)  # Kill / Head / Error Messages
DARK_RED = (139, 0, 0)  # Destroyed Body
GREEN = (34, 139, 34)  # Human Plane (Visible)
YELLOW = (255, 255, 0)  # Highlight / Ghost Plane


class PyGameUI:
    def __init__(self, game_service, ai_service, placement_service):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Planes Game - Assignment 11")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 20)
        self.title_font = pygame.font.SysFont("Arial", 28, bold=True)

        self.game = game_service
        self.ai = ai_service
        self.placement = placement_service

        # GAME STATE: 'SETUP' (placing planes) or 'PLAY' (shooting)
        self.state = 'SETUP'
        self.planes_to_place = 3
        # Orientation for the manual placement phase
        self.current_orientation = Orientation.UP

        self.game_over = False
        self.winner_msg = ""

        # --- Error / Info Message System ---
        self.message = ""  # The text to display
        self.message_timer = 0  # How long to display it (in frames)
        self.message_color = BLACK  # Default color

    def show_message(self, text, color=BLACK, duration=120):
        """
        Sets a temporary message to be displayed on the screen.
        Duration is in frames (60 frames = approx 1 second).
        """
        self.message = text
        self.message_color = color
        self.message_timer = duration

    def draw_grid(self, board, start_x, start_y, hide_ships=False, title=""):
        """Draws a 10x10 grid with appropriate colors."""
        # Draw Title
        txt = self.font.render(title, True, BLACK)
        self.screen.blit(txt, (start_x, start_y - 30))

        for r in range(board.rows):
            for c in range(board.cols):
                # Calculate screen position for this cell
                rect_x = start_x + c * (CELL_SIZE + MARGIN)
                rect_y = start_y + r * (CELL_SIZE + MARGIN)
                rect = pygame.Rect(rect_x, rect_y, CELL_SIZE, CELL_SIZE)

                color = GRAY
                state = board.grid[r][c]  # Where ships are
                shot = board.shots[r][c]  # Where shots are

                # Determine color based on shot history
                if shot == CellState.MISS:
                    color = BLUE
                elif shot == CellState.HIT:
                    color = ORANGE
                elif shot == CellState.KILL:
                    color = RED
                elif shot == CellState.DESTROYED:
                    color = DARK_RED
                # If no shot, show ships only if it's the player's board
                elif not hide_ships and shot == CellState.EMPTY:
                    if state == CellState.HEAD:
                        color = (0, 255, 0)  # Brighter Green for head
                    elif state == CellState.BODY:
                        color = GREEN

                pygame.draw.rect(self.screen, color, rect)
                pygame.draw.rect(self.screen, BLACK, rect, 1)  # Border

    def draw_ghost_plane(self, mouse_pos):
        """
        Draws the outline of the plane under the mouse cursor during SETUP.
        """
        if self.state != 'SETUP': return

        mx, my = mouse_pos
        start_x, start_y = OFFSET_X, OFFSET_Y  # Player's board (Left)

        # Convert mouse pixels to grid coordinates
        col = (mx - start_x) // (CELL_SIZE + MARGIN)
        row = (my - start_y) // (CELL_SIZE + MARGIN)

        # Only draw if mouse is inside the grid
        if 0 <= row < 10 and 0 <= col < 10:
            temp_plane = Plane(Point(row, col), self.current_orientation)
            cells = temp_plane.get_occupied_cells()

            for c in cells:
                # Only draw parts that are inside the board
                if 0 <= c.x < 10 and 0 <= c.y < 10:
                    px = start_x + c.y * (CELL_SIZE + MARGIN)
                    py = start_y + c.x * (CELL_SIZE + MARGIN)
                    ghost_rect = pygame.Rect(px, py, CELL_SIZE, CELL_SIZE)
                    pygame.draw.rect(self.screen, YELLOW, ghost_rect, 3)

    def handle_input(self):
        """Handles Mouse and Keyboard events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.game_over: return

                mx, my = pygame.mouse.get_pos()

                # === SETUP PHASE ===
                if self.state == 'SETUP':
                    # Right Click -> Rotate Plane
                    if event.button == 3:
                        opts = [Orientation.UP, Orientation.RIGHT, Orientation.DOWN, Orientation.LEFT]
                        idx = opts.index(self.current_orientation)
                        self.current_orientation = opts[(idx + 1) % 4]
                        self.show_message(f"Rotated to: {self.current_orientation.name}", BLACK, 60)

                    # Left Click -> Place Plane
                    elif event.button == 1:
                        rel_x = mx - OFFSET_X
                        rel_y = my - OFFSET_Y
                        c = rel_x // (CELL_SIZE + MARGIN)
                        r = rel_y // (CELL_SIZE + MARGIN)

                        if 0 <= r < 10 and 0 <= c < 10:
                            try:
                                self.placement.place_plane(r, c, self.current_orientation)
                                self.planes_to_place -= 1
                                self.show_message("Plane placed successfully!", GREEN, 60)

                                if self.planes_to_place == 0:
                                    self.state = 'PLAY'
                                    self.show_message("Setup finished! Game starts.", GREEN, 180)
                                    print("Setup finished! Game starts.")
                            except ValueError as e:
                                print(f"Cannot place here: {e}")
                                self.show_message(str(e), RED, 120)

                # === PLAY PHASE ===
                elif self.state == 'PLAY':
                    # Player clicks on Computer Board (Right side)
                    enemy_start_x = OFFSET_X + 450
                    enemy_start_y = OFFSET_Y

                    rel_x = mx - enemy_start_x
                    rel_y = my - enemy_start_y

                    c = rel_x // (CELL_SIZE + MARGIN)
                    r = rel_y // (CELL_SIZE + MARGIN)

                    if 0 <= r < 10 and 0 <= c < 10 and event.button == 1:
                        try:
                            # 1. Human shoots
                            res = self.game.human_shoot(r, c)
                            print(f"You shot at ({r}, {c}): {res}")

                            # Feedback vizual
                            if res == 'MISS':
                                self.show_message("MISS!", BLUE, 60)
                            elif res == 'HIT':
                                self.show_message("HIT!", ORANGE, 60)
                            elif res == 'KILL':
                                self.show_message("PLANE DESTROYED!", RED, 120)

                            # 2. Computer response
                            ar, ac = self.ai.make_move()
                            ares = self.game.computer_shoot(ar, ac)
                            self.ai.report_result(ar, ac, ares)
                            print(f"Computer shot at ({ar}, {ac}): {ares}")

                        except Exception as e:
                            msg = str(e)
                            if "wins!" in msg:
                                self.game_over = True
                                self.winner_msg = msg
                            elif "Already shot" in msg:
                                self.show_message("You already shot there!", RED, 60)

    def start(self):
        """Main Game Loop."""
        while True:
            self.handle_input()
            self.screen.fill(WHITE)

            # --- Text Rendering Logic ---

            # 1. Permanent Status Info (Up)
            if self.state == 'SETUP':
                info = f"Setup Phase: Place {self.planes_to_place} planes. Left Click=Place, Right Click=Rotate."
                msg = self.font.render(info, True, BLACK)
                self.screen.blit(msg, (OFFSET_X, 20))

                orient_msg = self.font.render(f"Orientation: {self.current_orientation.name}", True, RED)
                self.screen.blit(orient_msg, (OFFSET_X, 50))

            elif self.game_over:
                msg = self.title_font.render(self.winner_msg, True, (255, 0, 255))
                self.screen.blit(msg, (WIDTH // 2 - 100, 20))
            else:
                msg = self.font.render("Game On! Shoot at the Enemy Board (Right).", True, BLACK)
                self.screen.blit(msg, (WIDTH // 2 - 150, 20))

            # Draw Player Board (Left)
            self.draw_grid(self.game.human_board, OFFSET_X, OFFSET_Y,
                           hide_ships=False, title="You (Player)")

            # Draw Computer Board (Right)
            if self.state == 'PLAY' or self.game_over:
                enemy_x = OFFSET_X + 450
                is_hidden = not self.game_over
                self.draw_grid(self.game.computer_board, enemy_x, OFFSET_Y,
                               hide_ships=is_hidden, title="Computer (Enemy)")

            # 2. Temporary Message (Errors / Feedback) - ACUM JOS, SUB MATRICE
            if self.message_timer > 0:
                temp_txt = self.font.render(self.message, True, self.message_color)

                # Calculăm poziția Y: Offset Tabla + Înălțime Tabla + Margine
                grid_height = 10 * (CELL_SIZE + MARGIN)
                msg_y = OFFSET_Y + grid_height + 20

                self.screen.blit(temp_txt, (OFFSET_X, msg_y))
                self.message_timer -= 1

            # Draw Ghost Plane
            if self.state == 'SETUP':
                self.draw_ghost_plane(pygame.mouse.get_pos())

            pygame.display.flip()
            self.clock.tick(60)