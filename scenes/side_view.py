import pygame

from player import Player
from settings import SCREEN_HEIGHT, SCREEN_WIDTH


WORLD_WIDTH = 2500
FLOOR_Y = 710
CORRIDOR_TOP = 160
ROOMS_BY_FLOOR = {
    1: ("living_room", "bathroom", "kitchen", "study"),
    2: ("brother_room", "my_room", "parents_room", "toilet"),
}
ROOM_LABELS_BY_FLOOR = {
    1: {
        "living_room": "SALON",
        "bathroom": "LAZIENKA",
        "kitchen": "KUCHNIA",
        "study": "GABINET",
    },
    2: {
        "brother_room": "POKOJ BRATA",
        "my_room": "MOJ POKOJ",
        "parents_room": "POKOJ RODZICOW",
        "toilet": "TOALETA",
    },
}
DOOR_CENTERS = (520, 1030, 1540, 2050)


class SideView:
    def __init__(self):
        self.player = Player(100, FLOOR_Y - 60, width=40, height=60)
        self.floor = pygame.Rect(0, FLOOR_Y, WORLD_WIDTH, SCREEN_HEIGHT - FLOOR_Y)
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 28)
        self.camera_x = 0
        self.floor_number = 1

        self.has_key = False
        self.study_unlocked = False
        self.stairs = pygame.Rect(45, FLOOR_Y - 150, 190, 150)

        # Place the key on the floor to the right of the stairs, not above them.
        self.key_rect = pygame.Rect(self.stairs.right + 35, FLOOR_Y - 24, 28, 14)
        self._build_floor_doors()

    def _build_floor_doors(self):
        room_ids = ROOMS_BY_FLOOR[self.floor_number]
        self.doors = {
            room_id: pygame.Rect(center - 75, FLOOR_Y - 160, 150, 160)
            for room_id, center in zip(room_ids, DOOR_CENTERS)
        }

    def enter_room(self, room_id):
        if room_id in self.doors:
            self.player.rect.centerx = self.doors[room_id].centerx
            self.player.rect.bottom = FLOOR_Y
        elif room_id == "corridor":
            self.player.rect.center = (SCREEN_WIDTH // 2, FLOOR_Y - self.player.rect.height // 2)
        self._update_camera()

    def _nearby_door(self):
        for room_id, door in self.doors.items():
            if self.player.rect.colliderect(door.inflate(24, 0)):
                return room_id
        return None

    def _nearby_stairs(self):
        return self.player.rect.colliderect(self.stairs)

    def _screen_rect(self, rect):
        return rect.move(-self.camera_x, 0)

    def _player_near_key(self):
        return self.player.rect.colliderect(self.key_rect.inflate(55, 35))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not self.has_key:
            if self._screen_rect(self.key_rect).collidepoint(event.pos) and self._player_near_key():
                self.has_key = True

        if event.type == pygame.KEYDOWN and event.key == pygame.K_e:
            if self._nearby_stairs():
                self.floor_number = 2 if self.floor_number == 1 else 1
                self._build_floor_doors()
                self.player.rect.centerx = self.stairs.centerx
                self.player.rect.bottom = FLOOR_Y
                self._update_camera()
                return None

            room_id = self._nearby_door()
            if room_id:
                if room_id == "study" and not self.study_unlocked:
                    if not self.has_key:
                        return None
                    self.study_unlocked = True
                    return None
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
        self.player.rect.x += dx * self.player.speed

        corridor_bounds = pygame.Rect(0, CORRIDOR_TOP, WORLD_WIDTH, FLOOR_Y - CORRIDOR_TOP)
        self.player.rect.clamp_ip(corridor_bounds)
        self.player.rect.bottom = FLOOR_Y
        self._update_camera()

    def _draw_key_icon(self, screen, x, y, scale=1):
        yellow = (255, 215, 0)
        pygame.draw.circle(screen, yellow, (x + 8 * scale, y + 8 * scale), 7 * scale, 3 * scale)
        pygame.draw.line(screen, yellow, (x + 15 * scale, y + 8 * scale),
                         (x + 32 * scale, y + 8 * scale), 4 * scale)
        pygame.draw.line(screen, yellow, (x + 25 * scale, y + 8 * scale),
                         (x + 25 * scale, y + 14 * scale), 3 * scale)
        pygame.draw.line(screen, yellow, (x + 31 * scale, y + 8 * scale),
                         (x + 31 * scale, y + 13 * scale), 3 * scale)

    def draw(self, screen):
        screen.fill((28, 28, 28))
        corridor = pygame.Rect(0, CORRIDOR_TOP, WORLD_WIDTH, FLOOR_Y - CORRIDOR_TOP)
        corridor_color = (65, 65, 65) if self.floor_number == 1 else (72, 68, 82)
        pygame.draw.rect(screen, corridor_color, self._screen_rect(corridor))
        pygame.draw.rect(screen, (100, 100, 100), self._screen_rect(self.floor))
        pygame.draw.line(screen, (125, 125, 125), (-self.camera_x, CORRIDOR_TOP),
                         (WORLD_WIDTH - self.camera_x, CORRIDOR_TOP), 8)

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

        if self.floor_number == 1 and not self.has_key:
            screen_key = self._screen_rect(self.key_rect)
            self._draw_key_icon(screen, screen_key.x, screen_key.y, scale=1)
            if self._player_near_key():
                hint = self.small_font.render("Kliknij klucz", True, (255, 230, 80))
                screen.blit(hint, (screen_key.x - 20, screen_key.y - 30))

        room_labels = ROOM_LABELS_BY_FLOOR[self.floor_number]
        for room_id, door in self.doors.items():
            screen_door = self._screen_rect(door)
            pygame.draw.rect(screen, (139, 69, 19), screen_door)
            pygame.draw.rect(screen, (220, 180, 120), screen_door, 4)
            label = self.font.render(room_labels[room_id], True, (255, 255, 255))
            screen.blit(label, label.get_rect(center=(screen_door.centerx, screen_door.top - 24)))
            if room_id == "study" and not self.study_unlocked:
                lock_text = self.small_font.render("KLODKA", True, (255, 220, 80))
                screen.blit(lock_text, lock_text.get_rect(center=(screen_door.centerx, screen_door.centery)))

        player_screen_rect = self._screen_rect(self.player.rect)
        pygame.draw.rect(screen, self.player.color, player_screen_rect)
        title = self.font.render(f"Korytarz - pietro {self.floor_number}", True, (255, 255, 255))
        screen.blit(title, (20, 20))

        if self.has_key:
            self._draw_key_icon(screen, SCREEN_WIDTH - 65, 20, scale=1)

        if self._nearby_stairs():
            prompt_text = "Nacisnij E, aby zmienic pietro"
        else:
            room_id = self._nearby_door()
            if room_id == "study" and not self.study_unlocked:
                prompt_text = "Zamkniete - znajdz klucz obok schodow" if not self.has_key else "Nacisnij E, aby odblokowac; potem E, aby wejsc"
            elif room_id:
                prompt_text = f"Nacisnij E, aby wejsc: {room_labels[room_id]}"
            else:
                prompt_text = "Podejdz do drzwi lub kliknij klucz obok schodow"
        hint = self.small_font.render(prompt_text, True, (220, 220, 220))
        screen.blit(hint, (20, 60))
