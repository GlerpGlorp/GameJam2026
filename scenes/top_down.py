import pygame

from player import Player
from settings import SCREEN_HEIGHT, SCREEN_WIDTH


class TopDown:
    def __init__(self):
        self.player = Player(380, 380, width=40, height=40)
        self.door = pygame.Rect(350, 710, 100, 50)
        self.room = pygame.Rect(20, 20, SCREEN_WIDTH - 40, SCREEN_HEIGHT - 40)
        self.font = pygame.font.Font(None, 42)

    def handle_event(self, event):
        if (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                and self.door.collidepoint(event.pos)):
            return "side"
        return None

    def update(self):
        keys = pygame.key.get_pressed()
        dx = int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - int(
            keys[pygame.K_a] or keys[pygame.K_LEFT]
        )
        dy = int(keys[pygame.K_s] or keys[pygame.K_DOWN]) - int(
            keys[pygame.K_w] or keys[pygame.K_UP]
        )
        self.player.move(dx, dy, self.room.inflate(-20, -20))

    def draw(self, screen):
        screen.fill((0, 0, 0))
        pygame.draw.rect(screen, (160, 160, 160), self.room, 20)
        pygame.draw.rect(screen, (139, 69, 19), self.door)
        self.player.draw(screen)

        label = self.font.render("Top-down view - click the door to return", True,
                                 (255, 255, 255))
        screen.blit(label, (20, 20))
