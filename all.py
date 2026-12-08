
import pygame
import math
import random

pygame.init()

WIDTH = 1000
HEIGHT = 700

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("2D Basketball Game")
clock = pygame.time.Clock()

# Colors
BACKGROUND = (35, 35, 35)
COURT = (190, 120, 55)
WHITE = (255, 255, 255)
BLUE = (25, 90, 210)
RED = (210, 35, 35)
SKIN = (230, 180, 140)
BLACK = (20, 20, 20)
ORANGE = (255, 130, 0)
SEAT = (55, 55, 55)
YELLOW = (255, 220, 0)

AUDIENCE_COLORS = [
    (255, 0, 0), (0, 100, 255), (255, 220, 0),
    (0, 180, 80), (180, 0, 200), (255, 120, 0)
]

font = pygame.font.SysFont("Arial", 28, bold=True)
small_font = pygame.font.SysFont("Arial", 18, bold=True)
timer_font = pygame.font.SysFont("Arial", 25, bold=True)
large_font = pygame.font.SysFont("Arial", 48, bold=True)

# Player positions
blue1_x, blue1_y = 300, 250
blue2_x, blue2_y = 350, 450
red1_x, red1_y = 650, 250
red2_x, red2_y = 700, 450

speed = 5
selected_player = 1

blue_score = 0
red_score = 0

# Game timer
GAME_DURATION = 120
start_time = pygame.time.get_ticks()
game_over = False

# Dribbling animation
dribble_phase = 0

# Shooting variables
shot_active = False
shot_phase = "flight"
shot_progress = 0
shot_drop_progress = 0

shot_x = 0
shot_y = 0
shot_start_x = 0
shot_start_y = 0
shot_target_x = 0
shot_target_y = 350
shot_team = None
shot_offset = 0

# Defense variables
defense_speed = 2.2
steal_distance = 32
steal_cooldown = 0
steal_message = ""
steal_message_time = 0


def draw_audience():
    pygame.draw.rect(screen, SEAT, (5, 130, 90, 420))
    pygame.draw.rect(screen, SEAT, (905, 130, 90, 420))
    pygame.draw.rect(screen, SEAT, (120, 625, 760, 70))

    for y in (180, 330, 480):
        pygame.draw.line(screen, (100, 100, 100),
                         (5, y), (95, y), 2)
        pygame.draw.line(screen, (100, 100, 100),
                         (905, y), (995, y), 2)

    pygame.draw.line(screen, (100, 100, 100),
                     (120, 660), (880, 660), 2)

    side_positions = [
        (35, 160), (70, 310), (35, 460),
        (930, 160), (965, 310), (930, 460)
    ]

    bottom_positions = [
        (190, 645), (300, 645), (410, 645),
        (520, 645), (630, 645), (740, 645), (830, 645)
    ]

    for index, (x, y) in enumerate(side_positions + bottom_positions):
        color = AUDIENCE_COLORS[index % len(AUDIENCE_COLORS)]

        pygame.draw.circle(screen, SKIN, (x, y), 7)
        pygame.draw.rect(screen, color, (x - 7, y + 7, 14, 18),
                         border_radius=4)
        pygame.draw.line(screen, SKIN, (x - 6, y + 12),
                         (x - 12, y + 20), 3)
        pygame.draw.line(screen, SKIN, (x + 6, y + 12),
                         (x + 12, y + 20), 3)


def draw_player(x, y, color, number, selected=False):
    pygame.draw.ellipse(screen, (80, 65, 50),
                        (x - 20, y + 32, 40, 10))

    # Legs and shoes
    pygame.draw.line(screen, BLACK, (x - 7, y + 15),
                     (x - 12, y + 40), 7)
    pygame.draw.line(screen, BLACK, (x + 7, y + 15),
                     (x + 12, y + 40), 7)

    pygame.draw.ellipse(screen, BLACK, (x - 20, y + 35, 17, 8))
    pygame.draw.ellipse(screen, BLACK, (x + 5, y + 35, 17, 8))

    # Arms
    pygame.draw.line(screen, SKIN, (x - 12, y - 10),
                     (x - 27, y + 8), 7)
    pygame.draw.line(screen, SKIN, (x + 12, y - 10),
                     (x + 27, y + 8), 7)

    # Jersey
    pygame.draw.rect(screen, color, (x - 15, y - 18, 30, 38),
                     border_radius=5)

    number_text = small_font.render(str(number), True, WHITE)
    screen.blit(number_text,
                (x - number_text.get_width() // 2, y - 10))

    # Head
    pygame.draw.circle(screen, SKIN, (x, y - 30), 13)
    pygame.draw.arc(screen, BLACK, (x - 12, y - 43, 24, 20),
                    0, math.pi, 4)

    pygame.draw.circle(screen, BLACK, (x - 5, y - 31), 2)
    pygame.draw.circle(screen, BLACK, (x + 5, y - 31), 2)

    if selected:
        pygame.draw.circle(screen, WHITE, (x, y - 30), 23, 2)


def draw_ball(x, y):
    x = int(x)
    y = int(y)

    pygame.draw.ellipse(screen, (90, 70, 45),
                        (x - 13, y + 10, 27, 7))

    pygame.draw.circle(screen, ORANGE, (x, y), 14)
    pygame.draw.circle(screen, BLACK, (x, y), 14, 2)

    pygame.draw.line(screen, BLACK, (x - 12, y),
                     (x + 12, y), 2)

    pygame.draw.arc(screen, BLACK, (x - 6, y - 13, 12, 26),
                    -math.pi / 2, math.pi / 2, 2)


def draw_net(center):
    top_y = 350
    bottom_y = 395

    top_width = 34
    bottom_width = 20

    top_left = center - top_width // 2
    top_right = center + top_width // 2
    bottom_left = center - bottom_width // 2
    bottom_right = center + bottom_width // 2

    pygame.draw.line(screen, WHITE, (top_left, top_y),
                     (bottom_left, bottom_y), 2)

    pygame.draw.line(screen, WHITE, (top_right, top_y),
                     (bottom_right, bottom_y), 2)

    for i in range(7):
        top_x = top_left + i * top_width / 6
        bottom_x = bottom_left + i * bottom_width / 6

        pygame.draw.line(screen, WHITE,
                         (int(top_x), top_y),
                         (int(bottom_x), bottom_y), 2)

    for i in range(1, 6):
        ratio = i / 6

        y = top_y + ratio * (bottom_y - top_y)
        left_x = top_left + ratio * (bottom_left - top_left)
        right_x = top_right + ratio * (bottom_right - top_right)

        pygame.draw.line(screen, WHITE,
                         (int(left_x), int(y)),
                         (int(right_x), int(y)), 2)


def draw_basket(left=True):
    if left:
        pygame.draw.line(screen, BLACK, (70, 350),
                         (95, 350), 8)

        pygame.draw.rect(screen, WHITE, (95, 300, 8, 100), 3)
        pygame.draw.rect(screen, WHITE, (97, 330, 5, 35), 2)

        pygame.draw.ellipse(screen, (190, 75, 0),
                            (104, 341, 39, 12), 5)

        pygame.draw.ellipse(screen, ORANGE,
                            (104, 338, 39, 12), 3)

        draw_net(123)

    else:
        pygame.draw.line(screen, BLACK, (905, 350),
                         (930, 350), 8)

        pygame.draw.rect(screen, WHITE, (897, 300, 8, 100), 3)
        pygame.draw.rect(screen, WHITE, (898, 330, 5, 35), 2)

        pygame.draw.ellipse(screen, (190, 75, 0),
                            (858, 341, 39, 12), 5)

        pygame.draw.ellipse(screen, ORANGE,
                            (858, 338, 39, 12), 3)

        draw_net(877)


def draw_court():
    screen.fill(BACKGROUND)
    draw_audience()

    pygame.draw.rect(screen, COURT, (100, 80, 800, 540))
    pygame.draw.rect(screen, WHITE, (100, 80, 800, 540), 5)

    # Wooden floor lines
    for x in range(130, 900, 50):
        pygame.draw.line(screen, (165, 100, 45),
                         (x, 82), (x, 618), 1)

    # Center line and circle
    pygame.draw.line(screen, WHITE, (500, 80), (500, 620), 3)
    pygame.draw.circle(screen, WHITE, (500, 350), 75, 3)
    pygame.draw.circle(screen, WHITE, (500, 350), 8)

    # Key areas
    pygame.draw.rect(screen, WHITE, (100, 230, 150, 240), 3)
    pygame.draw.rect(screen, WHITE, (750, 230, 150, 240), 3)

    # Three-point lines
    pygame.draw.arc(screen, WHITE, (40, 170, 320, 360),
                    -math.pi / 2, math.pi / 2, 3)

    pygame.draw.arc(screen, WHITE, (640, 170, 320, 360),
                    math.pi / 2, 3 * math.pi / 2, 3)

    draw_basket(left=True)
    draw_basket(left=False)


def draw_scoreboard(remaining_time):
    pygame.draw.rect(screen, BLACK, (300, 15, 400, 55),
                     border_radius=10)

    score_text = font.render(
        f"BLUE  {blue_score} - {red_score}  RED",
        True, WHITE
    )

    screen.blit(score_text, (320, 27))

    minutes = remaining_time // 60
    seconds = remaining_time % 60

    timer_text = timer_font.render(
        f"{minutes:02d}:{seconds:02d}",
        True, YELLOW
    )

    screen.blit(timer_text, (590, 29))


def get_selected_player():
    if selected_player == 1:
        return blue1_x, blue1_y

    elif selected_player == 2:
        return blue2_x, blue2_y

    elif selected_player == 3:
        return red1_x, red1_y

    else:
        return red2_x, red2_y


def draw_dribbling_ball():
    global dribble_phase

    player_x, player_y = get_selected_player()

    keys = pygame.key.get_pressed()

    moving = (
        keys[pygame.K_UP] or
        keys[pygame.K_DOWN] or
        keys[pygame.K_LEFT] or
        keys[pygame.K_RIGHT]
    )

    if moving:
        dribble_phase += 0.18
    else:
        dribble_phase += 0.10

    bounce = (1 - math.cos(dribble_phase)) * 16

    ball_y = player_y + 15 + bounce

    if selected_player in (1, 2):
        ball_x = player_x + 30
    else:
        ball_x = player_x - 30

    draw_ball(ball_x, ball_y)


# Opponent defense
def move_opponents():
    global blue1_x, blue1_y, blue2_x, blue2_y
    global red1_x, red1_y, red2_x, red2_y
    global selected_player, steal_cooldown
    global steal_message, steal_message_time

    player_x, player_y = get_selected_player()

    # Find the defending team
    if selected_player in (1, 2):
        defenders = [
            (3, red1_x, red1_y),
            (4, red2_x, red2_y)
        ]
    else:
        defenders = [
            (1, blue1_x, blue1_y),
            (2, blue2_x, blue2_y)
        ]

    # Move defenders toward the ball carrier
    for number, x, y in defenders:

        if number == defenders[0][0]:
            target_y = player_y - 35
        else:
            target_y = player_y + 35

        dx = player_x - x
        dy = target_y - y

        distance = math.hypot(dx, dy)

        if distance > 5:
            x += (dx / distance) * defense_speed
            y += (dy / distance) * defense_speed

        x = max(125, min(x, 875))
        y = max(125, min(y, 575))

        if number == 1:
            blue1_x, blue1_y = x, y
        elif number == 2:
            blue2_x, blue2_y = x, y
        elif number == 3:
            red1_x, red1_y = x, y
        elif number == 4:
            red2_x, red2_y = x, y

    # Check the closest defender
    closest_defender = min(
        defenders,
        key=lambda defender: math.hypot(
            player_x - defender[1],
            player_y - defender[2]
        )
    )

    defender_number = closest_defender[0]

    if defender_number == 1:
        defender_x, defender_y = blue1_x, blue1_y
    elif defender_number == 2:
        defender_x, defender_y = blue2_x, blue2_y
    elif defender_number == 3:
        defender_x, defender_y = red1_x, red1_y
    else:
        defender_x, defender_y = red2_x, red2_y

    distance = math.hypot(
        player_x - defender_x,
        player_y - defender_y
    )

    # Steal the ball
    if distance < steal_distance and steal_cooldown <= 0:
        selected_player = defender_number

        steal_cooldown = 2.0
        steal_message = "BALL STOLEN!"
        steal_message_time = 1.5


def draw_steal_message():
    if steal_message_time > 0:
        message = font.render(steal_message, True, YELLOW)

        screen.blit(
            message,
            (WIDTH // 2 - message.get_width() // 2, 85)
        )


def draw_game_over():
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 210))
    screen.blit(overlay, (0, 0))

    title = large_font.render("GAME OVER", True, YELLOW)
    screen.blit(
        title,
        (WIDTH // 2 - title.get_width() // 2, 190)
    )

    if blue_score > red_score:
        result = "BLUE TEAM WINS!"
        result_color = BLUE
    elif red_score > blue_score:
        result = "RED TEAM WINS!"
        result_color = RED
    else:
        result = "IT'S A DRAW!"
        result_color = YELLOW

    result_text = font.render(result, True, result_color)
    screen.blit(
        result_text,
        (WIDTH // 2 - result_text.get_width() // 2, 280)
    )

    final_score = large_font.render(
        f"{blue_score}  -  {red_score}",
        True, WHITE
    )

    screen.blit(
        final_score,
        (WIDTH // 2 - final_score.get_width() // 2, 340)
    )

    restart_text = font.render(
        "Press R to Play Again", True, WHITE
    )

    quit_text = font.render(
        "Press ESC to Quit", True, WHITE
    )

    screen.blit(
        restart_text,
        (WIDTH // 2 - restart_text.get_width() // 2, 440)
    )

    screen.blit(
        quit_text,
        (WIDTH // 2 - quit_text.get_width() // 2, 490)
    )


def restart_game():
    global blue_score, red_score
    global blue1_x, blue1_y, blue2_x, blue2_y
    global red1_x, red1_y, red2_x, red2_y
    global start_time, game_over
    global shot_active, shot_progress, shot_drop_progress
    global shot_phase, selected_player, dribble_phase
    global shot_x, shot_y, shot_offset, shot_team
    global steal_cooldown, steal_message, steal_message_time

    blue_score = 0
    red_score = 0

    blue1_x, blue1_y = 300, 250
    blue2_x, blue2_y = 350, 450
    red1_x, red1_y = 650, 250
    red2_x, red2_y = 700, 450

    selected_player = 1
    dribble_phase = 0

    shot_active = False
    shot_progress = 0
    shot_drop_progress = 0
    shot_phase = "flight"

    shot_x = 0
    shot_y = 0
    shot_offset = 0
    shot_team = None

    steal_cooldown = 0
    steal_message = ""
    steal_message_time = 0

    start_time = pygame.time.get_ticks()
    game_over = False


running = True

while running:

    delta_time = clock.tick(60) / 1000

    # Calculate remaining game time
    elapsed_time = (pygame.time.get_ticks() - start_time) // 1000
    remaining_time = max(0, GAME_DURATION - elapsed_time)

    if remaining_time == 0:
        game_over = True

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if game_over and event.key == pygame.K_r:
                restart_game()

            elif game_over and event.key == pygame.K_ESCAPE:
                running = False

            if not game_over:

                if event.key == pygame.K_1:
                    selected_player = 1

                elif event.key == pygame.K_2:
                    selected_player = 2

                elif event.key == pygame.K_3:
                    selected_player = 3

                elif event.key == pygame.K_4:
                    selected_player = 4

                # Shoot the ball
                elif event.key == pygame.K_SPACE and not shot_active:

                    if selected_player == 1:
                        shot_start_x = blue1_x + 30
                        shot_start_y = blue1_y + 15
                        shot_target_x = 877
                        shot_team = "blue"

                    elif selected_player == 2:
                        shot_start_x = blue2_x + 30
                        shot_start_y = blue2_y + 15
                        shot_target_x = 877
                        shot_team = "blue"

                    elif selected_player == 3:
                        shot_start_x = red1_x - 30
                        shot_start_y = red1_y + 15
                        shot_target_x = 123
                        shot_team = "red"

                    else:
                        shot_start_x = red2_x - 30
                        shot_start_y = red2_y + 15
                        shot_target_x = 123
                        shot_team = "red"

                    distance = abs(shot_target_x - shot_start_x)
                    accuracy_range = 12 + distance * 0.035

                    shot_offset = random.uniform(
                        -accuracy_range, accuracy_range
                    )

                    shot_target_y = 350 + shot_offset

                    shot_progress = 0
                    shot_drop_progress = 0
                    shot_phase = "flight"
                    shot_active = True

    # Update defense cooldown and message
    if steal_cooldown > 0:
        steal_cooldown = max(0, steal_cooldown - delta_time)

    if steal_message_time > 0:
        steal_message_time = max(0, steal_message_time - delta_time)

    keys = pygame.key.get_pressed()

    # Move selected player
    if not game_over and not shot_active:

        if selected_player == 1:

            if keys[pygame.K_UP]:
                blue1_y -= speed
            if keys[pygame.K_DOWN]:
                blue1_y += speed
            if keys[pygame.K_LEFT]:
                blue1_x -= speed
            if keys[pygame.K_RIGHT]:
                blue1_x += speed

        elif selected_player == 2:

            if keys[pygame.K_UP]:
                blue2_y -= speed
            if keys[pygame.K_DOWN]:
                blue2_y += speed
            if keys[pygame.K_LEFT]:
                blue2_x -= speed
            if keys[pygame.K_RIGHT]:
                blue2_x += speed

        elif selected_player == 3:

            if keys[pygame.K_UP]:
                red1_y -= speed
            if keys[pygame.K_DOWN]:
                red1_y += speed
            if keys[pygame.K_LEFT]:
                red1_x -= speed
            if keys[pygame.K_RIGHT]:
                red1_x += speed

        elif selected_player == 4:

            if keys[pygame.K_UP]:
                red2_y -= speed
            if keys[pygame.K_DOWN]:
                red2_y += speed
            if keys[pygame.K_LEFT]:
                red2_x -= speed
            if keys[pygame.K_RIGHT]:
                red2_x += speed

    # Keep players inside the court
    blue1_x = max(125, min(blue1_x, 875))
    blue1_y = max(125, min(blue1_y, 575))

    blue2_x = max(125, min(blue2_x, 875))
    blue2_y = max(125, min(blue2_y, 575))

    red1_x = max(125, min(red1_x, 875))
    red1_y = max(125, min(red1_y, 575))

    red2_x = max(125, min(red2_x, 875))
    red2_y = max(125, min(red2_y, 575))

    # Move opponents toward the ball carrier
    if not game_over and not shot_active:
        move_opponents()

    # Shooting animation
    if shot_active and not game_over:

        if shot_phase == "flight":

            shot_progress += 0.025
            t = min(shot_progress, 1)

            shot_x = (
                shot_start_x +
                (shot_target_x - shot_start_x) * t
            )

            shot_y = (
                shot_start_y +
                (shot_target_y - shot_start_y) * t
                - 130 * math.sin(math.pi * t)
            )

            if shot_progress >= 1:

                if abs(shot_offset) <= 10:

                    shot_phase = "score_drop"

                    if shot_team == "blue":
                        blue_score += 2
                    else:
                        red_score += 2

                else:
                    shot_phase = "miss"
                    shot_drop_progress = 0

        elif shot_phase == "score_drop":

            shot_drop_progress += 0.08
            t = min(shot_drop_progress, 1)

            shot_x = shot_target_x
            shot_y = 350 + 40 * t

            if shot_drop_progress >= 1:
                shot_active = False

        elif shot_phase == "miss":

            shot_drop_progress += 0.06
            t = min(shot_drop_progress, 1)

            if shot_team == "blue":
                direction = -1
            else:
                direction = 1

            shot_x = shot_target_x + direction * 50 * t

            shot_y = (
                shot_target_y +
                80 * t -
                40 * math.sin(math.pi * t)
            )

            if shot_drop_progress >= 1:
                shot_active = False

    # Draw everything
    draw_court()

    draw_player(blue1_x, blue1_y, BLUE, 7,
                selected_player == 1)

    draw_player(blue2_x, blue2_y, BLUE, 10,
                selected_player == 2)

    draw_player(red1_x, red1_y, RED, 8,
                selected_player == 3)

    draw_player(red2_x, red2_y, RED, 11,
                selected_player == 4)

    # Draw shooting ball or dribbling ball
    if shot_active:
        draw_ball(shot_x, shot_y)
    else:
        draw_dribbling_ball()

    draw_scoreboard(remaining_time)
    draw_steal_message()

    # Game Over screen
    if game_over:
        draw_game_over()

    else:
        controls = small_font.render(
            "1-4: Select Player   Arrows: Move   SPACE: Shoot",
            True, WHITE
        )

        screen.blit(controls, (190, 675))

    pygame.display.update()

pygame.quit()
