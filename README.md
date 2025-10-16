"""
# Ping-Pong Game

## Setup
1. Install Python 3.11+
2. Install dependencies:
   pip install -r requirements.txt

Ensure the assets folder contains all .wav sound files:
- paddle_hit.wav
- wall_bounce.wav
- score.wav

## Run
python main.py

## Controls
- Player 1: W/S keys
- Player 2: Up/Down arrow keys

## Testing
Check paddle movement, ball collision, scoring, and sounds.

---

## Modular Game Code

### game/paddle.py

import pygame

class Paddle:
    \"\"\"Represents a player's paddle.\"\"\"
    def __init__(self, x, y, width=10, height=100, speed=5):
        self.rect = pygame.Rect(x, y, width, height)
        self.speed = speed

    def move(self, up=True):
        if up:
            self.rect.y -= self.speed
        else:
            self.rect.y += self.speed

### game/ball.py

import pygame

class Ball:
    \"\"\"Represents the ball.\"\"\"
    def __init__(self, x, y, radius=10, speed_x=5, speed_y=5):
        self.rect = pygame.Rect(x - radius, y - radius, radius*2, radius*2)
        self.speed_x = speed_x
        self.speed_y = speed_y

    def move(self):
        self.rect.x += self.speed_x
        self.rect.y += self.speed_y

### game/game_engine.py

import pygame
import os
from game.paddle import Paddle
from game.ball import Ball

class GameEngine:
    \"\"\"Handles game logic and rendering.\"\"\"
    def __init__(self, width, height):
        pygame.init()
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Ping Pong")

        # Sound paths
        self.assets_dir = os.path.join(os.path.dirname(__file__), '..', 'assets')
        self.paddle_hit_sound = pygame.mixer.Sound(os.path.join(self.assets_dir, "paddle_hit.wav"))
        self.wall_bounce_sound = pygame.mixer.Sound(os.path.join(self.assets_dir, "wall_bounce.wav"))
        self.score_sound = pygame.mixer.Sound(os.path.join(self.assets_dir, "score.wav"))

        # Game objects
        self.paddle1 = Paddle(20, height//2 - 50)
        self.paddle2 = Paddle(width - 30, height//2 - 50)
        self.ball = Ball(width//2, height//2)

        self.clock = pygame.time.Clock()
        self.running = True

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(60)
        pygame.quit()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

        keys = pygame.key.get_pressed()
        if keys[pygame.K_w]:
            self.paddle1.move(up=True)
        if keys[pygame.K_s]:
            self.paddle1.move(up=False)
        if keys[pygame.K_UP]:
            self.paddle2.move(up=True)
        if keys[pygame.K_DOWN]:
            self.paddle2.move(up=False)

    def update(self):
        self.ball.move()

        # Ball collision with top/bottom
        if self.ball.rect.top <= 0 or self.ball.rect.bottom >= self.screen.get_height():
            self.ball.speed_y *= -1
            self.wall_bounce_sound.play()

        # Ball collision with paddles
        if self.ball.rect.colliderect(self.paddle1.rect) or self.ball.rect.colliderect(self.paddle2.rect):
            self.ball.speed_x *= -1
            self.paddle_hit_sound.play()

        # Scoring
        if self.ball.rect.left <= 0 or self.ball.rect.right >= self.screen.get_width():
            self.score_sound.play()
            self.ball.rect.center = (self.screen.get_width()//2, self.screen.get_height()//2)
            self.ball.speed_x *= -1

    def draw(self):
        self.screen.fill((0, 0, 0))
        pygame.draw.rect(self.screen, (255, 255, 255), self.paddle1.rect)
        pygame.draw.rect(self.screen, (255, 255, 255), self.paddle2.rect)
        pygame.draw.ellipse(self.screen, (255, 255, 255), self.ball.rect)
        pygame.display.flip()

### main.py

from game.game_engine import GameEngine

WIDTH, HEIGHT = 800, 600

if __name__ == "__main__":
    engine = GameEngine(WIDTH, HEIGHT)
    engine.run()
"""
