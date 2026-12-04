import pygame

from player import Player
from settings import SCREEN_HEIGHT, SCREEN_WIDTH


class SideView:
    def __init__(self):
        self.player = Player(100, 650, width=40, height=60)
        self.door = pygame.Rect(650, 550, 100, 160)
        self.floor = pygame.Rect(0, 710, SCREEN_WIDTH, 90)
        self.font = pygame.font.Font(None, 42)

    def handle_event(self, event):
        if (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                and self.door.collidepoint(event.pos)):
            return "top"
        return None

    def update(self):
        keys = pygame.key.get_pressed()
        dx = int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - int(
            keys[pygame.K_a] or keys[pygame.K_LEFT]
        )
        self.player.move(dx, 0, pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        self.player.rect.bottom = min(self.player.rect.bottom, self.floor.top)

    def draw(self, screen):
        screen.fill((0, 0, 0))
        pygame.draw.rect(screen, (80, 80, 80), self.floor)
        pygame.draw.rect(screen, (139, 69, 19), self.door)
        self.player.draw(screen)

        label = self.font.render("Side view - click the brown door", True, (255, 255, 255))
        screen.blit(label, (20, 20))
