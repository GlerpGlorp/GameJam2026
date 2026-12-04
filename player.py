import pygame


class Player:
    def __init__(self, x, y, width=40, height=60, color=(50, 150, 255), speed=5):
        self.rect = pygame.Rect(x, y, width, height)
        self.color = color
        self.speed = speed

    def move(self, dx, dy, bounds):
        self.rect.x += dx * self.speed
        self.rect.y += dy * self.speed
        self.rect.clamp_ip(bounds)

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, self.rect)
