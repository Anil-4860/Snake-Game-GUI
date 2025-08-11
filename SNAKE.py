"""
Colorful Snake Game 

How to run:
1. Install pygame: pip install pygame


This file contains a complete, commented implementation of the classic Snake game using pygame.
Each logical step is explained in comments above the relevant code.
"""

import random
import sys
import pygame


# Window size (width x height) in pixels
WINDOW_WIDTH = 640
WINDOW_HEIGHT = 480

# Size of one grid cell (snake and food move on a grid)
CELL_SIZE = 20

# Compute number of grid cells horizontally and vertically
GRID_WIDTH = WINDOW_WIDTH // CELL_SIZE
GRID_HEIGHT = WINDOW_HEIGHT // CELL_SIZE

# Frames per second (base speed)
BASE_FPS = 10
# How much to increase FPS when snake eats food
SPEED_INCREMENT = 0.5

# Colors (RGB tuples). We'll pick bright, contrasting colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
# Some colorful options for snake and food to cycle through
COLOR_PALETTE = [
    (239, 71, 111),  # pink/red
    (255, 209, 102), # warm yellow
    (6, 214, 160),   # mint green
    (17, 138, 178),  # teal
    (7, 59, 76),     # deep teal
    (131, 56, 236),  # purple
    (255, 119, 119), # light red
]

# Font sizes
SCORE_FONT_SIZE = 20
GAME_OVER_FONT_SIZE = 48

# Direction vectors for convenience
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)


# GAME HELPERS


def random_food_position(snake):
    """Return a random (x, y) position on the grid that is not occupied by the snake.
    We use the grid coordinates (0..GRID_WIDTH-1, 0..GRID_HEIGHT-1).
    """
    while True:
        pos = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
        if pos not in snake:
            return pos


def draw_rect_on_grid(surface, color, grid_pos):
    """Draw a rectangle representing one grid cell.
    Convert grid coordinates to pixel coordinates and draw a rectangle.
    """
    x, y = grid_pos
    rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
    pygame.draw.rect(surface, color, rect)



# MAIN GAME CLASS
class SnakeGame:
    def __init__(self):
        """Initialize pygame, window, fonts, and game variables."""
        pygame.init()
        # Create the main window / screen
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Colorful Snake")

        # Clock object to control frame rate
        self.clock = pygame.time.Clock()

        # Fonts for score and game over text
        self.score_font = pygame.font.SysFont(None, SCORE_FONT_SIZE)
        self.game_over_font = pygame.font.SysFont(None, GAME_OVER_FONT_SIZE)

        # Initialize/reset the game state
        self.reset_game()

    def reset_game(self):
        """Set or reset all dynamic game state variables to their starting values."""
        # Start the snake in the middle of the grid, length 3
        mid_x = GRID_WIDTH // 2
        mid_y = GRID_HEIGHT // 2
        self.snake = [(mid_x, mid_y), (mid_x - 1, mid_y), (mid_x - 2, mid_y)]

        # Starting direction: RIGHT
        self.direction = RIGHT
        # Buffer for next direction to avoid reversing directly into itself
        self.next_direction = RIGHT

        # Place the first food somewhere random (not on the snake)
        self.food = random_food_position(self.snake)

        # Score starts at zero
        self.score = 0

        # Use base FPS, will increase as we eat
        self.fps = BASE_FPS

        # Choose a color index for snake and food; we'll cycle colors when eating
        self.snake_color_index = 0
        self.food_color_index = 2

        # Flag to indicate game over
        self.game_over = False

    def handle_events(self):
        """Process pygame events (keyboard, window close). Update next direction based on keys.
        We avoid an immediate 180-degree turn by checking opposite directions.
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_w):
                    if self.direction != DOWN:  # prevent reversing
                        self.next_direction = UP
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    if self.direction != UP:
                        self.next_direction = DOWN
                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    if self.direction != RIGHT:
                        self.next_direction = LEFT
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    if self.direction != LEFT:
                        self.next_direction = RIGHT
                elif event.key == pygame.K_r and self.game_over:
                    # Press R to restart after game over
                    self.reset_game()

    def update(self):
        """Advance the game state by one step: move the snake, check collisions, eat food."""
        if self.game_over:
            return

        # Apply the buffered direction
        self.direction = self.next_direction

        # Compute new head position by adding direction vector
        head_x, head_y = self.snake[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)

        # Check wall collisions
        if (
            new_head[0] < 0
            or new_head[0] >= GRID_WIDTH
            or new_head[1] < 0
            or new_head[1] >= GRID_HEIGHT
        ):
            self.game_over = True
            return

        # Check self-collision (the new head can't be on any of the current snake segments)
        if new_head in self.snake:
            self.game_over = True
            return

        # Insert new head (snake moves forward)
        self.snake.insert(0, new_head)

        # Check if we ate food
        if new_head == self.food:
            # Increase score, pick new food, and slightly increase speed
            self.score += 1
            self.food = random_food_position(self.snake)
            self.fps += SPEED_INCREMENT

            # Cycle colors to keep visuals lively
            self.snake_color_index = (self.snake_color_index + 1) % len(COLOR_PALETTE)
            self.food_color_index = (self.food_color_index + 2) % len(COLOR_PALETTE)

            # We do NOT remove the tail segment — snake grows by 1
        else:
            # Remove the tail segment to keep the snake length same
            self.snake.pop()

    def draw_grid_background(self):
        """Optionally draw a subtle checkerboard background for clarity.
        We won't use strong colors here so the snake/food remain prominent.
        """
        # Slightly different shade for alternating cells
        shade1 = (240, 240, 240)
        shade2 = (225, 225, 225)

        for x in range(GRID_WIDTH):
            for y in range(GRID_HEIGHT):
                rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                color = shade1 if (x + y) % 2 == 0 else shade2
                pygame.draw.rect(self.screen, color, rect)

    def draw(self):
        """Render everything: background, food, snake, score, and game over text if needed."""
        # Fill the screen with white first
        self.screen.fill(WHITE)

        # Draw an unobtrusive grid background
        self.draw_grid_background()

        # Draw food with a bright color and a little inner shine to look nicer
        food_color = COLOR_PALETTE[self.food_color_index]
        draw_rect_on_grid(self.screen, food_color, self.food)
        # inner shine: smaller white rect centered in the food cell
        shine_rect = pygame.Rect(
            self.food[0] * CELL_SIZE + CELL_SIZE // 6,
            self.food[1] * CELL_SIZE + CELL_SIZE // 6,
            CELL_SIZE * 2 // 3,
            CELL_SIZE * 2 // 3,
        )
        pygame.draw.rect(self.screen, WHITE, shine_rect)

        # Draw the snake: head is larger / highlighted
        head_color = COLOR_PALETTE[(self.snake_color_index + 1) % len(COLOR_PALETTE)]
        body_color = COLOR_PALETTE[self.snake_color_index]

        # Draw the body (skip head index 0 for now)
        for segment in self.snake[1:]:
            draw_rect_on_grid(self.screen, body_color, segment)

        # Draw the head with a border to make it pop
        head = self.snake[0]
        head_rect = pygame.Rect(head[0] * CELL_SIZE, head[1] * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(self.screen, head_color, head_rect)
        pygame.draw.rect(self.screen, BLACK, head_rect, 2)  # border

        # Draw the score on the top-left
        score_surf = self.score_font.render(f"Score: {self.score}", True, BLACK)
        self.screen.blit(score_surf, (8, 8))

        # If game over, overlay a translucent panel and show message
        if self.game_over:
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 120))  # translucent black
            self.screen.blit(overlay, (0, 0))

            msg = "Game Over"
            msg_surf = self.game_over_font.render(msg, True, WHITE)
            msg_rect = msg_surf.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 30))
            self.screen.blit(msg_surf, msg_rect)

            sub = "Press R to restart"
            sub_surf = self.score_font.render(sub, True, WHITE)
            sub_rect = sub_surf.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 20))
            self.screen.blit(sub_surf, sub_rect)

        # Flip the display to show what we've drawn this frame
        pygame.display.flip()

    def run(self):
        """Main game loop. Runs until the window is closed.
        We control timing using clock.tick(self.fps) so fps adapts when snake eats food.
        """
        while True:
            # 1) Event handling
            self.handle_events()

            # 2) Update game state
            self.update()

            # 3) Draw everything
            self.draw()

            # 4) Cap frame rate using current fps
            self.clock.tick(self.fps)



# ENTRY POINT
if __name__ == "__main__":
    # Create and run the game
    game = SnakeGame()
    game.run()
