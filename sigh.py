import pygame
import random
import os

# ---------- Setup ----------
pygame.init()
WIDTH, HEIGHT = 400, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Flappy Bird")
clock = pygame.time.Clock()
FPS = 60

# Colors (used as fallback if images fail)
WHITE = (255, 255, 255)
GREEN = (0, 200, 0)
BLUE = (135, 206, 235)
BLACK = (0, 0, 0)

# Font
font = pygame.font.SysFont(None, 40)
small_font = pygame.font.SysFont(None, 28)

# ---------- Game variables ----------
bird_x = 80
bird_radius = 15
gravity = 0.5
jump_strength = -8

pipe_width = 60
pipe_gap = 150
base_pipe_speed = 3

# Highscore file
HIGHSCORE_FILE = "highscore.txt"

def load_highscore():
    try:
        if os.path.exists(HIGHSCORE_FILE):
            with open(HIGHSCORE_FILE, "r") as f:
                return int(f.read().strip() or 0)
    except Exception:
        pass
    return 0

def save_highscore(score):
    try:
        with open(HIGHSCORE_FILE, "w") as f:
            f.write(str(score))
    except Exception:
        pass

highscore = load_highscore()

# ---------- Images ----------
# Load images (will raise if missing) — you said you have them
bird_img = pygame.image.load("bird.png").convert_alpha()
pipe_img = pygame.image.load("pipe.png").convert_alpha()
bg_img = pygame.image.load("background.png").convert()

# Resize images to match game sizes
bird_img = pygame.transform.scale(bird_img, (bird_radius * 2, bird_radius * 2))

# Scale pipe image to full screen height once; we'll flip and blit parts of it for top/bottom
pipe_img = pygame.transform.scale(pipe_img, (pipe_width, HEIGHT))

# Scale background to screen size
bg_img = pygame.transform.scale(bg_img, (WIDTH, HEIGHT))


# ---------- Helpers ----------
def create_pipe():
    """Return (top_rect, bottom_rect) pair positioned at right edge."""
    height = random.randint(80, HEIGHT - pipe_gap - 80)
    top = pygame.Rect(WIDTH, 0, pipe_width, height)
    bottom = pygame.Rect(WIDTH, height + pipe_gap, pipe_width, HEIGHT - (height + pipe_gap))
    return (top, bottom)

def reset_game():
    """Return initial game state (bird_y, bird_velocity, pipes, score, pipe_speed)."""
    bird_y = HEIGHT // 2
    bird_velocity = 0
    pipes = [create_pipe()]  # list of (top, bottom)
    score = 0
    pipe_speed = base_pipe_speed
    return bird_y, bird_velocity, pipes, score, pipe_speed

# Initial state
state = "start"  # 'start', 'playing', 'game_over'
bird_y, bird_velocity, pipes, score, pipe_speed = reset_game()

# ---------- Main loop ----------
running = True
while running:
    clock.tick(FPS)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if state == "start":
                    state = "playing"
                    # give an initial small flap so the player doesn't immediately fall
                    bird_velocity = jump_strength
                elif state == "playing":
                    bird_velocity = jump_strength
                elif state == "game_over":
                    # restart game
                    bird_y, bird_velocity, pipes, score, pipe_speed = reset_game()
                    state = "playing"

    # ---------- Game logic ----------
    if state == "playing":
        # Bird physics
        bird_velocity += gravity
        bird_y += bird_velocity

        # Move pipes
        for top, bottom in pipes:
            top.x -= pipe_speed
            bottom.x -= pipe_speed

        # Add new pipe when last pipe reaches a threshold
        if pipes and pipes[-1][0].x < WIDTH - 200:
            pipes.append(create_pipe())

        # Remove off-screen pipes and increment score when they fully leave screen
        if pipes and pipes[0][0].right < 0:
            pipes.pop(0)
            score += 1
            # slightly increase speed for difficulty
            pipe_speed = base_pipe_speed + score * 0.05

        # Collision detection using rects
        bird_rect = pygame.Rect(
            bird_x - bird_radius,
            int(bird_y) - bird_radius,
            bird_radius * 2,
            bird_radius * 2,
        )

        for top, bottom in pipes:
            if bird_rect.colliderect(top) or bird_rect.colliderect(bottom):
                state = "game_over"
                if score > highscore:
                    highscore = score
                    save_highscore(highscore)
                break

        # If bird hits top or bottom bounds
        if bird_y - bird_radius <= 0 or bird_y + bird_radius >= HEIGHT:
            state = "game_over"
            if score > highscore:
                highscore = score
                save_highscore(highscore)

    # ---------- Drawing ----------
    # Background
    screen.blit(bg_img, (0, 0))

    # Draw pipes (use the same rects for collision; images are visual)
    # We'll use a flipped copy for the top pipes
    top_pipe_img_full = pygame.transform.flip(pipe_img, False, True)
    for top, bottom in pipes:
        # Top pipe: draw the flipped full-height image so only the top part shows within the top rect
        screen.blit(top_pipe_img_full, (top.x, top.bottom - pipe_img.get_height()))
        # Bottom pipe: draw pipe image starting at bottom.y
        screen.blit(pipe_img, (bottom.x, bottom.y))

    # Draw bird with rotation based on velocity
    # negative velocity -> tilt up; positive -> tilt down
    rotation = max(min(-bird_velocity * 3, 25), -25)  # limit rotation
    rotated_bird = pygame.transform.rotate(bird_img, rotation)
    bird_draw_rect = rotated_bird.get_rect(center=(bird_x, int(bird_y)))
    screen.blit(rotated_bird, bird_draw_rect)

    # UI overlays
    if state == "start":
        title = font.render("Flappy Bird - Endless", True, WHITE)
        instruction = small_font.render("Press SPACE to start. SPACE to flap.", True, WHITE)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 60))
        screen.blit(instruction, (WIDTH // 2 - instruction.get_width() // 2, HEIGHT // 2 - 20))
        hs_text = small_font.render(f"High score: {highscore}", True, WHITE)
        screen.blit(hs_text, (10, 10))
    elif state == "playing":
        score_text = font.render(str(score), True, WHITE)
        screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, 20))
        hs_text = small_font.render(f"High: {highscore}", True, WHITE)
        screen.blit(hs_text, (10, 10))
    elif state == "game_over":
        # Draw the final score and restart instruction
        game_over = font.render("Game Over", True, WHITE)
        score_text = small_font.render(f"Score: {score}", True, WHITE)
        hs_text = small_font.render(f"High score: {highscore}", True, WHITE)
        restart = small_font.render("Press SPACE to play again", True, WHITE)
        screen.blit(game_over, (WIDTH // 2 - game_over.get_width() // 2, HEIGHT // 2 - 60))
        screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, HEIGHT // 2 - 15))
        screen.blit(hs_text, (WIDTH // 2 - hs_text.get_width() // 2, HEIGHT // 2 + 10))
        screen.blit(restart, (WIDTH // 2 - restart.get_width() // 2, HEIGHT // 2 + 50))

    pygame.display.update()

pygame.quit()
