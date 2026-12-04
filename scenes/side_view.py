import pygame

from player import Player
from settings import SCREEN_HEIGHT, SCREEN_WIDTH


WORLD_WIDTH = 2500
FLOOR_Y = 710
CORRIDOR_TOP = 160
ROOM_ORDER = ("living_room", "bathroom", "kitchen", "study")
FLOOR_TWO_ROOM_ORDER = ("brothers_room", "parents_room", "my_room", "upstairs_bathroom")
ROOM_LABELS = {
    "living_room": "SALON",
    "bathroom": "LAZIENKA",
    "kitchen": "KUCHNIA",
    "study": "GABINET",
    "brothers_room": "POKÓJ BRATA",
    "parents_room": "POKÓJ RODZICÓW",
    "my_room": "MÓJ POKÓJ",
    "upstairs_bathroom": "ŁAZIENKA",
}
DOOR_CENTERS = (520, 1030, 1540, 2050)
LIGHT_RADIUS = 190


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
        self.corridor_light_on = True
        self.stairs = pygame.Rect(45, FLOOR_Y - 150, 190, 150)
        # Only pick up/show the key on floor 1; it rests on the floor beside stairs.
        self.key_rect = pygame.Rect(self.stairs.right + 35, FLOOR_Y - 24, 28, 14)
        self.light_switch = pygame.Rect(350, FLOOR_Y - 46, 28, 38)
        self.doors = {
            room_id: pygame.Rect(center - 75, FLOOR_Y - 160, 150, 160)
            for room_id, center in zip(ROOM_ORDER, DOOR_CENTERS)
        }

    def enter_room(self, room_id):
        if room_id in FLOOR_TWO_ROOM_ORDER:
            room_index = FLOOR_TWO_ROOM_ORDER.index(room_id)
            door_id = ROOM_ORDER[room_index]
        elif room_id in ROOM_ORDER:
            door_id = room_id
        else:
            door_id = None

        if door_id in self.doors:
            self.player.rect.centerx = self.doors[door_id].centerx
            self.player.rect.bottom = FLOOR_Y
        elif room_id == "corridor":
            self.player.rect.center = (SCREEN_WIDTH // 2, FLOOR_Y - self.player.rect.height // 2)
        self._update_camera()

    def _nearby_door(self):
        room_order = ROOM_ORDER if self.floor_number == 1 else FLOOR_TWO_ROOM_ORDER
        for index, door in enumerate(self.doors.values()):
            if self.player.rect.colliderect(door.inflate(24, 0)):
                return room_order[index]
        return None

    def _nearby_stairs(self):
        return self.player.rect.colliderect(self.stairs)

    def _screen_rect(self, rect):
        return rect.move(-self.camera_x, 0)

    def _player_near_key(self):
        return self.player.rect.colliderect(self.key_rect.inflate(55, 35))

    def _near_light_switch(self):
        return self.player.rect.colliderect(self.light_switch.inflate(50, 35))

    def handle_event(self, event):
        # The key exists on floor 1 only. Clicking its world position picks it up.
        if (self.floor_number == 1 and event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1 and not self.has_key):
            if self._screen_rect(self.key_rect).collidepoint(event.pos) and self._player_near_key():
                self.has_key = True

        if event.type == pygame.KEYDOWN and event.key == pygame.K_e:
            if self._near_light_switch():
                self.corridor_light_on = not self.corridor_light_on
                return None

            if self._nearby_stairs():
                self.floor_number = 2 if self.floor_number == 1 else 1
                self.player.rect.centerx = self.stairs.centerx
                self.player.rect.bottom = FLOOR_Y
                self._update_camera()
                return None

            room_id = self._nearby_door()
            if room_id:
                if self.floor_number == 1 and room_id == "study" and not self.study_unlocked:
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

    def _apply_darkness(self, screen):
        mask = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        mask.fill((34, 34, 34))
        center = self.player.rect.centerx - self.camera_x, self.player.rect.centery
        center_x = max(-LIGHT_RADIUS, min(SCREEN_WIDTH + LIGHT_RADIUS, center[0]))
        center_y = max(-LIGHT_RADIUS, min(SCREEN_HEIGHT + LIGHT_RADIUS, center[1]))
        for radius in range(LIGHT_RADIUS, 0, -5):
            brightness = 34 + int(215 * (1 - radius / LIGHT_RADIUS))
            pygame.draw.circle(mask, (brightness, brightness, brightness),
                               (center_x, center_y), radius)
        screen.blit(mask, (0, 0), special_flags=pygame.BLEND_RGB_MULT)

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

        # Render the key only on the first floor until it has been collected.
        if self.floor_number == 1 and not self.has_key:
            screen_key = self._screen_rect(self.key_rect)
            self._draw_key_icon(screen, screen_key.x, screen_key.y, scale=1)
            if self._player_near_key():
                hint = self.small_font.render("Kliknij klucz", True, (255, 230, 80))
                screen.blit(hint, (screen_key.x - 20, screen_key.y - 30))

        switch_screen = self._screen_rect(self.light_switch)
        pygame.draw.rect(screen, (35, 35, 35), switch_screen.inflate(6, 6), border_radius=5)
        switch_color = (245, 220, 100) if self.corridor_light_on else (100, 65, 50)
        pygame.draw.rect(screen, switch_color, switch_screen, border_radius=4)

        room_order = ROOM_ORDER if self.floor_number == 1 else FLOOR_TWO_ROOM_ORDER
        for index, door in enumerate(self.doors.values()):
            room_id = room_order[index]
            screen_door = self._screen_rect(door)
            pygame.draw.rect(screen, (139, 69, 19), screen_door)
            pygame.draw.rect(screen, (220, 180, 120), screen_door, 4)
            label = self.font.render(ROOM_LABELS[room_id], True, (255, 255, 255))
            screen.blit(label, label.get_rect(center=(screen_door.centerx, screen_door.top - 24)))
            if self.floor_number == 1 and room_id == "study" and not self.study_unlocked:
                lock_text = self.small_font.render("KLODKA", True, (255, 220, 80))
                screen.blit(lock_text, lock_text.get_rect(center=(screen_door.centerx, screen_door.centery)))

        player_screen_rect = self._screen_rect(self.player.rect)
        pygame.draw.rect(screen, self.player.color, player_screen_rect)

        if not self.corridor_light_on:
            self._apply_darkness(screen)

        title = self.font.render(f"Korytarz - pietro {self.floor_number}", True, (255, 255, 255))
        screen.blit(title, (20, 20))
        if self.has_key:
            self._draw_key_icon(screen, SCREEN_WIDTH - 65, 20, scale=1)

        if self._near_light_switch():
            prompt_text = "E: wlacz swiatlo" if not self.corridor_light_on else "E: wylacz swiatlo"
        elif self._nearby_stairs():
            prompt_text = "Nacisnij E, aby zmienic pietro"
        else:
            room_id = self._nearby_door()
            if self.floor_number == 1 and room_id == "study" and not self.study_unlocked:
                prompt_text = "Zamkniete - znajdz klucz obok schodow" if not self.has_key else "Nacisnij E, aby odblokowac; potem E, aby wejsc"
            elif room_id:
                prompt_text = f"Nacisnij E, aby wejsc: {ROOM_LABELS[room_id]}"
            else:
                prompt_text = "Podejdz do przelacznika, drzwi lub kliknij klucz"
        hint = self.small_font.render(prompt_text, True, (220, 220, 220))
        screen.blit(hint, (20, 60))
