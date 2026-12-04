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
        self.doors = {
            "kitchen": pygame.Rect(80, corridor_y, 130, door_height),
            "bedroom": pygame.Rect(260, corridor_y, 100, door_height),
            "living_room": pygame.Rect(410, corridor_y, 100, door_height),
            "study": pygame.Rect(560, corridor_y, 100, door_height),
        }
        self.labels = {
            "kitchen": "KUCHNIA",
            "bedroom": "SYPIALNIA",
            "living_room": "SALON",
            "study": "GABINET",
        }

    def enter_room(self, room_id):
        """Return from an interior to a safe spot in the middle of the hall."""
        if room_id == "corridor":
            self.player.rect.center = (SCREEN_WIDTH // 2, self.floor.top - self.player.rect.height // 2)

    def _nearby_door(self):
        for room_id, door in self.doors.items():
            if self.player.rect.colliderect(door):
                return room_id
        return None

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_e:
            room_id = self._nearby_door()
            if room_id:
                return "top", room_id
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
        pygame.draw.rect(screen, (65, 65, 65), (0, 160, SCREEN_WIDTH, 550))
        pygame.draw.rect(screen, (100, 100, 100), self.floor)

        for room_id, door in self.doors.items():
            pygame.draw.rect(screen, (139, 69, 19), door)
            pygame.draw.rect(screen, (220, 180, 120), door, 4)
            label = self.font.render(self.labels[room_id], True, (255, 255, 255))
            screen.blit(label, label.get_rect(center=(door.centerx, door.top - 24)))

        self.player.draw(screen)
        title = self.font.render("Widok boczny - korytarz", True, (255, 255, 255))
        screen.blit(title, (20, 20))

        room_id = self._nearby_door()
        if room_id:
            prompt_text = f"Nacisnij E, aby wejsc: {self.labels[room_id]}"
        else:
            prompt_text = "W korytarzu sa 4 drzwi - podejdz do jednych i nacisnij E"
        hint = self.font.render(prompt_text, True, (220, 220, 220))
        screen.blit(hint, (20, 60))
