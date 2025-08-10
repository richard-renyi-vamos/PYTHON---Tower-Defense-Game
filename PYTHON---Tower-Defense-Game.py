""" Simple Tower Defense (single-file) — Python + Pygame Features:

Path-following enemies (waves)

Click to place towers (cost, simple cooldown)

Towers auto-target nearest enemy in range and shoot bullets

Health, money, wave counter

Simple visuals (shapes), soundless — easy to extend


Run: pip install pygame python tower_defense.py

This is intentionally compact and readable so you can extend it. """

import pygame import sys import math import random from collections import deque

--------- Config ----------

WIDTH, HEIGHT = 900, 600 FPS = 60 TOWER_COST = 50 START_MONEY = 200 START_LIVES = 10 WAVE_ENEMIES = [5, 8, 12, 16, 20] ENEMY_BASE_HEALTH = 10 ENEMY_SPEED = 0.8 BULLET_SPEED = 6

Colors

WHITE = (255, 255, 255) BLACK = (0, 0, 0) GREY = (200, 200, 200) RED = (220, 50, 50) GREEN = (50, 200, 50) BLUE = (50, 120, 220) YELLOW = (240, 230, 80)

pygame.init() FONT = pygame.font.SysFont(None, 24) SCREEN = pygame.display.set_mode((WIDTH, HEIGHT)) pygame.display.set_caption("Simple Tower Defense") CLOCK = pygame.time.Clock()

--------- Path definition (list of waypoints) ----------

PATH = [ (0, 300), (120, 300), (120, 120), (360, 120), (360, 420), (600, 420), (600, 180), (820, 180), (820, 340), (900, 340) ]

Helper functions

def dist(a, b): return math.hypot(a[0] - b[0], a[1] - b[1])

class Enemy: def init(self, health, speed): self.health = health self.max_health = health self.speed = speed self.waypoint_idx = 0 self.x, self.y = PATH[0] # Slight random spawn offset so enemies don't stack exactly self.x -= random.randint(8, 24) self.alive = True

def update(self, dt):
    if self.waypoint_idx >= len(PATH):
        return
    target = PATH[self.waypoint_idx]
    dx = target[0] - self.x
    dy = target[1] - self.y
    distance = math.hypot(dx, dy)
    if distance < 1:
        self.waypoint_idx += 1
        return
    nx = dx / distance
    ny = dy / distance
    move = self.speed * dt
    self.x += nx * move
    self.y += ny * move

def draw(self, surface):
    # Draw as a circle with health bar
    pygame.draw.circle(surface, RED, (int(self.x), int(self.y)), 12)
    # health bar
    bar_w = 24
    hp_ratio = max(self.health / self.max_health, 0)
    pygame.draw.rect(surface, GREY, (self.x - bar_w // 2, self.y - 18, bar_w, 4))
    pygame.draw.rect(surface, GREEN, (self.x - bar_w // 2, self.y - 18, bar_w * hp_ratio, 4))

def reached_end(self):
    return self.waypoint_idx >= len(PATH)

class Bullet: def init(self, x, y, target, damage): self.x = x self.y = y self.target = target self.damage = damage self.speed = BULLET_SPEED self.alive = True

def update(self, dt):
    if not self.target.alive:
        self.alive = False
        return
    dx = self.target.x - self.x
    dy = self.target.y - self.y
    distance = math.hypot(dx, dy)
    if distance < 1:
        # hit
        self.target.health -= self.damage
        self.alive = False
        return
    nx = dx / distance
    ny = dy / distance
    self.x += nx * self.speed * dt
    self.y += ny * self.speed * dt

def draw(self, surface):
    pygame.draw.circle(surface, YELLOW, (int(self.x), int(self.y)), 4)

class Tower: def init(self, x, y): self.x = x self.y = y self.range = 120 self.fire_rate = 0.8  # seconds self.last_shot = 0 self.damage = 4

def in_range(self, enemy):
    return dist((self.x, self.y), (enemy.x, enemy.y)) <= self.range

def update(self, dt, enemies, bullets, time_elapsed):
    # fire at nearest enemy in range if cooldown passed
    if time_elapsed - self.last_shot < self.fire_rate:
        return
    # find nearest
    candidates = [e for e in enemies if e.alive and not e.reached_end() and self.in_range(e)]
    if not candidates:
        return
    target = min(candidates, key=lambda e: dist((self.x, self.y), (e.x, e.y)))
    bullets.append(Bullet(self.x, self.y, target, self.damage))
    self.last_shot = time_elapsed

def draw(self, surface):
    pygame.draw.rect(surface, BLUE, (self.x - 14, self.y - 14, 28, 28))
    # range circle (subtle)
    pygame.draw.circle(surface, (150, 150, 200), (int(self.x), int(self.y)), self.range, 1)

class Game: def init(self): self.enemies = [] self.towers = [] self.bullets = [] self.money = START_MONEY self.lives = START_LIVES self.wave = 0 self.spawn_queue = deque() self.time = 0.0 self.wave_active = False self.selected_tower_preview = None

def start_wave(self):
    if self.wave >= len(WAVE_ENEMIES):
        return
    count = WAVE_ENEMIES[self.wave]
    self.spawn_queue = deque()
    for i in range(count):
        # spread spawn times
        spawn_time = i * 0.9 + random.uniform(0, 0.6)
        hp = ENEMY_BASE_HEALTH + self.wave * 4
        speed = ENEMY_SPEED + self.wave * 0.05
        self.spawn_queue.append((spawn_time, hp, speed))
    self.wave_active = True
    self.wave_start_time = self.time
    self.wave += 1

def update(self, dt):
    self.time += dt
    # spawn
    if self.wave_active and self.spawn_queue:
        next_spawn_time, hp, speed = self.spawn_queue[0]
        if self.time - self.wave_start_time >= next_spawn_time:
            self.spawn_queue.popleft()
            self.enemies.append(Enemy(hp, speed))
    # update enemies
    for e in self.enemies:
        if e.alive:
            e.update(dt * 60)  # scale movement for dt seconds
            if e.health <= 0:
                e.alive = False
                self.money += 10
        
    # check reached end
    for e in self.enemies:
        if e.alive and e.reached_end():
            e.alive = False
            self.lives -= 1

    # update towers
    for t in self.towers:
        t.update(dt, self.enemies, self.bullets, self.time)

    # update bullets
    for b in self.bullets:
        if b.alive:
            b.update(dt * 60)
    # cleanup
    self.enemies = [e for e in self.enemies if e.alive or (not e.alive and e.reached_end() == False and e.health <= 0 and e.waypoint_idx < len(PATH))]
    self.bullets = [b for b in self.bullets if b.alive]

    # detect wave end
    if self.wave_active and not self.spawn_queue and all(not e.alive or e.reached_end() for e in self.enemies):
        self.wave_active = False

def place_tower(self, pos):
    x, y = pos
    # simple check: forbid placing towers on path (distance to path point) or on other towers
    for p in PATH:
        if dist((x, y), p) < 28:
            return False
    for t in self.towers:
        if dist((x, y), (t.x, t.y)) < 40:
            return False
    if self.money >= TOWER_COST:
        self.towers.append(Tower(x, y))
        self.money -= TOWER_COST
        return True
    return False

def draw(self, surface):
    surface.fill((30, 30, 30))
    # draw path
    for i in range(len(PATH) - 1):
        pygame.draw.line(surface, GREY, PATH[i], PATH[i + 1], 28)
    # draw waypoints
    for p in PATH:
        pygame.draw.circle(surface, BLACK, p, 6)
        pygame.draw.circle(surface, GREY, p, 4)

    # draw towers
    for t in self.towers:
        t.draw(surface)
    # draw enemies
    for e in self.enemies:
        e.draw(surface)
    # draw bullets
    for b in self.bullets:
        b.draw(surface)

    # HUD
    hud_y = 10
    surface.blit(FONT.render(f"Money: {self.money}", True, WHITE), (10, hud_y))
    surface.blit(FONT.render(f"Lives: {self.lives}", True, WHITE), (140, hud_y))
    surface.blit(FONT.render(f"Wave: {self.wave if self.wave>0 else 0}/{len(WAVE_ENEMIES)}", True, WHITE), (240, hud_y))
    if not self.wave_active and self.wave < len(WAVE_ENEMIES):
        surface.blit(FONT.render("Press SPACE to start next wave", True, WHITE), (340, hud_y))
    elif not self.wave_active and self.wave >= len(WAVE_ENEMIES):
        surface.blit(FONT.render("All waves completed!", True, WHITE), (340, hud_y))

    surface.blit(FONT.render("Click to place tower (cost 50)", True, WHITE), (10, HEIGHT - 30))

    # draw tower preview
    mx, my = pygame.mouse.get_pos()
    if self.selected_tower_preview:
        pygame.draw.rect(surface, (60, 60, 60), (mx - 14, my - 14, 28, 28), 2)

def main(): game = Game() running = True while running: dt = CLOCK.tick(FPS) / 1000.0 for event in pygame.event.get(): if event.type == pygame.QUIT: running = False elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1: # place tower pos = pygame.mouse.get_pos() placed = game.place_tower(pos) elif event.type == pygame.KEYDOWN: if event.key == pygame.K_SPACE: if not game.wave_active and game.wave < len(WAVE_ENEMIES): game.start_wave() elif event.key == pygame.K_p: # toggle preview game.selected_tower_preview = not game.selected_tower_preview

game.update(dt)
    game.draw(SCREEN)
    pygame.display.flip()

    if game.lives <= 0:
        print("Game Over")
        running = False

pygame.quit()
sys.exit()

if name == 'main': main()

