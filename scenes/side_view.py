import pygame

from player import Player
from settings import SCREEN_HEIGHT, SCREEN_WIDTH


class SideView:
    def __init__(self):
        self.player = Player(100, 650, width=40, height=60)
        self.floor = pygame.Rect(0, 710, SCREEN_WIDTH, 90)
        self.font = pygame.font.Font(None, 36)

        corridor_y = 550
        door_height = 160

        # Four doors in the side-view corridor.
        # The first door is wider for the future kitchen texture.
        self.doors = {
            "kitchen": pygame.Rect(80, corridor_y, 130, door_height),
            "bedroom": pygame.Rect(260, corridor_y, 100, door_height),
            "living_room": pygame.Rect(410, corridor_y, 100, door_height),
            "study": pygame.Rect(560, corridor_y, 100, door_height),
        }

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for room_id, door in self.doors.items():
                if door.collidepoint(event.pos):
                    return ("top", room_id)
        return None

    def update(self):
        keys = pygame.key.get_pressed()
        dx = int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - int(
            keys[pygame.K_a] or keys[pygame.K_LEFT]
        )
        self.player.move(dx, 0, pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        self.player.rect.bottom = min(self.player.rect.bottom, self.floor.top)

    def draw(self, screen):
        screen.fill((28, 28, 28))

        # Side wall and corridor floor.
        pygame.draw.rect(screen, (65, 65, 65), (0, 160, SCREEN_WIDTH, 550))
        pygame.draw.rect(screen, (100, 100, 100), self.floor)

        # Door labels and identical standard doors.
        labels = {
            "kitchen": "KUCHNIA",
            "bedroom": "SYPIALNIA",
            "living_room": "SALON",
            "study": "GABINET",
        }

        for room_id, door in self.doors.items():
            pygame.draw.rect(screen, (139, 69, 19), door)
            pygame.draw.rect(screen, (220, 180, 120), door, 4)

            label = self.font.render(labels[room_id], True, (255, 255, 255))
            label_rect = label.get_rect(center=(door.centerx, door.top - 24))
            screen.blit(label, label_rect)

        self.player.draw(screen)

        title = self.font.render("Widok boczny - korytarz", True, (255, 255, 255))
        screen.blit(title, (20, 20))

        hint = self.font.render("Kliknij jedno z czterech drzwi", True, (220, 220, 220))
        screen.blit(hint, (20, 60))
