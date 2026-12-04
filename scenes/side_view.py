import pygame

from player import Player
from settings import SCREEN_HEIGHT, SCREEN_WIDTH


WORLD_WIDTH = 2100
FLOOR_Y = 710
CORRIDOR_TOP = 160
CAMERA_MARGIN = 120

ROOM_ORDER = ("kitchen", "bedroom", "living_room", "study")
ROOM_LABELS = {
    "kitchen": "KUCHNIA",
    "bedroom": "SYPIALNIA",
    "living_room": "SALON",
    "study": "GABINET",
}


class SideView:
    def __init__(self):
        self.player = Player(100, FLOOR_Y - 60, width=40, height=60)
        self.floor = pygame.Rect(0, FLOOR_Y, WORLD_WIDTH, SCREEN_HEIGHT - FLOOR_Y)
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 28)
        self.camera_x = 0
        self.floor_number = 1

        # Widely spaced doors in a long side-view hallway.
        door_centers = (430, 850, 1270, 1690)
        self.doors = {
            room_id: pygame.Rect(center - 75, FLOOR_Y - 160, 150, 160)
            for room_id, center in zip(ROOM_ORDER, door_centers)
        }
        self.stairs = pygame.Rect(45, FLOOR_Y - 150, 190, 150)

    def enter_room(self, room_id):
        """On room exit, return to that room's doorway in the hallway."""
        if room_id in self.doors:
            door = self.doors[room_id]
            self.player.rect.centerx = door.centerx
            self.player.rect.bottom = FLOOR_Y
        elif room_id == "corridor":
            self.player.rect.center = (SCREEN_WIDTH // 2, FLOOR_Y - self.player.rect.height // 2)

        self._update_camera()

    def _nearby_door(self):
        for room_id, door in self.doors.items():
            if self.player.rect.colliderect(door):
                return room_id
        return None

    def _nearby_stairs(self):
        return self.player.rect.colliderect(self.stairs)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_e:
            if self._nearby_stairs():
                self.floor_number = 2 if self.floor_number == 1 else 1
                # Keep the player by the stairs after changing corridors.
                self.player.rect.centerx = self.stairs.centerx
                self.player.rect.bottom = FLOOR_Y
                self._update_camera()
                return None

            room_id = self._nearby_door()
            if room_id:
                return "top", room_id
        return None

    def _update_camera(self):
        target_x = self.player.rect.centerx - SCREEN_WIDTH // 2
        self.camera_x = max(0, min(WORLD_WIDTH - SCREEN_WIDTH, target_x))

    def update(self):
        keys = pygame.key.get_pressed()
        dx = int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - int(
            keys[pygame.K_a] or keys[pygame.K_LEFT]
        )

        # Horizontal corridor walls keep the player in the walkable passage.
        self.player.rect.x += dx * self.player.speed
        self.player.rect.clamp_ip(pygame.Rect(0, CORRIDOR_TOP, WORLD_WIDTH, FLOOR_Y - CORRIDOR_TOP))
        self.player.rect.bottom = FLOOR_Y
        self._update_camera()

    def _screen_rect(self, world_rect):
        return world_rect.move(-self.camera_x, 0)

    def draw(self, screen):
        screen.fill((28, 28, 28))

        # Long corridor and floor, drawn in world coordinates relative to the camera.
        corridor = pygame.Rect(0, CORRIDOR_TOP, WORLD_WIDTH, FLOOR_Y - CORRIDOR_TOP)
        corridor_color = (65, 65, 65) if self.floor_number == 1 else (72, 68, 82)
        pygame.draw.rect(screen, corridor_color, self._screen_rect(corridor))
        pygame.draw.rect(screen, (100, 100, 100), self._screen_rect(self.floor))
        pygame.draw.line(screen, (125, 125, 125),
                         (0 - self.camera_x, CORRIDOR_TOP),
                         (WORLD_WIDTH - self.camera_x, CORRIDOR_TOP), 8)

        # Stairs connect the ground-floor corridor to the second corridor.
        stairs = self._screen_rect(self.stairs)
        pygame.draw.rect(screen, (90, 65, 42), stairs)
        for step in range(5):
            step_rect = pygame.Rect(stairs.left + step * 30, stairs.top + step * 27,
                                    stairs.width - step * 30, 27)
            pygame.draw.rect(screen, (150, 120, 85), step_rect)
            pygame.draw.line(screen, (65, 45, 30), step_rect.bottomleft,
                             step_rect.bottomright, 3)
        stairs_label = self.small_font.render("SCHODY", True, (255, 255, 255))
        screen.blit(stairs_label, (stairs.centerx - stairs_label.get_width() // 2, stairs.top - 30))

        for room_id, door in self.doors.items():
            screen_door = self._screen_rect(door)
            pygame.draw.rect(screen, (139, 69, 19), screen_door)
            pygame.draw.rect(screen, (220, 180, 120), screen_door, 4)
            label = self.font.render(ROOM_LABELS[room_id], True, (255, 255, 255))
            screen.blit(label, label.get_rect(center=(screen_door.centerx, screen_door.top - 24)))

        player_screen_rect = self._screen_rect(self.player.rect)
        pygame.draw.rect(screen, self.player.color, player_screen_rect)

        title = self.font.render(f"Widok boczny - korytarz, pietro {self.floor_number}", True, (255, 255, 255))
        screen.blit(title, (20, 20))

        if self._nearby_stairs():
            destination = "drugiego korytarza" if self.floor_number == 1 else "pierwszego korytarza"
            prompt_text = f"Nacisnij E, aby wejsc do {destination}"
        else:
            room_id = self._nearby_door()
            if room_id:
                prompt_text = f"Nacisnij E, aby wejsc: {ROOM_LABELS[room_id]}"
            else:
                prompt_text = "Podejdz do drzwi lub schodow i nacisnij E"
        hint = self.small_font.render(prompt_text, True, (220, 220, 220))
        screen.blit(hint, (20, 60))
