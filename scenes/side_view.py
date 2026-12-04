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


class SideView:
    def __init__(self, quest_state):
        self.quest_state = quest_state
        self.player = Player(100, FLOOR_Y - 60, width=40, height=60)
        self.floor = pygame.Rect(0, FLOOR_Y, WORLD_WIDTH, SCREEN_HEIGHT - FLOOR_Y)
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        self.dialogue_font = pygame.font.Font(None, 34)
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

    def _say(self, text, duration=3500):
        self.quest_state["dialogue"] = text
        self.quest_state["dialogue_until"] = pygame.time.get_ticks() + duration

    def enter_room(self, room_id):
        if room_id in FLOOR_TWO_ROOM_ORDER:
            door_id = ROOM_ORDER[FLOOR_TWO_ROOM_ORDER.index(room_id)]
        elif room_id in ROOM_ORDER:
            door_id = room_id
        else:
            door_id = None
        if door_id in self.doors:
            self.floor_number = 2 if room_id in FLOOR_TWO_ROOM_ORDER else 1
            self.player.rect.centerx = self.doors[door_id].centerx
            self.player.rect.bottom = FLOOR_Y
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
                self._say("Znalazłem żółty klucz.")

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_f:
                self.quest_state["flashlight_on"] = not self.quest_state["flashlight_on"]
                return None

            if event.key == pygame.K_e:
                if self._near_light_switch():
                    if self.quest_state["lights_out"]:
                        self._say("Nie ma prądu. Światła nie działają.")
                    else:
                        self.corridor_light_on[self.floor_number] = not self.corridor_light_on[self.floor_number]
                    return None

                if self._nearby_stairs():
                    self.floor_number = 2 if self.floor_number == 1 else 1
                    self.player.rect.centerx = self.stairs.centerx
                    self.player.rect.bottom = FLOOR_Y
                    self._update_camera()
                    return None

                room_id = self._nearby_door()
                if room_id == "brothers_room":
                    if self.quest_state["meal_ready"]:
                        self.quest_state["meal_ready"] = False
                        self.quest_state["meal_delivered"] = True
                        self._say("Zostawiłem kolację pod drzwiami brata.")
                    else:
                        self._say("Nie powinienem teraz wchodzić. Brat śpi.")
                    return None

                if room_id:
                    if self.floor_number == 1 and room_id == "study" and not self.study_unlocked:
                        if not self.has_key:
                            self._say("Gabinet jest zamknięty. Potrzebuję klucza.")
                            return None
                        self.study_unlocked = True
                        self._say("Odblokowałem biuro ojca. Naciśnij E ponownie, żeby wejść.")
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

    def _draw_key_icon(self, screen, x, y):
        yellow = (255, 215, 0)
        pygame.draw.circle(screen, yellow, (x + 8, y + 8), 7, 3)
        pygame.draw.line(screen, yellow, (x + 15, y + 8), (x + 32, y + 8), 4)
        pygame.draw.line(screen, yellow, (x + 25, y + 8), (x + 25, y + 14), 3)
        pygame.draw.line(screen, yellow, (x + 31, y + 8), (x + 31, y + 13), 3)

    def _apply_darkness(self, screen):
        mask = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        mask.fill((18, 18, 23))
        center = (self.player.rect.centerx - self.camera_x, self.player.rect.centery)
        radius = 260 if self.quest_state["flashlight_on"] else 45
        for current_radius in range(radius, 0, -4):
            brightness = 35 + int(220 * (1 - current_radius / radius))
            pygame.draw.circle(mask, (brightness, brightness, brightness), center, current_radius)
        screen.blit(mask, (0, 0), special_flags=pygame.BLEND_RGB_MULT)

    def _draw_tasks(self, screen):
        tasks = [
            ("Podaj kolacje bratu", self.quest_state["meal_delivered"]),
            ("Zbierz zabawki do pudelka", self.quest_state["toys_delivered"]),
            ("Sprawdz biuro ojca", self.quest_state["office_seen"]),
        ]
        if self.quest_state["toys_delivered"] and self.quest_state["meal_delivered"]:
            tasks.append(("Idz do lazienki na dole", self.quest_state["bathroom_done"]))
        y = 105
        for text, done in tasks:
            rendered = self.small_font.render(f"{'[x]' if done else '[ ]'} {text}", True,
                                              (150, 240, 150) if done else (255, 255, 255))
            screen.blit(rendered, (SCREEN_WIDTH - rendered.get_width() - 15, y))
            y += 24

    def _draw_dialogue(self, screen):
        text = self.quest_state["dialogue"]
        if not text or pygame.time.get_ticks() > self.quest_state["dialogue_until"]:
            return
        box = pygame.Rect(24, SCREEN_HEIGHT - 145, SCREEN_WIDTH - 48, 120)
        pygame.draw.rect(screen, (0, 0, 0), box, border_radius=8)
        pygame.draw.rect(screen, (210, 210, 210), box, 2, border_radius=8)
        words = text.split()
        lines, line = [], ""
        for word in words:
            candidate = f"{line} {word}".strip()
            if self.dialogue_font.size(candidate)[0] > box.width - 36:
                lines.append(line)
                line = word
            else:
                line = candidate
        if line:
            lines.append(line)
        for index, line in enumerate(lines[:2]):
            rendered = self.dialogue_font.render(line, True, (255, 255, 255))
            screen.blit(rendered, (box.x + 18, box.y + 24 + index * 38))

    def draw(self, screen):
        screen.fill((28, 28, 28))
        corridor = pygame.Rect(0, CORRIDOR_TOP, WORLD_WIDTH, FLOOR_Y - CORRIDOR_TOP)
        color = (65, 65, 65) if self.floor_number == 1 else (72, 68, 82)
        pygame.draw.rect(screen, color, self._screen_rect(corridor))
        pygame.draw.rect(screen, (100, 100, 100), self._screen_rect(self.floor))
        pygame.draw.line(screen, (125, 125, 125), (-self.camera_x, CORRIDOR_TOP),
                         (WORLD_WIDTH - self.camera_x, CORRIDOR_TOP), 8)

        stairs = self._screen_rect(self.stairs)
        pygame.draw.rect(screen, (90, 65, 42), stairs)
        for step in range(5):
            step_rect = pygame.Rect(stairs.left + step * 30, stairs.top + step * 27,
                                    stairs.width - step * 30, 27)
            pygame.draw.rect(screen, (150, 120, 85), step_rect)
        screen.blit(self.small_font.render("SCHODY", True, (255, 255, 255)),
                    (stairs.centerx - 35, stairs.top - 30))

        if self.floor_number == 1 and not self.has_key:
            key = self._screen_rect(self.key_rect)
            self._draw_key_icon(screen, key.x, key.y)
            if self._player_near_key():
                screen.blit(self.small_font.render("Kliknij klucz", True, (255, 230, 80)),
                            (key.x - 20, key.y - 30))

        switch = self._screen_rect(self.light_switches[self.floor_number])
        switch_color = (245, 220, 100) if self.corridor_light_on[self.floor_number] else (100, 65, 50)
        pygame.draw.rect(screen, switch_color, switch, border_radius=4)

        order = ROOM_ORDER if self.floor_number == 1 else FLOOR_TWO_ROOM_ORDER
        for index, door in enumerate(self.doors.values()):
            room_id = order[index]
            shown = self._screen_rect(door)
            pygame.draw.rect(screen, (139, 69, 19), shown)
            pygame.draw.rect(screen, (220, 180, 120), shown, 4)
            label = self.font.render(ROOM_LABELS[room_id], True, (255, 255, 255))
            screen.blit(label, label.get_rect(center=(shown.centerx, shown.top - 24)))
            if self.floor_number == 1 and room_id == "study" and not self.study_unlocked:
                lock = self.small_font.render("KLODKA", True, (255, 220, 80))
                screen.blit(lock, lock.get_rect(center=shown.center))

        pygame.draw.rect(screen, self.player.color, self.player.rect.move(-self.camera_x, 0))
        if not self.corridor_light_on[self.floor_number] or self.quest_state["lights_out"]:
            self._apply_darkness(screen)

        screen.blit(self.font.render(f"Korytarz - pietro {self.floor_number}", True,
                                     (255, 255, 255)), (20, 20))
        if self.has_key:
            self._draw_key_icon(screen, SCREEN_WIDTH - 65, 20)
        if self.quest_state["meal_ready"]:
            screen.blit(self.small_font.render("TALERZ Z JEDZENIEM", True, (255, 230, 150)),
                        (SCREEN_WIDTH - 190, 48))
        self._draw_tasks(screen)

        if self._near_light_switch():
            prompt = "Brak pradu - swiatla nie dzialaja" if self.quest_state["lights_out"] else "E: przelacz swiatlo"
        elif self._nearby_stairs():
            prompt = "Nacisnij E, aby zmienic pietro"
        else:
            room_id = self._nearby_door()
            if room_id == "brothers_room":
                prompt = "E: zostaw kolacje" if self.quest_state["meal_ready"] else "E: brat spi - nie wchodz"
            elif self.floor_number == 1 and room_id == "study" and not self.study_unlocked:
                prompt = "Znajdz klucz" if not self.has_key else "E: odblokuj, potem E: wejdz"
            elif room_id:
                prompt = f"E: wejdz - {ROOM_LABELS[room_id]}"
            else:
                prompt = "Podejdz do drzwi, przelacznika lub kliknij klucz"
        screen.blit(self.small_font.render(prompt, True, (220, 220, 220)), (20, 60))
        self._draw_dialogue(screen)
