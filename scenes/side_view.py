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
    "study": "BIURO OJCA",
    "brothers_room": "POKOJ BRATA",
    "parents_room": "POKOJ RODZICOW",
    "my_room": "MOJ POKOJ",
    "upstairs_bathroom": "LAZIENKA",
}
DOOR_CENTERS = (520, 1030, 1540, 2050)
LIGHT_RADIUS = 190


class SideView:
    def __init__(self, quest_state):
        self.quest_state = quest_state
        self.player = Player(100, FLOOR_Y - 60, width=40, height=60)
        self.floor = pygame.Rect(0, FLOOR_Y, WORLD_WIDTH, SCREEN_HEIGHT - FLOOR_Y)
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        self.camera_x = 0
        self.floor_number = 1

        self.has_key = False
        self.study_unlocked = False
        self.corridor_light_on = {1: True, 2: True}
        self.stairs = pygame.Rect(45, FLOOR_Y - 150, 190, 150)
        self.key_rect = pygame.Rect(self.stairs.right + 35, FLOOR_Y - 24, 28, 14)
        self.light_switches = {
            1: pygame.Rect(280, FLOOR_Y - 46, 28, 38),
            2: pygame.Rect(280, FLOOR_Y - 46, 28, 38),
        }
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
            self.floor_number = 2 if room_id in FLOOR_TWO_ROOM_ORDER else 1
            self.player.rect.centerx = self.doors[door_id].centerx
            self.player.rect.bottom = FLOOR_Y

        if room_id == "brothers_room" and self.quest_state["meal_ready"]:
            # Keep the meal in inventory until the player delivers it at the door.
            pass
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
        return self.player.rect.colliderect(self.light_switches[self.floor_number].inflate(50, 35))

    def handle_event(self, event):
        if (self.floor_number == 1 and event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1 and not self.has_key):
            if self._screen_rect(self.key_rect).collidepoint(event.pos) and self._player_near_key():
                self.has_key = True

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_f:
                self.quest_state["flashlight_on"] = not self.quest_state["flashlight_on"]
                return None

            if event.key == pygame.K_e:
                if self._near_light_switch():
                    self.corridor_light_on[self.floor_number] = not self.corridor_light_on[self.floor_number]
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

                    if room_id == "brothers_room" and self.quest_state["meal_ready"]:
                        self.quest_state["meal_ready"] = False
                        self.quest_state["meal_delivered"] = True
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
        mask.fill((13, 13, 18))
        center_x = self.player.rect.centerx - self.camera_x
        center_y = self.player.rect.centery
        radius = 260 if self.quest_state["flashlight_on"] else 45
        for current_radius in range(radius, 0, -4):
            brightness = 20 + int(235 * (1 - current_radius / radius))
            pygame.draw.circle(mask, (brightness, brightness, brightness),
                               (center_x, center_y), current_radius)
        screen.blit(mask, (0, 0), special_flags=pygame.BLEND_RGB_MULT)

    def _draw_tasks(self, screen):
        tasks = [
            ("Podaj kolacje bratu", self.quest_state["meal_delivered"]),
            ("Zbierz zabawki do pudelka", self.quest_state["toys_delivered"]),
            ("Sprawdz biuro ojca", self.quest_state["office_seen"]),
        ]
        if self.quest_state["meal_delivered"] and self.quest_state["toys_delivered"]:
            tasks.append(("Idz do lazienki na dole", self.quest_state["bathroom_done"]))
        y = 105
        for text, done in tasks:
            mark = "[x]" if done else "[ ]"
            color = (150, 240, 150) if done else (255, 255, 255)
            rendered = self.small_font.render(f"{mark} {text}", True, color)
            screen.blit(rendered, (SCREEN_WIDTH - rendered.get_width() - 15, y))
            y += 24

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

        switch = self._screen_rect(self.light_switches[self.floor_number])
        switch_color = (245, 220, 100) if self.corridor_light_on[self.floor_number] else (100, 65, 50)
        pygame.draw.rect(screen, (35, 35, 35), switch.inflate(6, 6), border_radius=5)
        pygame.draw.rect(screen, switch_color, switch, border_radius=4)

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
        if not self.corridor_light_on[self.floor_number]:
            self._apply_darkness(screen)

        title = self.font.render(f"Korytarz - pietro {self.floor_number}", True, (255, 255, 255))
        screen.blit(title, (20, 20))
        if self.has_key:
            self._draw_key_icon(screen, SCREEN_WIDTH - 65, 20, scale=1)
        if self.quest_state["meal_ready"]:
            plate = self.small_font.render("TALERZ", True, (255, 230, 150))
            screen.blit(plate, (SCREEN_WIDTH - 125, 48))

        self._draw_tasks(screen)
        if self._near_light_switch():
            prompt_text = "E: wlacz swiatlo" if not self.corridor_light_on[self.floor_number] else "E: wylacz swiatlo"
        elif self._nearby_stairs():
            prompt_text = "Nacisnij E, aby zmienic pietro"
        else:
            room_id = self._nearby_door()
            if self.floor_number == 1 and room_id == "study" and not self.study_unlocked:
                prompt_text = "Zamkniete - znajdz klucz" if not self.has_key else "Nacisnij E, aby odblokowac; potem E, aby wejsc"
            elif room_id == "brothers_room" and self.quest_state["meal_ready"]:
                prompt_text = "Nacisnij E, aby zostawic kolacje pod drzwiami brata"
            elif room_id:
                prompt_text = f"Nacisnij E, aby wejsc: {ROOM_LABELS[room_id]}"
            else:
                prompt_text = "Podejdz do drzwi, przelacznika lub kliknij klucz"
        hint = self.small_font.render(prompt_text, True, (220, 220, 220))
        screen.blit(hint, (20, 60))
