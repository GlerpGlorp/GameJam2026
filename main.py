import random
from settings import *
import pygame
from pygame.locals import *

pygame.init()

class Game:
    def __init__(self):
        ...


screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Name_of_the_game")
clock = pygame.time.Clock()

running = True
while running:
    clock.tick(FPS)
    screen.fill((0, 0, 0))

    for event in pygame.event.get():
        if event.type == QUIT:
            running = False


    pygame.display.update()

pygame.quit()

