import pygame
import os
from paddle import Paddle
from ball import Ball

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

class GameEngine:
    def __init__(self, width, height):
        # Dimensions
        self.width = width
        self.height = height
        self.paddle_width = 10
        self.paddle_height = 100

        # Paddles & Ball
        self.player = Paddle(10, height // 2 - 50, self.paddle_width, self.paddle_height)
        self.ai = Paddle(width - 20, height // 2 - 50, self.paddle_width, self.paddle_height)
        self.ball = Ball(width // 2, height // 2, 7, 7, width, height)

        # Scores
        self.player_score = 0
        self.ai_score = 0
        self.target_score = 5  # default: first to 5 wins

        self.font = pygame.font.SysFont("Arial", 30)
        self.game_over = False
        self.winner = None

        # Initialize mixer (safe)
        try:
            pygame.mixer.init()
        except Exception as e:
            print(f"⚠ Warning: mixer init failed — {e}")

        # Resolve assets path relative to this file
        base_path = os.path.dirname(__file__)
        assets_path = os.path.abspath(os.path.join(base_path, "..", "assets"))

        def safe_sound_load(filename):
            path = os.path.join(assets_path, filename)
            if not os.path.exists(path):
                # Try direct filename (in case assets are colocated)
                if os.path.exists(os.path.join(base_path, filename)):
                    path = os.path.join(base_path, filename)
                else:
                    print(f"⚠ Warning: sound file not found: {path}")
                    return None
            try:
                return pygame.mixer.Sound(path)
            except Exception as e:
                print(f"⚠ Warning: failed to load sound {path} — {e}")
                return None

        paddle_hit_sound = safe_sound_load("paddle_hit.wav")
        wall_bounce_sound = safe_sound_load("wall_bounce.wav")
        score_sound = safe_sound_load("score.wav")

        # Attach sounds to ball (ball.set_sounds should handle None)
        try:
            self.ball.set_sounds(paddle_hit_sound, wall_bounce_sound, score_sound)
        except Exception:
            # If ball doesn't implement set_sounds, ignore silently
            pass

    def handle_input(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_w]:
            self.player.move(-10, self.height)
        if keys[pygame.K_s]:
            self.player.move(10, self.height)

    def update(self):
        if self.game_over:
            return

        self.ball.move(self.player, self.ai)

        if self.ball.x <= 0:
            self.ai_score += 1
            self.ball.reset()
        elif self.ball.x >= self.width:
            self.player_score += 1
            self.ball.reset()

        self.ai.auto_track(self.ball, self.height)
        self.check_game_over()

    def check_game_over(self):
        if self.player_score >= self.target_score:
            self.winner = "Player"
            self.game_over = True
        elif self.ai_score >= self.target_score:
            self.winner = "AI"
            self.game_over = True

    def render(self, screen):
        screen.fill(BLACK)

        # Draw paddles and ball
        pygame.draw.rect(screen, WHITE, self.player.rect())
        pygame.draw.rect(screen, WHITE, self.ai.rect())
        pygame.draw.ellipse(screen, WHITE, self.ball.rect())
        pygame.draw.aaline(screen, WHITE, (self.width // 2, 0), (self.width // 2, self.height))

        # Scores
        player_text = self.font.render(str(self.player_score), True, WHITE)
        ai_text = self.font.render(str(self.ai_score), True, WHITE)
        screen.blit(player_text, (self.width // 4, 20))
        screen.blit(ai_text, (self.width * 3 // 4, 20))

        # Game over message
        if self.game_over:
            self.show_game_over(screen)

    def show_game_over(self, screen):
        """Display winner message once."""
        screen.fill((0, 0, 0))
        font = pygame.font.SysFont("Arial", 60)
        message = f"{self.winner} Wins!" if self.winner else "Game Over"
        text_surface = font.render(message, True, (255, 255, 255))
        text_rect = text_surface.get_rect(center=(self.width // 2, self.height // 2))
        screen.blit(text_surface, text_rect)
        pygame.display.flip()

    def show_replay_menu(self, screen):
        """Show replay options after a match ends."""
        menu_texts = [
            "Press 3 for Best of 3",
            "Press 5 for Best of 5",
            "Press 7 for Best of 7",
            "Press ESC to Exit",
        ]

        waiting = True
        while waiting:
            screen.fill((0, 0, 0))
            title_font = pygame.font.SysFont("Arial", 40)
            option_font = pygame.font.SysFont("Arial", 30)

            title_surface = title_font.render("Play Again?", True, (255, 255, 255))
            screen.blit(title_surface, title_surface.get_rect(center=(self.width // 2, 200)))

            for i, text in enumerate(menu_texts):
                txt_surface = option_font.render(text, True, (255, 255, 255))
                txt_rect = txt_surface.get_rect(center=(self.width // 2, 300 + i * 50))
                screen.blit(txt_surface, txt_rect)

            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        exit()
                    elif event.key in (pygame.K_3, pygame.K_5, pygame.K_7):
                        # event.unicode should be '3','5' or '7'
                        try:
                            best_of = int(event.unicode)
                            self.reset_game(best_of)
                            waiting = False
                        except Exception:
                            pass

    def reset_game(self, best_of):
        """Reset scores, positions, and ball for a new match."""
        self.player_score = 0
        self.ai_score = 0
        self.winner = None
        self.game_over = False

        # Target = first to (best_of // 2 + 1)
        self.target_score = best_of // 2 + 1

        # Reset ball and paddles
        try:
            self.ball.reset()
        except Exception:
            pass
        self.player.y = self.height // 2 - self.paddle_height // 2
        self.ai.y = self.height // 2 - self.paddle_height // 2