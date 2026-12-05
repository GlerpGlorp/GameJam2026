import pygame

from player import Player
from settings import SCREEN_HEIGHT, SCREEN_WIDTH
from ui_tasks import draw_task_list


WORLD_WIDTH = 2500
FLOOR_Y = 710
CORRIDOR_TOP = 160
ROOM_ORDER = ("living_room", "bathroom", "kitchen", "study")
FLOOR_TWO_ROOM_ORDER = ("brothers_room", "parents_room", "my_room", "upstairs_bathroom")
ROOM_LABELS = {
    "living_room": "SALON", "bathroom": "LAZIENKA", "kitchen": "KUCHNIA",
    "study": "BIURO OJCA", "brothers_room": "POKOJ BRATA",
    "parents_room": "POKOJ RODZICOW", "my_room": "MOJ POKOJ",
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
        self.study_unlocked = False
        self.facing = (1, 0)
        self.corridor_light_on = {1: True, 2: True}
        self.stairs = pygame.Rect(45, FLOOR_Y - 150, 190, 150)
        self.light_switches = {
            1: pygame.Rect(280, FLOOR_Y - 46, 28, 38),
            2: pygame.Rect(280, FLOOR_Y - 46, 28, 38),
        }
        self.doors = {
            room_id: pygame.Rect(center - 75, FLOOR_Y - 160, 150, 160)
            for room_id, center in zip(ROOM_ORDER, DOOR_CENTERS)
        }
        self.stair_transition_started = None
        self.stair_transition_switched = False
        self.rain_windows = [pygame.Rect(x, 72, 150, 70) for x in (330, 820, 1310, 1800, 2290)]

    def _say(self, text, duration=4500):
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
        order = ROOM_ORDER if self.floor_number == 1 else FLOOR_TWO_ROOM_ORDER
        for index, door in enumerate(self.doors.values()):
            if self.player.rect.colliderect(door.inflate(24, 0)):
                return order[index]
        return None

    def _nearby_stairs(self):
        return self.player.rect.colliderect(self.stairs)

    def _near_light_switch(self):
        return self.player.rect.colliderect(self.light_switches[self.floor_number].inflate(50, 35))

    def _screen_rect(self, rect):
        return rect.move(-self.camera_x, 0)

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return None
        if event.key == pygame.K_f:
            self.quest_state["flashlight_on"] = not self.quest_state["flashlight_on"]
            return None
        if event.key != pygame.K_e:
            return None
        if self.stair_transition_started is not None:
            return None
        if self._near_light_switch():
            if self.quest_state["lights_out"]:
                self._say("Nie ma prądu. Światła nie działają.")
            else:
                self.corridor_light_on[self.floor_number] = not self.corridor_light_on[self.floor_number]
            return None
        if self._nearby_stairs():
            self.stair_transition_started = pygame.time.get_ticks()
            self.stair_transition_switched = False
            return None

        room_id = self._nearby_door()
        if room_id == "brothers_room":
            if self.quest_state["meal_ready"]:
                self.quest_state["meal_ready"] = False
                self.quest_state["meal_delivered"] = True
                self._say("Zostawiłem kolację pod drzwiami brata.")
            else:
                self._say("Nie powinienem teraz wchodzić do pokoju. Brat śpi.")
            return None
        if room_id:
            if self.floor_number == 1 and room_id == "study" and not self.study_unlocked:
                if not self.quest_state["has_key"]:
                    self._say("Biuro ojca jest zamknięte. Potrzebuję klucza.")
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
        if self.stair_transition_started is not None:
            elapsed = pygame.time.get_ticks() - self.stair_transition_started
            if elapsed >= 450 and not self.stair_transition_switched:
                self.floor_number = 2 if self.floor_number == 1 else 1
                self.player.rect.centerx = self.stairs.centerx
                self.player.rect.bottom = FLOOR_Y
                self.stair_transition_switched = True
            if elapsed >= 900:
                self.stair_transition_started = None
                self.stair_transition_switched = False
            self._update_camera()
            return
        keys = pygame.key.get_pressed()
        dx = int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - int(keys[pygame.K_a] or keys[pygame.K_LEFT])
        if dx:
            self.facing = (1 if dx > 0 else -1, 0)
        self.player.rect.x += dx * self.player.speed
        self.player.rect.clamp_ip(pygame.Rect(0, CORRIDOR_TOP, WORLD_WIDTH, FLOOR_Y - CORRIDOR_TOP))
        self.player.rect.bottom = FLOOR_Y
        self._update_camera()

    def _draw_key_icon(self, screen, x, y):
        gold = (255, 205, 45)
        dark = (100, 65, 20)
        pygame.draw.circle(screen, dark, (x + 9, y + 10), 8, 5)
        pygame.draw.circle(screen, gold, (x + 9, y + 10), 7, 3)
        pygame.draw.line(screen, gold, (x + 16, y + 10), (x + 34, y + 10), 5)
        pygame.draw.line(screen, dark, (x + 26, y + 10), (x + 26, y + 17), 4)
        pygame.draw.line(screen, gold, (x + 26, y + 10), (x + 26, y + 16), 2)
        pygame.draw.line(screen, gold, (x + 33, y + 10), (x + 33, y + 15), 3)

    def _draw_rain_windows(self, screen):
        now = pygame.time.get_ticks()
        for index, world_window in enumerate(self.rain_windows):
            window = world_window.move(-self.camera_x, 0)
            if not screen.get_rect().colliderect(window):
                continue
            pygame.draw.rect(screen, (24, 35, 83), window)
            pygame.draw.rect(screen, (100, 150, 205), window, 4)
            pygame.draw.line(screen, (100, 150, 205), window.midtop, window.midbottom, 3)
            pygame.draw.line(screen, (100, 150, 205), window.topleft, window.topright, 3)
            for drop in range(9):
                x = window.x + 12 + drop * 16
                y = window.y + ((now // 18 + drop * 19 + index * 31) % (window.height + 24)) - 12
                pygame.draw.line(screen, (155, 190, 230), (x, y), (x - 5, y + 13), 2)

    def _draw_darkness(self, screen):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill((18, 18, 23))
        center = (self.player.rect.centerx - self.camera_x, self.player.rect.centery)
        flashlight = self.quest_state["flashlight_on"]
        flicker = flashlight and (pygame.time.get_ticks() - self.quest_state["flashlight_epoch"]) % 5000 < 130
        if flashlight and not flicker:
            radius = 240
            pygame.draw.polygon(overlay, (230, 230, 230), [center,
                (center[0] + self.facing[0] * radius, center[1] - 95),
                (center[0] + self.facing[0] * radius, center[1] + 95)])
        else:
            pygame.draw.circle(overlay, (65, 65, 70), center, 35)
        screen.blit(overlay, (0, 0), special_flags=pygame.BLEND_RGB_MULT)

    def _draw_dialogue(self, screen):
        text = self.quest_state["dialogue"]
        if not text or pygame.time.get_ticks() > self.quest_state["dialogue_until"]:
            return
        box = pygame.Rect(24, SCREEN_HEIGHT - 145, SCREEN_WIDTH - 48, 120)
        pygame.draw.rect(screen, (0, 0, 0), box, border_radius=8)
        pygame.draw.rect(screen, (210, 210, 210), box, 2, border_radius=8)
        words, lines, line = text.split(), [], ""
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
            screen.blit(self.dialogue_font.render(line, True, (255, 255, 255)),
                        (box.x + 18, box.y + 24 + index * 38))

    def _draw_stair_fade(self, screen):
        if self.stair_transition_started is None:
            return
        elapsed = pygame.time.get_ticks() - self.stair_transition_started
        alpha = min(255, int(elapsed * 255 / 450)) if elapsed < 450 else max(0, int(255 * (900 - elapsed) / 450))
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill((0, 0, 0))
        overlay.set_alpha(alpha)
        screen.blit(overlay, (0, 0))

    def draw(self, screen):
        screen.fill((28, 28, 28))
        corridor = pygame.Rect(0, CORRIDOR_TOP, WORLD_WIDTH, FLOOR_Y - CORRIDOR_TOP)
        color = (65, 65, 65) if self.floor_number == 1 else (72, 68, 82)
        pygame.draw.rect(screen, color, self._screen_rect(corridor))
        pygame.draw.rect(screen, (100, 100, 100), self._screen_rect(self.floor))
        pygame.draw.line(screen, (125, 125, 125), (-self.camera_x, CORRIDOR_TOP),
                         (WORLD_WIDTH - self.camera_x, CORRIDOR_TOP), 8)
        self._draw_rain_windows(screen)

        stairs = self._screen_rect(self.stairs)
        pygame.draw.rect(screen, (90, 65, 42), stairs)
        for step in range(5):
            rect = pygame.Rect(stairs.left + step * 30, stairs.top + step * 27, stairs.width - step * 30, 27)
            pygame.draw.rect(screen, (150, 120, 85), rect)
        screen.blit(self.small_font.render("SCHODY", True, (255, 255, 255)),
                    (stairs.centerx - 35, stairs.top - 30))

        switch = self._screen_rect(self.light_switches[self.floor_number])
        switch_color = (245, 220, 100) if self.corridor_light_on[self.floor_number] else (100, 65, 50)
        pygame.draw.rect(screen, switch_color, switch, border_radius=4)
        order = ROOM_ORDER if self.floor_number == 1 else FLOOR_TWO_ROOM_ORDER
        for index, door in enumerate(self.doors.values()):
            shown = self._screen_rect(door)
            room_id = order[index]
            pygame.draw.rect(screen, (139, 69, 19), shown)
            pygame.draw.rect(screen, (220, 180, 120), shown, 4)
            label = self.font.render(ROOM_LABELS[room_id], True, (255, 255, 255))
            screen.blit(label, label.get_rect(center=(shown.centerx, shown.top - 24)))
            if self.floor_number == 1 and room_id == "study" and not self.study_unlocked:
                lock = self.small_font.render("KLODKA", True, (255, 220, 80))
                screen.blit(lock, lock.get_rect(center=shown.center))

        pygame.draw.rect(screen, self.player.color, self.player.rect.move(-self.camera_x, 0))
        draw_black_man = getattr(self, "_draw_black_man", None)
        if draw_black_man is not None:
            draw_black_man(screen)
        if not self.corridor_light_on[self.floor_number] or self.quest_state["lights_out"]:
            self._draw_darkness(screen)
        screen.blit(self.font.render(f"Korytarz - pietro {self.floor_number}", True,
                                     (255, 255, 255)), (20, 20))
        if self.quest_state["has_key"]:
            self._draw_key_icon(screen, SCREEN_WIDTH - 65, 20)
        if self.quest_state["basement_key"]:
            screen.blit(self.small_font.render("KLUCZ DO PIWNICY", True, (255, 220, 50)), (20, 92))
        if self.quest_state["meal_ready"]:
            screen.blit(self.small_font.render("TALERZ Z JEDZENIEM", True, (255, 230, 150)),
                        (SCREEN_WIDTH - 190, 48))
        draw_task_list(screen, self.quest_state)

        if self._near_light_switch():
            prompt = "Brak prądu - światła nie działają" if self.quest_state["lights_out"] else "E: przełącz światło"
        elif self._nearby_stairs():
            prompt = "Naciśnij E, aby zmienić piętro"
        else:
            room_id = self._nearby_door()
            if room_id == "brothers_room":
                prompt = "E: zostaw kolację" if self.quest_state["meal_ready"] else "E: brat śpi - nie wchodź"
            elif self.floor_number == 1 and room_id == "study" and not self.study_unlocked:
                prompt = "Znajdź klucz w łazience" if not self.quest_state["has_key"] else "E: odblokuj, potem E: wejdź"
            elif room_id:
                prompt = f"E: wejdź - {ROOM_LABELS[room_id]}"
            else:
                prompt = "Podejdź do drzwi, przełącznika lub schodów"
        screen.blit(self.small_font.render(prompt, True, (220, 220, 220)), (20, 60))
        self._draw_dialogue(screen)
        self._draw_stair_fade(screen)
