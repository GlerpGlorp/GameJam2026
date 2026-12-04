import pygame
import sys
from settings import *


class Game:
    def __init__(self):
        # Inicjalizacja gry
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Name_of_the_game")
        self.clock = pygame.time.Clock()
        self.running = True

    def events(self):
        # Obsługa zdarzeń (klawiatura, mysz, zamykanie okna)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                pygame.quit()
                sys.exit()

    def update(self):
        # Aktualizacja stanu gry (np. ruch gracza, kolizje)
        pass

    def draw(self):
        # Rysowanie na ekranie
        self.screen.fill((0, 0, 0))  # Czarne tło

        # Tutaj dodasz rysowanie innych obiektów (np. self.all_sprites.draw(self.screen))

        pygame.display.update()

    def run(self):
        # Główna pętla gry
        while self.running:
            self.events()
            self.update()
            self.draw()
            self.clock.tick(FPS)


if __name__ == '__main__':
    game = Game()
    game.run()
