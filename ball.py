import pygame

class Ball:
    def __init__(self, x, y, width, height, screen_width, screen_height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.velocity_x = 7
        self.velocity_y = 7
        self.screen_width = screen_width
        self.screen_height = screen_height

        # Sound placeholders
        self.snd_paddle_hit = None
        self.snd_wall_bounce = None
        self.snd_score = None

    def rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def move(self, player, ai):
        self.x += self.velocity_x
        self.y += self.velocity_y

        ball_rect = self.rect()
        player_rect = player.rect()
        ai_rect = ai.rect()

        # Paddle collisions
        if ball_rect.colliderect(player_rect):
            self.x = player_rect.right
            self.velocity_x *= -1
            if self.snd_paddle_hit:
                self.snd_paddle_hit.play()

        elif ball_rect.colliderect(ai_rect):
            self.x = ai_rect.left - self.width
            self.velocity_x *= -1
            if self.snd_paddle_hit:
                self.snd_paddle_hit.play()

        # Wall collisions
        if self.y <= 0:
            self.y = 0
            self.velocity_y *= -1
            if self.snd_wall_bounce:
                self.snd_wall_bounce.play()
        elif self.y + self.height >= self.screen_height:
            self.y = self.screen_height - self.height
            self.velocity_y *= -1
            if self.snd_wall_bounce:
                self.snd_wall_bounce.play()

    def reset(self):
        self.x = self.screen_width // 2
        self.y = self.screen_height // 2
        self.velocity_x *= -1
        self.velocity_y = 7 if self.velocity_y > 0 else -7
        if self.snd_score:
            self.snd_score.play()

    def set_sounds(self, paddle_hit, wall_bounce, score):
        self.snd_paddle_hit = paddle_hit
        self.snd_wall_bounce = wall_bounce
        self.snd_score = score
