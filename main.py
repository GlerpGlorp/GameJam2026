import pygame
import sys
from settings import *


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Name_of_the_game")
        self.clock = pygame.time.Clock()
        self.running = True

        self.view = "side"
        self.font = pygame.font.Font(None, 42)

        # A simple side-view player represented by a rectangle.
        self.player_rect = pygame.Rect(100, 650, 40, 60)
        self.side_speed = 5

        # Brown door in the side view.
        self.door_rect = pygame.Rect(650, 550, 100, 160)

        # Top-down room walls and player.
        self.top_player_rect = pygame.Rect(380, 380, 40, 40)
        self.top_speed = 5

    def events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and self.view == "side":
                    if self.door_rect.collidepoint(event.pos):
                        self.enter_top_down()

                elif event.button == 1 and self.view == "top":
                    if self.top_door_rect.collidepoint(event.pos):
                        self.enter_side_view()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False

    def enter_top_down(self):
        self.view = "top"
        self.top_door_rect = pygame.Rect(350, 710, 100, 50)

    def enter_side_view(self):
        self.view = "side"

    def update(self):
        keys = pygame.key.get_pressed()

        if self.view == "side":
            if keys[pygame.K_a] or keys[pygame.K_LEFT]:
                self.player_rect.x -= self.side_speed
            if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
                self.player_rect.x += self.side_speed

            self.player_rect.x = max(0, min(SCREEN_WIDTH - self.player_rect.width,
                                             self.player_rect.x))

        else:
            if keys[pygame.K_w] or keys[pygame.K_UP]:
                self.top_player_rect.y -= self.top_speed
            if keys[pygame.K_s] or keys[pygame.K_DOWN]:
                self.top_player_rect.y += self.top_speed
            if keys[pygame.K_a] or keys[pygame.K_LEFT]:
                self.top_player_rect.x -= self.top_speed
            if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
                self.top_player_rect.x += self.top_speed

            self.top_player_rect.x = max(20, min(SCREEN_WIDTH - 20 - self.top_player_rect.width,
                                                  self.top_player_rect.x))
            self.top_player_rect.y = max(20, min(SCREEN_HEIGHT - 70 - self.top_player_rect.height,
                                                  self.top_player_rect.y))

    def draw(self):
        self.screen.fill((0, 0, 0))

        if self.view == "side":
            pygame.draw.rect(self.screen, (80, 80, 80),
                             (0, 710, SCREEN_WIDTH, 90))
            pygame.draw.rect(self.screen, (139, 69, 19), self.door_rect)
            pygame.draw.rect(self.screen, (50, 150, 255), self.player_rect)

            title = self.font.render("Side view - click the brown door", True, (255, 255, 255))
            self.screen.blit(title, (20, 20))

        else:
            pygame.draw.rect(self.screen, (160, 160, 160),
                             (20, 20, SCREEN_WIDTH - 40, SCREEN_HEIGHT - 40),
                             20)

            pygame.draw.rect(self.screen, (139, 69, 19), self.top_door_rect)
            pygame.draw.rect(self.screen, (50, 150, 255), self.top_player_rect)

            title = self.font.render("Top-down room - click brown door to return", True,
                                     (255, 255, 255))
            self.screen.blit(title, (20, 20))

        pygame.display.flip()

    def run(self):
        while self.running:
            self.events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()


if __name__ == '__main__':
    game = Game()
    game.run()
