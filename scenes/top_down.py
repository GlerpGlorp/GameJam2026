import math
import pygame

from player import Player
from settings import SCREEN_HEIGHT, SCREEN_WIDTH
from ui_tasks import draw_task_list


WALL_THICKNESS = 20
TOY_COLORS = {
    "czerwony klocek": (235, 65, 65),
    "niebieski samochodzik": (65, 130, 245),
    "zielona pilka": (70, 210, 100),
    "zolty mis": (250, 220, 70),
    "fioletowa ksiazka": (175, 90, 220),
}
ROOMS = {
    "kitchen": {"name": "Kuchnia", "color": (130, 112, 78), "bounds": pygame.Rect(40, 40, 720, 720),
                "furniture": [("Szafka", pygame.Rect(80, 110, 230, 70)), ("Lodowka", pygame.Rect(650, 110, 100, 130)),
                              ("Stol", pygame.Rect(320, 390, 180, 100)), ("Mikrofalowka", pygame.Rect(470, 120, 105, 75))]},
    "bathroom": {"name": "Lazienka na dole", "color": (90, 125, 145), "bounds": pygame.Rect(60, 40, 680, 720),
                 "furniture": [("Wanna", pygame.Rect(100, 110, 260, 100)), ("Umywalka", pygame.Rect(540, 130, 120, 75)),
                               ("Toaleta", pygame.Rect(560, 440, 90, 110))]},
    "living_room": {"name": "Salon", "color": (85, 110, 82), "bounds": pygame.Rect(30, 70, 740, 660),
                    "furniture": [("Sofa", pygame.Rect(80, 540, 300, 90)), ("Telewizor", pygame.Rect(600, 150, 130, 35)),
                                  ("Stolik", pygame.Rect(350, 390, 170, 90))]},
    "study": {"name": "Biuro ojca", "color": (76, 96, 116), "bounds": pygame.Rect(80, 40, 640, 720),
              "furniture": [("Biurko", pygame.Rect(500, 140, 170, 90)), ("Komputer", pygame.Rect(535, 105, 100, 30)),
                            ("Regal", pygame.Rect(100, 520, 220, 110))]},
    "brothers_room": {"name": "Pokoj brata", "color": (85, 110, 82), "bounds": pygame.Rect(30, 70, 740, 660),
                      "furniture": [("Lozko", pygame.Rect(80, 540, 300, 90)), ("Biurko", pygame.Rect(600, 150, 130, 70))]},
    "parents_room": {"name": "Pokoj rodzicow", "color": (76, 96, 116), "bounds": pygame.Rect(80, 40, 640, 720),
                     "furniture": [("Lozko", pygame.Rect(150, 150, 260, 170))]},
    "my_room": {"name": "Moj pokoj", "color": (130, 112, 78), "bounds": pygame.Rect(40, 40, 720, 720),
                "furniture": [("Lozko", pygame.Rect(500, 110, 200, 150)), ("Biurko", pygame.Rect(100, 110, 200, 70)),
                              ("Krzeslo", pygame.Rect(130, 215, 55, 55)), ("Regal", pygame.Rect(500, 360, 180, 70))]},
    "upstairs_bathroom": {"name": "Lazienka na gorze", "color": (90, 125, 145), "bounds": pygame.Rect(60, 40, 680, 720),
                          "furniture": [("Wanna", pygame.Rect(100, 110, 260, 100)), ("Umywalka", pygame.Rect(500, 120, 120, 65)),
                                        ("Toaleta", pygame.Rect(540, 260, 80, 95))]},
}


class TopDown:
    def __init__(self, quest_state):
        self.quest_state = quest_state
        self.room_id = "kitchen"
        self.player = Player(380, 380, width=40, height=40)
        self.font = pygame.font.Font(None, 34)
        self.small_font = pygame.font.Font(None, 23)
        self.dialogue_font = pygame.font.Font(None, 34)
        self.lights_on = {room_id: True for room_id in ROOMS}
        self.facing = (0, -1)
        self.exit_door = pygame.Rect(0, 0, 100, WALL_THICKNESS)
        self.light_switch = pygame.Rect(0, 0, 28, 38)
        self.microwave_rect = pygame.Rect(470, 120, 105, 75)
        self.microwave_started_at = None
        self.microwave_duration_ms = 10_000
        self.toys = {
            "czerwony klocek": pygame.Rect(120, 300, 32, 32),
            "niebieski samochodzik": pygame.Rect(220, 430, 42, 24),
            "zielona pilka": pygame.Rect(350, 300, 32, 32),
            "zolty mis": pygame.Rect(420, 470, 36, 36),
            "fioletowa ksiazka": pygame.Rect(270, 560, 38, 30),
        }
        self.toy_box = pygame.Rect(650, 560, 70, 60)
        self.office_inspect = pygame.Rect(500, 260, 170, 90)
        self.office_key = pygame.Rect(455, 390, 34, 18)
        self.family_photo = pygame.Rect(120, 170, 112, 82)
        self.toilet_rect = pygame.Rect(560, 440, 90, 110)
        # Key rests on the counter immediately beside the bathroom sink.
        self.key_rect = pygame.Rect(665, 218, 34, 18)
        self.toilet_phase = None
        self.toilet_phase_started = 0
        self._position_room_objects()

    def _say(self, text, duration=4500):
        self.quest_state["dialogue"] = text
        self.quest_state["dialogue_until"] = pygame.time.get_ticks() + duration

    def _position_room_objects(self):
        bounds = ROOMS[self.room_id]["bounds"]
        self.exit_door = pygame.Rect(bounds.centerx - 50, bounds.bottom - WALL_THICKNESS, 100, WALL_THICKNESS)
        self.light_switch = pygame.Rect(self.exit_door.right + 10, self.exit_door.top - 55, 22, 32)

    def enter_room(self, room_id):
        if room_id not in ROOMS:
            return
        self.room_id = room_id
        self._position_room_objects()
        room = ROOMS[room_id]
        walkable = room["bounds"].inflate(-WALL_THICKNESS * 2, -WALL_THICKNESS * 2)
        spawn_x, spawn_y = self.exit_door.centerx, self.exit_door.top - self.player.rect.height // 2 - 12
        offsets = [(0, 0)]
        for distance in (55, 90, 130, 175, 220):
            offsets.extend(((-distance, 0), (distance, 0), (0, -distance)))
        for ox, oy in offsets:
            candidate = self.player.rect.copy()
            candidate.center = (spawn_x + ox, spawn_y + oy)
            if walkable.contains(candidate) and not any(candidate.colliderect(r) for _, r in room["furniture"]):
                self.player.rect = candidate
                break
        if room_id == "bathroom" and self.quest_state["meal_delivered"] and self.quest_state["toys_delivered"]:
            self._say("Teraz muszę iść do toalety.", 6000)

    def _at_exit(self):
        return self.player.rect.colliderect(self.exit_door.inflate(20, 42).move(0, -12))

    def _near_rect(self, rect, margin=38):
        return self.player.rect.colliderect(rect.inflate(margin, margin))

    def _near_light_switch(self):
        return self._near_rect(self.light_switch, 48)

    def _near_microwave(self):
        return self._near_rect(self.microwave_rect, 40)

    def _near_toilet(self):
        return self.room_id == "bathroom" and self._near_rect(self.toilet_rect, 48)

    def _timer_remaining(self):
        if self.microwave_started_at is None:
            return None
        return max(0, self.microwave_duration_ms - (pygame.time.get_ticks() - self.microwave_started_at))

    def _can_use_toilet(self):
        return (self._near_toilet() and self.quest_state["meal_delivered"]
                and self.quest_state["toys_delivered"] and not self.quest_state["bathroom_done"]
                and self.toilet_phase is None)

    def _start_toilet_fade(self):
        self.toilet_phase = "out"
        self.toilet_phase_started = pygame.time.get_ticks()

    def _near_key(self):
        return self.room_id == "bathroom" and self._near_rect(self.key_rect, 48)

    def _near_office_key(self):
        return self.room_id == "study" and self._near_rect(self.office_key, 45)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if (self.room_id == "kitchen" and self._near_microwave()
                    and self.microwave_rect.collidepoint(event.pos)
                    and self.microwave_started_at is None and not self.quest_state["meal_cooked"]
                    and not self.quest_state["meal_ready"]):
                self.microwave_started_at = pygame.time.get_ticks()
                self._say("Mikrofalówka działa. Poczekam 10 sekund.")

        if event.type != pygame.KEYDOWN:
            return None
        if event.key == pygame.K_f:
            self.quest_state["flashlight_on"] = not self.quest_state["flashlight_on"]
            return None
        if event.key != pygame.K_e:
            return None

        if self._can_use_toilet():
            self._start_toilet_fade()
            return None
        if self._near_key() and not self.quest_state["has_key"]:
            self.quest_state["has_key"] = True
            self._say("Pewnie tacie wypadł klucz do gabinetu, jak wychodził. Mam wreszcie szansę zajrzeć do jego gabinetu.", 7500)
            return None
        if self._near_light_switch():
            if self.quest_state["lights_out"]:
                self._say("Nie ma prądu. Świateł nie da się już włączyć.")
            else:
                self.lights_on[self.room_id] = not self.lights_on[self.room_id]
            return None
        if self.room_id == "kitchen" and self._near_microwave():
            if self.quest_state["meal_cooked"] and not self.quest_state["meal_ready"]:
                self.quest_state["meal_cooked"] = False
                self.quest_state["meal_ready"] = True
                self._say("Wziąłem talerz z jedzeniem.")
            elif self.microwave_started_at is None and not self.quest_state["meal_cooked"] and not self.quest_state["meal_ready"]:
                self.microwave_started_at = pygame.time.get_ticks()
                self._say("Mikrofalówka działa. Poczekam 10 sekund.")
            return None

        if self.room_id == "my_room":
            for name, rect in self.toys.items():
                if name not in self.quest_state["toys_collected"] and self._near_rect(rect, 30):
                    self.quest_state["toys_collected"].add(name)
                    count = len(self.quest_state["toys_collected"])
                    if count == len(self.toys):
                        self._say("Zabawki zebrane. Zanieś je do pudełka.")
                    else:
                        self._say(f"Podniosłem zabawkę ({count}/5).")
                    return None
            if (len(self.quest_state["toys_collected"]) == len(self.toys)
                    and not self.quest_state["toys_delivered"] and self._near_rect(self.toy_box, 45)):
                self.quest_state["toys_delivered"] = True
                self._say("Zabawki odłożone do pudełka.")
                return None

        if self.room_id == "study":
            if self._near_office_key() and not self.quest_state["basement_key"]:
                self.quest_state["basement_key"] = True
                self._say("Znalazłem klucz do piwnicy w biurku ojca.")
                return None
            if self._near_rect(self.family_photo, 45) and not self.quest_state["family_photo_seen"]:
                self.quest_state["family_photo_seen"] = True
                self._say("To nasze rodzinne zdjęcie. Wszyscy wyglądaliśmy wtedy na szczęśliwych.")
                return None
            if self._near_rect(self.office_inspect, 45):
                self.quest_state["office_seen"] = True
                self._say("Sprawdziłem biuro ojca.")
                return None

        if self._at_exit():
            return "side", self.room_id
        return None

    def _move_axis(self, amount, axis, bounds, furniture):
        direction = 1 if amount > 0 else -1
        for _ in range(abs(amount)):
            previous = self.player.rect.topleft
            if axis == "x":
                self.player.rect.x += direction
            else:
                self.player.rect.y += direction
            self.player.rect.clamp_ip(bounds)
            if any(self.player.rect.colliderect(obstacle) for _, obstacle in furniture):
                self.player.rect.topleft = previous
                break

    def update(self):
        if self.toilet_phase:
            elapsed = pygame.time.get_ticks() - self.toilet_phase_started
            if self.toilet_phase == "out" and elapsed >= 700:
                self.quest_state["bathroom_done"] = True
                self.quest_state["lights_out"] = True
                self.quest_state["dialogue"] = "Zrobiło się ciemno. Światła przestały działać."
                self.quest_state["dialogue_until"] = pygame.time.get_ticks() + 5000
                self.toilet_phase = "hold"
                self.toilet_phase_started = pygame.time.get_ticks()
            elif self.toilet_phase == "hold" and elapsed >= 1200:
                self.toilet_phase = "in"
                self.toilet_phase_started = pygame.time.get_ticks()
            elif self.toilet_phase == "in" and elapsed >= 900:
                self.toilet_phase = None
            return

        keys = pygame.key.get_pressed()
        dx = int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - int(keys[pygame.K_a] or keys[pygame.K_LEFT])
        dy = int(keys[pygame.K_s] or keys[pygame.K_DOWN]) - int(keys[pygame.K_w] or keys[pygame.K_UP])
        if dx or dy:
            length = math.hypot(dx, dy)
            self.facing = (dx / length, dy / length)
        room = ROOMS[self.room_id]
        walkable = room["bounds"].inflate(-WALL_THICKNESS * 2, -WALL_THICKNESS * 2)
        self._move_axis(dx * self.player.speed, "x", walkable, room["furniture"])
        self._move_axis(dy * self.player.speed, "y", walkable, room["furniture"])
        if self.microwave_started_at is not None and self._timer_remaining() == 0:
            self.microwave_started_at = None
            self.quest_state["meal_cooked"] = True
            self._say("Jedzenie gotowe. Podejdź do mikrofalówki i naciśnij E, żeby wyjąć talerz.", 6000)

    def _flashlight_flickering(self):
        elapsed = pygame.time.get_ticks() - self.quest_state["flashlight_epoch"]
        return elapsed % 5000 < 130

    def _draw_darkness(self, screen):
        darkness = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        darkness.fill((16, 16, 20))
        center = self.player.rect.center
        flashlight_on = self.quest_state["flashlight_on"] and not self._flashlight_flickering()
        if flashlight_on:
            angle = math.atan2(self.facing[1], self.facing[0])
            half_angle = math.radians(30)
            for radius in range(260, 20, -12):
                brightness = max(45, 255 - int(radius * 0.72))
                left = (center[0] + math.cos(angle - half_angle) * radius,
                        center[1] + math.sin(angle - half_angle) * radius)
                right = (center[0] + math.cos(angle + half_angle) * radius,
                         center[1] + math.sin(angle + half_angle) * radius)
                pygame.draw.polygon(darkness, (brightness, brightness, brightness), (center, left, right))
        else:
            pygame.draw.circle(darkness, (65, 65, 70), center, 35)
        screen.blit(darkness, (0, 0), special_flags=pygame.BLEND_RGB_MULT)

    def _draw_dialogue(self, screen):
        text = self.quest_state["dialogue"]
        if not text or pygame.time.get_ticks() > self.quest_state["dialogue_until"]:
            return
        box = pygame.Rect(24, SCREEN_HEIGHT - 145, SCREEN_WIDTH - 48, 120)
        pygame.draw.rect(screen, (0, 0, 0), box, border_radius=8)
        pygame.draw.rect(screen, (220, 220, 220), box, 2, border_radius=8)
        lines, line = [], ""
        for word in text.split():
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

    def _draw_fade(self, screen):
        if not self.toilet_phase:
            return
        elapsed = pygame.time.get_ticks() - self.toilet_phase_started
        if self.toilet_phase == "out":
            alpha = min(255, int(255 * elapsed / 700))
        elif self.toilet_phase == "hold":
            alpha = 255
        else:
            alpha = max(0, 255 - int(255 * elapsed / 900))
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill((0, 0, 0))
        overlay.set_alpha(alpha)
        screen.blit(overlay, (0, 0))

    def _draw_key(self, screen, rect):
        gold = (255, 205, 45)
        pygame.draw.circle(screen, (95, 62, 18), (rect.x + 9, rect.y + 10), 8, 5)
        pygame.draw.circle(screen, gold, (rect.x + 9, rect.y + 10), 7, 3)
        pygame.draw.line(screen, gold, (rect.x + 16, rect.y + 10), (rect.right + 8, rect.y + 10), 5)
        pygame.draw.line(screen, gold, (rect.x + 27, rect.y + 10), (rect.x + 27, rect.y + 17), 4)
        pygame.draw.line(screen, gold, (rect.right + 5, rect.y + 10), (rect.right + 5, rect.y + 15), 3)

    def _draw_family_photo(self, screen):
        pygame.draw.rect(screen, (115, 75, 38), self.family_photo.inflate(12, 12))
        pygame.draw.rect(screen, (218, 203, 160), self.family_photo)
        pygame.draw.rect(screen, (100, 150, 180), self.family_photo.inflate(-8, -8))
        people = [((240, 190, 140), 143), ((220, 170, 125), 169), ((245, 205, 160), 195)]
        for skin, x in people:
            pygame.draw.circle(screen, skin, (x, 197), 9)
            pygame.draw.rect(screen, (75 + (x % 60), 75, 130), (x - 8, 207, 16, 25), border_radius=4)

    def draw(self, screen):
        room = ROOMS[self.room_id]
        screen.fill((25, 25, 25))
        pygame.draw.rect(screen, room["color"], room["bounds"])
        pygame.draw.rect(screen, (190, 185, 170), room["bounds"], WALL_THICKNESS)
        pygame.draw.rect(screen, room["color"], self.exit_door)
        pygame.draw.rect(screen, (139, 69, 19), self.exit_door)
        pygame.draw.rect(screen, (220, 180, 120), self.exit_door, 2)

        for name, rect in room["furniture"]:
            color = (130, 135, 140) if name == "Mikrofalowka" else (75, 55, 35)
            pygame.draw.rect(screen, color, rect)
            pygame.draw.rect(screen, (220, 190, 130), rect, 3)
            label = self.small_font.render(name, True, (255, 255, 255))
            screen.blit(label, label.get_rect(center=rect.center))

        if self.room_id == "bathroom" and not self.quest_state["has_key"]:
            self._draw_key(screen, self.key_rect)
            if self._near_key():
                screen.blit(self.small_font.render("E: podnies klucz", True, (255, 230, 80)),
                            (self.key_rect.left - 45, self.key_rect.top - 25))

        if self.room_id == "my_room":
            for name, rect in self.toys.items():
                if name not in self.quest_state["toys_collected"]:
                    pygame.draw.rect(screen, TOY_COLORS[name], rect, border_radius=6)
                    pygame.draw.rect(screen, (255, 255, 255), rect, 2, border_radius=6)
            pygame.draw.rect(screen, (115, 75, 35), self.toy_box, border_radius=5)
            pygame.draw.rect(screen, (225, 180, 90), self.toy_box, 3, border_radius=5)
            box_label = self.small_font.render("Pudelko", True, (255, 255, 255))
            screen.blit(box_label, box_label.get_rect(center=self.toy_box.center))
            count = len(self.quest_state["toys_collected"])
            screen.blit(self.small_font.render(f"Zabawki: {count}/5", True, (255, 255, 255)),
                        (self.toy_box.left - 10, self.toy_box.bottom + 5))

        if self.room_id == "kitchen":
            remaining = self._timer_remaining()
            if self.microwave_started_at is not None and remaining is not None:
                timer = self.small_font.render(f"{(remaining + 999) // 1000}s", True, (255, 255, 100))
                screen.blit(timer, (self.microwave_rect.centerx - 12, self.microwave_rect.top - 22))
            elif self.quest_state["meal_cooked"]:
                screen.blit(self.small_font.render("Gotowe - E, aby wyjac talerz", True, (255, 235, 130)),
                            (self.microwave_rect.left - 55, self.microwave_rect.top - 24))

        if self.room_id == "study":
            self._draw_family_photo(screen)
            screen.blit(self.small_font.render("Zdjecie rodzinne", True, (255, 255, 255)), (112, 265))
            if not self.quest_state["basement_key"]:
                self._draw_key(screen, self.office_key)
                screen.blit(self.small_font.render("Klucz do piwnicy", True, (255, 225, 120)),
                            (self.office_key.x - 35, self.office_key.y - 22))
            if self.quest_state["family_photo_seen"]:
                screen.blit(self.small_font.render("Rodzinne wspomnienie", True, (255, 255, 255)), (110, 285))

        switch_color = (245, 220, 100) if self.lights_on[self.room_id] else (100, 65, 50)
        pygame.draw.rect(screen, switch_color, self.light_switch, border_radius=4)
        self.player.draw(screen)
        if not self.lights_on[self.room_id] or self.quest_state["lights_out"]:
            self._draw_darkness(screen)

        screen.blit(self.font.render(room["name"], True, (255, 255, 255)), (35, 32))
        draw_task_list(screen, self.quest_state)
        if self.quest_state["has_key"]:
            screen.blit(self.small_font.render("KLUCZ DO GABINETU", True, (255, 220, 50)), (SCREEN_WIDTH - 200, 20))
        if self.quest_state["basement_key"]:
            screen.blit(self.small_font.render("KLUCZ DO PIWNICY", True, (255, 220, 50)), (SCREEN_WIDTH - 200, 44))
        if self.quest_state["meal_ready"]:
            screen.blit(self.small_font.render("TALERZ W EKWIPUNKU", True, (255, 235, 130)),
                        (SCREEN_WIDTH - 190, 68))

        if self._can_use_toilet():
            prompt = "Nacisnij E, aby skorzystac z toalety"
        elif self._near_key() and not self.quest_state["has_key"]:
            prompt = "E: podnies klucz do gabinetu"
        elif self._near_office_key() and not self.quest_state["basement_key"]:
            prompt = "E: podnies klucz do piwnicy"
        elif self.room_id == "study" and self._near_rect(self.family_photo, 45):
            prompt = "E: obejrzyj rodzinne zdjecie"
        elif self._near_light_switch():
            prompt = "Brak pradu" if self.quest_state["lights_out"] else "E: wlacz/wylacz swiatlo"
        elif self.room_id == "kitchen" and self._near_microwave():
            if self.quest_state["meal_ready"]:
                prompt = "Talerz zabrany - zanies go pod drzwi brata"
            elif self.quest_state["meal_cooked"]:
                prompt = "E: wyjmij talerz z mikrofalowki"
            elif self.microwave_started_at is not None:
                prompt = "Mikrofalowka pracuje - poczekaj 10 sekund"
            else:
                prompt = "E lub kliknij mikrofalowke, aby wlaczyc timer"
        elif self.room_id == "my_room":
            count = len(self.quest_state["toys_collected"])
            if count == len(self.toys) and not self.quest_state["toys_delivered"] and self._near_rect(self.toy_box, 45):
                prompt = "E: odloz zabawki do pudelka"
            elif count < len(self.toys) and any(name not in self.quest_state["toys_collected"] and self._near_rect(rect, 30)
                                                 for name, rect in self.toys.items()):
                prompt = "E: podnies zabawke"
            else:
                prompt = "Zbierz 5 zabawek i odloz je do pudelka"
        elif self.room_id == "study" and self._near_rect(self.office_inspect, 45):
            prompt = "E: sprawdz biuro ojca"
        elif self._at_exit():
            prompt = "E: wroc do korytarza"
        else:
            prompt = "F: latarka | E: interakcja"
        screen.blit(self.small_font.render(prompt, True, (255, 255, 255)), (35, SCREEN_HEIGHT - 30))
        self._draw_dialogue(screen)
        self._draw_fade(screen)
