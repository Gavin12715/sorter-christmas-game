"""
Conveyor Sorter (improved)

Features added:
 - Highscore persistence (saved to highscore.txt)
 - Immediate game-over screen ('WASTED') on wrong sort or when an item passes off the belt
 - Colorful animated background (hue cycling)
 - Restart (R) and quit (Q / ESC) from the game-over screen

Controls:
 - LEFT arrow: sort item into LEFT bin (WORKING)
 - RIGHT arrow: sort item into RIGHT bin (DEFECT)
 - R (on game over): restart
 - Q or ESC: quit

Run: python3 "sorter game.py"

This file includes inline comments explaining the main parts so you can follow and modify it for your project.
"""

import os
import sys
import random
import time
import math
import pygame


# --- Configuration ---
SCREEN_W = 1000
SCREEN_H = 600
FPS = 60

CONVEYOR_Y = 200
CONVEYOR_H = 120

SPAWN_X = -60
ITEM_SIZE = 40

SORT_ZONE_X = 420
SORT_ZONE_W = 160

LEFT_BIN_RECT = pygame.Rect(80, CONVEYOR_Y + CONVEYOR_H + 40, 160, 160)
RIGHT_BIN_RECT = pygame.Rect(SCREEN_W - 240, CONVEYOR_Y + CONVEYOR_H + 40, 160, 160)

BASE_SCORE = 10
SPEED_START = 2.0
SPEED_INCREMENT = 0.1  # per speed_ramp_interval
SPEED_RAMP_INTERVAL = 8.0  # seconds

HIGHSCORE_FILE = 'highscore.txt'


class Item:
    """Represents a single item moving on the conveyor."""

    def __init__(self, kind, x, y):
        # kind: 'working' or 'defect'
        self.kind = kind
        self.x = x
        self.y = y
        self.size = ITEM_SIZE

    def rect(self):
        return pygame.Rect(int(self.x), int(self.y - self.size // 2), self.size, self.size)

    def draw(self, surf):
        r = self.rect()
        color = (50, 200, 50) if self.kind == 'working' else (200, 50, 50)
        pygame.draw.rect(surf, color, r, border_radius=6)
        pygame.draw.rect(surf, (30, 30, 30), r, 2, border_radius=6)


def format_score(score):
    return str(int(score))


def load_highscore():
    try:
        if os.path.exists(HIGHSCORE_FILE):
            with open(HIGHSCORE_FILE, 'r') as f:
                return int(f.read().strip() or 0)
    except Exception:
        pass
    return 0


def save_highscore(value):
    try:
        with open(HIGHSCORE_FILE, 'w') as f:
            f.write(str(int(value)))
    except Exception:
        pass


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
    pygame.display.set_caption('Conveyor Sorter')
    clock = pygame.time.Clock()

    font = pygame.font.SysFont(None, 28)
    big_font = pygame.font.SysFont(None, 44)

    # game state
    items = []
    spawn_timer = 0.0
    spawn_interval = 1.0

    speed = SPEED_START
    last_speed_ramp = time.time()

    score = 0.0
    combo = 0

    highscore = load_highscore()

    game_over = False
    game_over_reason = ''

    running = True

    while running:
        dt = clock.tick(FPS) / 1000.0
        now = time.time()

        # --- events ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif game_over:
                    # controls on the game-over screen
                    if event.key == pygame.K_r:
                        # restart: reset all dynamic state
                        items.clear()
                        spawn_timer = 0.0
                        spawn_interval = 1.0
                        speed = SPEED_START
                        last_speed_ramp = time.time()
                        score = 0.0
                        combo = 0
                        game_over = False
                        game_over_reason = ''
                    elif event.key in (pygame.K_q, pygame.K_ESCAPE):
                        running = False
                elif event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                    # try to sort an item that's inside the sorting zone
                    chosen = None
                    for it in items:
                        if SORT_ZONE_X <= it.x <= SORT_ZONE_X + SORT_ZONE_W:
                            if chosen is None or it.x < chosen.x:
                                chosen = it

                    if chosen:
                        pick_left = event.key == pygame.K_LEFT
                        correct = (pick_left and chosen.kind == 'working') or (
                            (not pick_left) and chosen.kind == 'defect'
                        )
                        if correct:
                            combo += 1
                            multiplier = 1 + (combo - 1) * 0.25
                            gain = BASE_SCORE * multiplier
                            score += gain
                            items.remove(chosen)
                        else:
                            # wrong sort -> immediate game over
                            game_over = True
                            game_over_reason = 'Wrong sort'
                            if score > highscore:
                                highscore = score
                                save_highscore(highscore)

        # --- spawn & update logic (skip if game over) ---
        if not game_over:
            spawn_timer += dt
            if spawn_timer >= spawn_interval:
                spawn_timer = 0.0
                kind = 'working' if random.random() < 0.65 else 'defect'
                y = CONVEYOR_Y + CONVEYOR_H // 2
                items.append(Item(kind, SPAWN_X, y))

            if now - last_speed_ramp > SPEED_RAMP_INTERVAL:
                last_speed_ramp = now
                speed += SPEED_INCREMENT
                spawn_interval = max(0.35, spawn_interval - 0.06)

            for it in list(items):
                it.x += speed
                # if item passes off the right side -> immediate game over
                if it.x > SCREEN_W + 100:
                    items.remove(it)
                    game_over = True
                    game_over_reason = 'Missed item'
                    if score > highscore:
                        highscore = score
                        save_highscore(highscore)

        # --- draw ---
        # colourful background: cycle hue
        hue = (now * 18) % 360
        bg = pygame.Color(0)
        bg.hsva = (hue, 60, 95, 100)
        screen.fill(bg)

        # conveyor
        pygame.draw.rect(screen, (100, 100, 100), (0, CONVEYOR_Y, SCREEN_W, CONVEYOR_H))
        stripe_w = 80
        offset = int((now * -speed * 30) % stripe_w)
        for x in range(-stripe_w + offset, SCREEN_W, stripe_w):
            pygame.draw.rect(screen, (120, 120, 120), (x, CONVEYOR_Y + 10, stripe_w // 2, CONVEYOR_H - 20))

        # sorting zone
        zone_rect = pygame.Rect(SORT_ZONE_X, CONVEYOR_Y - 10, SORT_ZONE_W, CONVEYOR_H + 20)
        pygame.draw.rect(screen, (160, 160, 200), zone_rect, 3)
        text = font.render('SORT ZONE', True, (40, 40, 40))
        screen.blit(text, (SORT_ZONE_X + 6, CONVEYOR_Y - 34))

        # draw items
        for it in items:
            it.draw(screen)

        # bins
        pygame.draw.rect(screen, (200, 240, 200), LEFT_BIN_RECT)
        pygame.draw.rect(screen, (240, 200, 200), RIGHT_BIN_RECT)
        pygame.draw.rect(screen, (30, 30, 30), LEFT_BIN_RECT, 3)
        pygame.draw.rect(screen, (30, 30, 30), RIGHT_BIN_RECT, 3)
        ltxt = big_font.render('WORKING', True, (20, 80, 20))
        rtxt = big_font.render('DEFECT', True, (80, 20, 20))
        screen.blit(ltxt, (LEFT_BIN_RECT.x + 10, LEFT_BIN_RECT.y + 10))
        screen.blit(rtxt, (RIGHT_BIN_RECT.x + 14, RIGHT_BIN_RECT.y + 10))

        # UI - score & combo
        score_surf = big_font.render('Score: ' + format_score(score), True, (10, 10, 10))
        combo_surf = font.render(f'Combo: x{1 + (combo - 1) * 0.25 if combo>0 else 1:.2f} ({combo})', True, (10, 10, 10))
        speed_surf = font.render(f'Speed: {speed:.2f}', True, (10, 10, 10))
        screen.blit(score_surf, (16, 16))
        screen.blit(combo_surf, (16, 70))
        screen.blit(speed_surf, (16, 100))

        help_surf = font.render('Press LEFT for WORKING, RIGHT for DEFECT. Sort items while in the purple zone.', True, (30, 30, 30))
        screen.blit(help_surf, (220, SCREEN_H - 30))

        # if game over, draw overlay and messages
        if game_over:
            overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))

            wasted_font = pygame.font.SysFont(None, 140, bold=True)
            wasted_surf = wasted_font.render('WASTED', True, (220, 20, 20))
            ws = wasted_surf.get_width()
            screen.blit(wasted_surf, ((SCREEN_W - ws) // 2, SCREEN_H // 2 - 120))

            sub = big_font.render(f'Score: {format_score(score)}  Highscore: {format_score(highscore)}', True, (240, 240, 240))
            screen.blit(sub, ((SCREEN_W - sub.get_width()) // 2, SCREEN_H // 2 - 10))

            prompt = font.render('Press R to restart, Q or ESC to quit', True, (220, 220, 220))
            screen.blit(prompt, ((SCREEN_W - prompt.get_width()) // 2, SCREEN_H // 2 + 40))

        pygame.display.flip()

    pygame.quit()


if __name__ == '__main__':
    main()
"""
Conveyor Sorter (improved)

Features added:
 - Highscore persistence (saved to highscore.txt)
 - Immediate game-over screen ('WASTED') on wrong sort or when an item passes off the belt
 - Colorful animated background (hue cycling)
 - Restart (R) and quit (Q / ESC) from the game-over screen

Controls:
 - LEFT arrow: sort item into LEFT bin (WORKING)
 - RIGHT arrow: sort item into RIGHT bin (DEFECT)
 - R (on game over): restart
 - Q or ESC: quit

Run: python3 "sorter game.py"

This file includes inline comments explaining the main parts so you can follow and modify it for your project.
"""

import os
import sys
import random
import time
import math
import pygame


# --- Configuration ---
SCREEN_W = 1000
SCREEN_H = 600
FPS = 60

CONVEYOR_Y = 200
CONVEYOR_H = 120

SPAWN_X = -60
ITEM_SIZE = 40

SORT_ZONE_X = 420
SORT_ZONE_W = 160

LEFT_BIN_RECT = pygame.Rect(80, CONVEYOR_Y + CONVEYOR_H + 40, 160, 160)
RIGHT_BIN_RECT = pygame.Rect(SCREEN_W - 240, CONVEYOR_Y + CONVEYOR_H + 40, 160, 160)

BASE_SCORE = 10
SPEED_START = 2.0
SPEED_INCREMENT = 0.1  # per speed_ramp_interval
SPEED_RAMP_INTERVAL = 8.0  # seconds

HIGHSCORE_FILE = 'highscore.txt'


class Item:
    """Represents a single item moving on the conveyor."""

    def __init__(self, kind, x, y):
        # kind: 'working' or 'defect'
        self.kind = kind
        self.x = x
        self.y = y
        self.size = ITEM_SIZE

    def rect(self):
        return pygame.Rect(int(self.x), int(self.y - self.size // 2), self.size, self.size)

    def draw(self, surf):
        r = self.rect()
        color = (50, 200, 50) if self.kind == 'working' else (200, 50, 50)
        pygame.draw.rect(surf, color, r, border_radius=6)
        pygame.draw.rect(surf, (30, 30, 30), r, 2, border_radius=6)


def format_score(score):
    return str(int(score))


def load_highscore():
    try:
        if os.path.exists(HIGHSCORE_FILE):
            with open(HIGHSCORE_FILE, 'r') as f:
                return int(f.read().strip() or 0)
    except Exception:
        pass
    return 0


def save_highscore(value):
    try:
        with open(HIGHSCORE_FILE, 'w') as f:
            f.write(str(int(value)))
    except Exception:
        pass


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
    pygame.display.set_caption('Conveyor Sorter')
    clock = pygame.time.Clock()

    font = pygame.font.SysFont(None, 28)
    big_font = pygame.font.SysFont(None, 44)

    # game state
    items = []
    spawn_timer = 0.0
    spawn_interval = 1.0

    speed = SPEED_START
    last_speed_ramp = time.time()

    score = 0.0
    combo = 0

    highscore = load_highscore()

    game_over = False
    game_over_reason = ''

    running = True

    while running:
        dt = clock.tick(FPS) / 1000.0
        now = time.time()

        # --- events ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif game_over:
                    # controls on the game-over screen
                    if event.key == pygame.K_r:
                        # restart: reset all dynamic state
                        items.clear()
                        spawn_timer = 0.0
                        spawn_interval = 1.0
                        speed = SPEED_START
                        last_speed_ramp = time.time()
                        score = 0.0
                        combo = 0
                        game_over = False
                        game_over_reason = ''
                    elif event.key in (pygame.K_q, pygame.K_ESCAPE):
                        running = False
                elif event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                    # try to sort an item that's inside the sorting zone
                    chosen = None
                    for it in items:
                        if SORT_ZONE_X <= it.x <= SORT_ZONE_X + SORT_ZONE_W:
                            if chosen is None or it.x < chosen.x:
                                chosen = it

                    if chosen:
                        pick_left = event.key == pygame.K_LEFT
                        correct = (pick_left and chosen.kind == 'working') or (
                            (not pick_left) and chosen.kind == 'defect'
                        )
                        if correct:
                            combo += 1
                            multiplier = 1 + (combo - 1) * 0.25
                            gain = BASE_SCORE * multiplier
                            score += gain
                            items.remove(chosen)
                        else:
                            # wrong sort -> immediate game over
                            game_over = True
                            game_over_reason = 'Wrong sort'
                            if score > highscore:
                                highscore = score
                                save_highscore(highscore)

        # --- spawn & update logic (skip if game over) ---
        if not game_over:
            spawn_timer += dt
            if spawn_timer >= spawn_interval:
                spawn_timer = 0.0
                kind = 'working' if random.random() < 0.65 else 'defect'
                y = CONVEYOR_Y + CONVEYOR_H // 2
                items.append(Item(kind, SPAWN_X, y))

            if now - last_speed_ramp > SPEED_RAMP_INTERVAL:
                last_speed_ramp = now
                speed += SPEED_INCREMENT
                spawn_interval = max(0.35, spawn_interval - 0.06)

            for it in list(items):
                it.x += speed
                # if item passes off the right side -> immediate game over
                if it.x > SCREEN_W + 100:
                    items.remove(it)
                    game_over = True
                    game_over_reason = 'Missed item'
                    if score > highscore:
                        highscore = score
                        save_highscore(highscore)

        # --- draw ---
        # colourful background: cycle hue
        hue = (now * 18) % 360
        bg = pygame.Color(0)
        bg.hsva = (hue, 60, 95, 100)
        screen.fill(bg)

        # conveyor
        pygame.draw.rect(screen, (100, 100, 100), (0, CONVEYOR_Y, SCREEN_W, CONVEYOR_H))
        stripe_w = 80
        offset = int((now * -speed * 30) % stripe_w)
        for x in range(-stripe_w + offset, SCREEN_W, stripe_w):
            pygame.draw.rect(screen, (120, 120, 120), (x, CONVEYOR_Y + 10, stripe_w // 2, CONVEYOR_H - 20))

        # sorting zone
        zone_rect = pygame.Rect(SORT_ZONE_X, CONVEYOR_Y - 10, SORT_ZONE_W, CONVEYOR_H + 20)
        pygame.draw.rect(screen, (160, 160, 200), zone_rect, 3)
        text = font.render('SORT ZONE', True, (40, 40, 40))
        screen.blit(text, (SORT_ZONE_X + 6, CONVEYOR_Y - 34))

        # draw items
        for it in items:
            it.draw(screen)

        # bins
        pygame.draw.rect(screen, (200, 240, 200), LEFT_BIN_RECT)
        pygame.draw.rect(screen, (240, 200, 200), RIGHT_BIN_RECT)
        pygame.draw.rect(screen, (30, 30, 30), LEFT_BIN_RECT, 3)
        pygame.draw.rect(screen, (30, 30, 30), RIGHT_BIN_RECT, 3)
        ltxt = big_font.render('WORKING', True, (20, 80, 20))
        rtxt = big_font.render('DEFECT', True, (80, 20, 20))
        screen.blit(ltxt, (LEFT_BIN_RECT.x + 10, LEFT_BIN_RECT.y + 10))
        screen.blit(rtxt, (RIGHT_BIN_RECT.x + 14, RIGHT_BIN_RECT.y + 10))

        # UI - score & combo
        score_surf = big_font.render('Score: ' + format_score(score), True, (10, 10, 10))
        combo_surf = font.render(f'Combo: x{1 + (combo - 1) * 0.25 if combo>0 else 1:.2f} ({combo})', True, (10, 10, 10))
        speed_surf = font.render(f'Speed: {speed:.2f}', True, (10, 10, 10))
        screen.blit(score_surf, (16, 16))
        screen.blit(combo_surf, (16, 70))
        screen.blit(speed_surf, (16, 100))

        help_surf = font.render('Press LEFT for WORKING, RIGHT for DEFECT. Sort items while in the purple zone.', True, (30, 30, 30))
        screen.blit(help_surf, (220, SCREEN_H - 30))

        # if game over, draw overlay and messages
        if game_over:
            overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))

            wasted_font = pygame.font.SysFont(None, 140, bold=True)
            wasted_surf = wasted_font.render('WASTED', True, (220, 20, 20))
            ws = wasted_surf.get_width()
            screen.blit(wasted_surf, ((SCREEN_W - ws) // 2, SCREEN_H // 2 - 120))

            sub = big_font.render(f'Score: {format_score(score)}  Highscore: {format_score(highscore)}', True, (240, 240, 240))
            screen.blit(sub, ((SCREEN_W - sub.get_width()) // 2, SCREEN_H // 2 - 10))

            prompt = font.render('Press R to restart, Q or ESC to quit', True, (220, 220, 220))
            screen.blit(prompt, ((SCREEN_W - prompt.get_width()) // 2, SCREEN_H // 2 + 40))

        pygame.display.flip()

    pygame.quit()


if __name__ == '__main__':
    main()
"""
Simple conveyor-belt sorter game using Pygame.

Controls:
 - LEFT arrow: sort item into LEFT bin (assigned to WORKING)
 - RIGHT arrow: sort item into RIGHT bin (assigned to DEFECTIVE)
 - ESC or window close: quit

Mechanics:
 - Items spawn on the left and move right along the conveyor.
 - When an item is inside the "sorting zone" the player presses left/right
   to sort it into the corresponding bin.
 - Correct sorts increase score and combo. Wrong sorts reset combo.
 - Conveyor speed increases slowly over time.

Run: python3 "sorter game.py"
"""

import sys
import random
import time
import pygame


# --- Configuration ---
SCREEN_W = 1000
SCREEN_H = 600
FPS = 60

CONVEYOR_Y = 200
CONVEYOR_H = 120

SPAWN_X = -60
ITEM_SIZE = 40

SORT_ZONE_X = 420
SORT_ZONE_W = 160

LEFT_BIN_RECT = pygame.Rect(80, CONVEYOR_Y + CONVEYOR_H + 40, 160, 160)
RIGHT_BIN_RECT = pygame.Rect(SCREEN_W - 240, CONVEYOR_Y + CONVEYOR_H + 40, 160, 160)

BASE_SCORE = 10
SPEED_START = 2.0
SPEED_INCREMENT = 0.1  # per speed_ramp_interval
SPEED_RAMP_INTERVAL = 8.0  # seconds


class Item:
	def __init__(self, kind, x, y):
		# kind: 'working' or 'defect'
		self.kind = kind
		self.x = x
		self.y = y
		self.size = ITEM_SIZE

	def rect(self):
		return pygame.Rect(int(self.x), int(self.y - self.size // 2), self.size, self.size)

	def draw(self, surf):
		r = self.rect()
		color = (50, 200, 50) if self.kind == 'working' else (200, 50, 50)
		pygame.draw.rect(surf, color, r, border_radius=6)
		# small outline
		pygame.draw.rect(surf, (30, 30, 30), r, 2, border_radius=6)


def format_score(score):
	return str(int(score))


def main():
	pygame.init()
	screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
	pygame.display.set_caption('Conveyor Sorter')
	clock = pygame.time.Clock()

	font = pygame.font.SysFont(None, 28)
	big_font = pygame.font.SysFont(None, 44)

	items = []
	spawn_timer = 0.0
	spawn_interval = 1.0  # seconds between spawns (can decrease as difficulty)

	speed = SPEED_START
	last_speed_ramp = time.time()

	score = 0.0
	combo = 0

	running = True
	last_time = time.time()

	while running:
		dt = clock.tick(FPS) / 1000.0
		now = time.time()

		# --- events ---
		for event in pygame.event.get():
			if event.type == pygame.QUIT:
				running = False
			elif event.type == pygame.KEYDOWN:
				if event.key == pygame.K_ESCAPE:
					running = False
				elif event.key in (pygame.K_LEFT, pygame.K_RIGHT):
					# try to sort an item that's inside the sorting zone
					chosen = None
					# prefer the leftmost item inside the zone
					for it in items:
						if SORT_ZONE_X <= it.x <= SORT_ZONE_X + SORT_ZONE_W:
							if chosen is None or it.x < chosen.x:
								chosen = it

					if chosen:
						pick_left = event.key == pygame.K_LEFT
						# define: LEFT bin is for WORKING, RIGHT bin is for DEFECT
						correct = (pick_left and chosen.kind == 'working') or (
							(not pick_left) and chosen.kind == 'defect'
						)
						if correct:
							combo += 1
							multiplier = 1 + (combo - 1) * 0.25
							gain = BASE_SCORE * multiplier
							score += gain
						else:
							combo = 0
						items.remove(chosen)

		# --- spawn logic ---
		spawn_timer += dt
		if spawn_timer >= spawn_interval:
			spawn_timer = 0.0
			kind = 'working' if random.random() < 0.65 else 'defect'
			y = CONVEYOR_Y + CONVEYOR_H // 2
			items.append(Item(kind, SPAWN_X, y))

		# speed ramp over time
		if now - last_speed_ramp > SPEED_RAMP_INTERVAL:
			last_speed_ramp = now
			speed += SPEED_INCREMENT
			# shorten spawn interval slowly (harder)
			spawn_interval = max(0.35, spawn_interval - 0.06)

		# --- update items ---
		for it in list(items):
			it.x += speed
			# if item passes off the right side, it's a miss -> reset combo
			if it.x > SCREEN_W + 100:
				items.remove(it)
				combo = 0

		# --- draw ---
		screen.fill((220, 220, 230))

		# conveyor
		pygame.draw.rect(screen, (100, 100, 100), (0, CONVEYOR_Y, SCREEN_W, CONVEYOR_H))
		# stripes to suggest movement
		stripe_w = 80
		offset = int((now * -speed * 30) % stripe_w)
		for x in range(-stripe_w + offset, SCREEN_W, stripe_w):
			pygame.draw.rect(screen, (120, 120, 120), (x, CONVEYOR_Y + 10, stripe_w // 2, CONVEYOR_H - 20))

		# sorting zone
		zone_rect = pygame.Rect(SORT_ZONE_X, CONVEYOR_Y - 10, SORT_ZONE_W, CONVEYOR_H + 20)
		pygame.draw.rect(screen, (160, 160, 200), zone_rect, 3)
		text = font.render('SORT ZONE', True, (40, 40, 40))
		screen.blit(text, (SORT_ZONE_X + 6, CONVEYOR_Y - 34))

		# draw items
		for it in items:
			it.draw(screen)

		# bins
		pygame.draw.rect(screen, (200, 240, 200), LEFT_BIN_RECT)
		pygame.draw.rect(screen, (240, 200, 200), RIGHT_BIN_RECT)
		pygame.draw.rect(screen, (30, 30, 30), LEFT_BIN_RECT, 3)
		pygame.draw.rect(screen, (30, 30, 30), RIGHT_BIN_RECT, 3)
		ltxt = big_font.render('WORKING', True, (20, 80, 20))
		rtxt = big_font.render('DEFECT', True, (80, 20, 20))
		screen.blit(ltxt, (LEFT_BIN_RECT.x + 10, LEFT_BIN_RECT.y + 10))
		screen.blit(rtxt, (RIGHT_BIN_RECT.x + 14, RIGHT_BIN_RECT.y + 10))

		# UI - score & combo
		score_surf = big_font.render('Score: ' + format_score(score), True, (10, 10, 10))
		combo_surf = font.render(f'Combo: x{1 + (combo - 1) * 0.25 if combo>0 else 1:.2f} ({combo})', True, (10, 10, 10))
		speed_surf = font.render(f'Speed: {speed:.2f}', True, (10, 10, 10))
		screen.blit(score_surf, (16, 16))
		screen.blit(combo_surf, (16, 70))
		screen.blit(speed_surf, (16, 100))
		"""
		help_surf = font.render('Press LEFT for WORKING, RIGHT for DEFECT. Sort items while in the purple zone.', True, (30, 30, 30))
		screen.blit(help_surf, (220, SCREEN_H - 30))

		pygame.display.flip()

	pygame.quit()


if __name__ == '__main__':
	main()
