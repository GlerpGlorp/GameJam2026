import os

import pygame

from player import Player
from settings import SCREEN_HEIGHT, SCREEN_WIDTH


WALL_THICKNESS = 20
LIGHT_RADIUS = 190
TOY_COLORS = {
    "czerwony klocek": (235, 65, 65),
    "niebieski samochodzik": (65, 130, 245),
    "zielona pilka": (70, 210, 100),
    "zolty miś": (250, 220, 70),
    "fioletowa ksiazka": (175, 90, 220),
}

# Crop positions are measured against the supplied 417x384 sprite-sheet preview.
# They are scaled to the actual PNG dimensions when loaded.
FURNITURE_SPRITES = {
    "Szafka": (169, 266, 39, 34),
    "Lodowka": (328, 203, 24, 49),
    "Stol": (7, 82, 42, 24),
    "Mikrofalowka": (280, 78, 20, 17),
    "Wanna": (278, 78, 20, 17),
    "Umywalka": (303, 78, 20, 17),
    "Toaleta": (328, 78, 20, 17),
    "Sofa": (7, 134, 54, 35),
    "Telewizor": (222, 266, 38, 30),
    "Stolik": (278, 278, 36, 20),
    "Biurko": (169, 266, 39, 34),
    "Komputer": (65, 12, 17, 17),
    "Regal": (9, 192, 34, 57),
    "Lozko": (8, 319, 53, 56),
}

ROOMS = {
    "kitchen": {
        "name": "Kuchnia", "color": (130, 112, 78),
        "bounds": pygame.Rect(40, 40, 720, 720),
        "furniture": [
            ("Szafka", pygame.Rect(80, 110, 230, 70)),
            ("Lodowka", pygame.Rect(650, 110, 100, 130)),
            ("Stol", pygame.Rect(320, 390, 180, 100)),
            ("Mikrofalowka", pygame.Rect(470, 120, 105, 75)),
        ],
    },
    "bathroom": {
        "name": "Lazienka na dole", "color": (90, 125, 145),
        "bounds": pygame.Rect(60, 40, 680, 720),
        "furniture": [
            ("Wanna", pygame.Rect(100, 110, 260, 100)),
            ("Umywalka", pygame.Rect(540, 130, 120, 75)),
            ("Toaleta", pygame.Rect(560, 440, 90, 110)),
        ],
    },
    "living_room": {
        "name": "Salon", "color": (85, 110, 82),
        "bounds": pygame.Rect(30, 70, 740, 660),
        "furniture": [
            ("Sofa", pygame.Rect(80, 540, 300, 90)),
            ("Telewizor", pygame.Rect(600, 150, 130, 35)),
            ("Stolik", pygame.Rect(350, 390, 170, 90)),
        ],
    },
    "study": {
        "name": "Biuro ojca", "color": (76, 96, 116),
        "bounds": pygame.Rect(80, 40, 640, 720),
        "furniture": [
            ("Biurko", pygame.Rect(500, 140, 170, 90)),
            ("Komputer", pygame.Rect(535, 105, 100, 30)),
            ("Regal", pygame.Rect(100, 520, 220, 110)),
        ],
    },
    "brothers_room": {
        "name": "Pokoj brata", "color": (85, 110, 82),
        "bounds": pygame.Rect(30, 70, 740, 660),
        "furniture": [
            ("Lozko", pygame.Rect(80, 540, 300, 90)),
            ("Biurko", pygame.Rect(600, 150, 130, 70)),
        ],
    },
    "parents_room": {
        "name": "Pokoj rodzicow", "color": (76, 96, 116),
        "bounds": pygame.Rect(80, 40, 640, 720),
        "furniture": [("Lozko", pygame.Rect(150, 150, 260, 170))],
    },
    "my_room": {
        "name": "Moj pokoj", "color": (130, 112, 78),
        "bounds": pygame.Rect(40, 40, 720, 720),
        "furniture": [("Lozko", pygame.Rect(500, 110, 200, 150))],
    },
    "upstairs_bathroom": {
        "name": "Lazienka na gorze", "color": (90, 125, 145),
        "bounds": pygame.Rect(60, 40, 680, 720),
        "furniture": [("Wanna", pygame.Rect(100, 110, 260, 100))],
    },
}


class TopDown:
    """Top-down rooms with interactables, tasks, lights, and inventory."""

    def __init__(self, quest_state):
        self.quest_state = quest_state
        self.room_id = "kitchen"
        self.player = Player(380, 380, width=40, height=40)
        self.font = pygame.font.Font(None, 34)
        self.small_font = pygame.font.Font(None, 23)
        self.lights_on = {room_id: True for room_id in ROOMS}
        self.exit_door = pygame.Rect(0, 0, 100, WALL_THICKNESS)
        self.light_switch = pygame.Rect(0, 0, 28, 38)
        self.microwave_rect = pygame.Rect(470, 120, 105, 75)
        self.microwave_started_at = None
        self.microwave_duration_ms = 10_000
        self.toys = {
            "czerwony klocek": pygame.Rect(120, 300, 32, 32),
            "niebieski samochodzik": pygame.Rect(220, 430, 42, 24),
            "zielona pilka": pygame.Rect(350, 300, 32, 32),
            "zolty miś": pygame.Rect(420, 470, 36, 36),
            "fioletowa ksiazka": pygame.Rect(270, 560, 38, 30),
        }
        self.toy_box = pygame.Rect(650, 560, 70, 60)
        self.office_inspect = pygame.Rect(500, 140, 170, 90)
        self.furniture_sheet = self._load_furniture_sheet()
        self.furniture_textures = self._build_furniture_textures()
        self._position_room_objects()

    def _load_furniture_sheet(self):
        sheet_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "textures free make no mistakes",
            "fancy_mansion_furnitureset.png",
        )
        try:
            return pygame.image.load(sheet_path).convert_alpha()
        except (pygame.error, FileNotFoundError):
            return None

    def _build_furniture_textures(self):
        if self.furniture_sheet is None:
            return {}

        preview_width, preview_height = 417, 384
        sheet_width, sheet_height = self.furniture_sheet.get_size()
        textures = {}
        for name, (x, y, width, height) in FURNITURE_SPRITES.items():
            source_rect = pygame.Rect(
                round(x * sheet_width / preview_width),
                round(y * sheet_height / preview_height),
                max(1, round(width * sheet_width / preview_width)),
                max(1, round(height * sheet_height / preview_height)),
            ).clip(self.furniture_sheet.get_rect())
            if source_rect.width and source_rect.height:
                textures[name] = self.furniture_sheet.subsurface(source_rect).copy()
        return textures

    def _draw_furniture(self, screen, name, rect):
        texture = self.furniture_textures.get(name)
        if texture is None:
            pygame.draw.rect(screen, (75, 55, 35), rect)
            pygame.draw.rect(screen, (220, 190, 130), rect, 3)
        else:
            # Nearest-neighbor scaling keeps the supplied pixel art crisp.
            screen.blit(pygame.transform.scale(texture, rect.size), rect)
        label = self.small_font.render(name, True, (255, 255, 255))
        screen.blit(label, label.get_rect(center=rect.center))

    def _position_room_objects(self):
        bounds = ROOMS[self.room_id]["bounds"]
        self.exit_door = pygame.Rect(bounds.centerx - 50, bounds.bottom - WALL_THICKNESS, 100, WALL_THICKNESS)
        # Put the light switch just inside, beside the room exit.
        self.light_switch = pygame.Rect(self.exit_door.right + 10, self.exit_door.top - 55, 22, 32)

    def enter_room(self, room_id):
        if room_id not in ROOMS:
            return
        self.room_id = room_id
        self._position_room_objects()
        room = ROOMS[room_id]
        walkable = room["bounds"].inflate(-WALL_THICKNESS * 2, -WALL_THICKNESS * 2)
        spawn_x = self.exit_door.centerx
        spawn_y = self.exit_door.top - self.player.rect.height // 2 - 12
        offsets = [(0, 0)]
        for distance in (55, 90, 130, 175, 220):
            offsets.extend(((-distance, 0), (distance, 0), (0, -distance)))
        for offset_x, offset_y in offsets:
            candidate = self.player.rect.copy()
            candidate.center = (spawn_x + offset_x, spawn_y + offset_y)
            if walkable.contains(candidate) and not any(candidate.colliderect(obstacle) for _name, obstacle in room["furniture"]):
                self.player.rect = candidate
                break
        if room_id == "bathroom" and self.quest_state["meal_delivered"] and self.quest_state["toys_delivered"]:
            self.quest_state["bathroom_done"] = True

    def _at_exit(self):
        return self.player.rect.colliderect(self.exit_door.inflate(20, 42).move(0, -12))

    def _near_rect(self, rect, margin=38):
        return self.player.rect.colliderect(rect.inflate(margin, margin))

    def _near_light_switch(self):
        return self._near_rect(self.light_switch, 48)

    def _near_microwave(self):
        return self._near_rect(self.microwave_rect, 40)

    def _timer_remaining(self):
        if self.microwave_started_at is None:
            return None
        elapsed = pygame.time.get_ticks() - self.microwave_started_at
        return max(0, self.microwave_duration_ms - elapsed)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_f:
                self.quest_state["flashlight_on"] = not self.quest_state["flashlight_on"]
            elif event.key == pygame.K_e:
                if self._near_light_switch():
                    self.lights_on[self.room_id] = not self.lights_on[self.room_id]
                elif self.room_id == "kitchen" and self._near_microwave():
                    if self._timer_remaining() == 0 and not self.quest_state["meal_ready"]:
                        self.quest_state["meal_ready"] = True
                        self.microwave_started_at = None
                    elif self.microwave_started_at is None and not self.quest_state["meal_ready"]:
                        self.microwave_started_at = pygame.time.get_ticks()
                elif self.room_id == "my_room":
                    for toy_name, toy_rect in self.toys.items():
                        if toy_name not in self.quest_state["toys_collected"] and self._near_rect(toy_rect, 30):
                            self.quest_state["toys_collected"].add(toy_name)
                            return None
                    if len(self.quest_state["toys_collected"]) == len(self.toys) and self._near_rect(self.toy_box, 35):
                        self.quest_state["toys_delivered"] = True
                elif self.room_id == "study" and self._near_rect(self.office_inspect, 45):
                    self.quest_state["office_seen"] = True
                elif self._at_exit():
                    return "side", self.room_id

        if (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                and self.room_id == "kitchen" and self._near_microwave()
                and self.microwave_rect.collidepoint(event.pos)
                and self.microwave_started_at is None and not self.quest_state["meal_ready"]):
            self.microwave_started_at = pygame.time.get_ticks()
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
            if any(self.player.rect.colliderect(obstacle) for _name, obstacle in furniture):
                self.player.rect.topleft = previous
                break

    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_f]:
            # F toggles from KEYDOWN only; this branch intentionally does not repeat toggles.
            pass
        dx = int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - int(keys[pygame.K_a] or keys[pygame.K_LEFT])
        dy = int(keys[pygame.K_s] or keys[pygame.K_DOWN]) - int(keys[pygame.K_w] or keys[pygame.K_UP])
        room = ROOMS[self.room_id]
        walkable = room["bounds"].inflate(-WALL_THICKNESS * 2, -WALL_THICKNESS * 2)
        self._move_axis(dx * self.player.speed, "x", walkable, room["furniture"])
        self._move_axis(dy * self.player.speed, "y", walkable, room["furniture"])

        remaining = self._timer_remaining()
        if remaining == 0 and self.microwave_started_at is not None:
            # The meal appears in inventory when the ten-second timer finishes.
            self.quest_state["meal_ready"] = True

    def _draw_darkness(self, screen):
        mask = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        mask.fill((10, 10, 14))
        center = self.player.rect.center
        radius = 260 if self.quest_state["flashlight_on"] else 38
        for current_radius in range(radius, 0, -4):
            brightness = 20 + int(235 * (1 - current_radius / radius))
            pygame.draw.circle(mask, (brightness, brightness, brightness), center, current_radius)
        screen.blit(mask, (0, 0), special_flags=pygame.BLEND_RGB_MULT)

    def _draw_key_icon(self, screen, x, y):
        yellow = (255, 215, 0)
        pygame.draw.circle(screen, yellow, (x + 7, y + 7), 6, 2)
        pygame.draw.line(screen, yellow, (x + 13, y + 7), (x + 28, y + 7), 3)
        pygame.draw.line(screen, yellow, (x + 22, y + 7), (x + 22, y + 12), 2)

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
            rendered = self.small_font.render(f"{'[x]' if done else '[ ]'} {text}", True,
                                              (150, 240, 150) if done else (255, 255, 255))
            screen.blit(rendered, (SCREEN_WIDTH - rendered.get_width() - 12, y))
            y += 23

    def draw(self, screen):
        room = ROOMS[self.room_id]
        screen.fill((25, 25, 25))
        pygame.draw.rect(screen, room["color"], room["bounds"])
        pygame.draw.rect(screen, (190, 185, 170), room["bounds"], WALL_THICKNESS)
        pygame.draw.rect(screen, room["color"], self.exit_door)
        pygame.draw.rect(screen, (139, 69, 19), self.exit_door)
        pygame.draw.rect(screen, (220, 180, 120), self.exit_door, 2)

        # Render the supplied sprites instead of plain placeholder furniture blocks.
        for name, furniture_rect in room["furniture"]:
            self._draw_furniture(screen, name, furniture_rect)

        if self.room_id == "kitchen":
            remaining = self._timer_remaining()
            if self.microwave_started_at is not None and remaining is not None:
                seconds = (remaining + 999) // 1000
                timer_label = self.small_font.render(f"{seconds}s", True, (255, 255, 100))
                screen.blit(timer_label, (self.microwave_rect.centerx - 12, self.microwave_rect.top - 22))
            elif self.quest_state["meal_ready"]:
                ready = self.small_font.render("Jedzenie gotowe - talerz w ekwipunku", True, (255, 235, 130))
                screen.blit(ready, (self.microwave_rect.left - 80, self.microwave_rect.top - 24))

        if self.room_id == "my_room":
            for toy_name, toy_rect in self.toys.items():
                if toy_name in self.quest_state["toys_collected"]:
                    continue
                pygame.draw.rect(screen, TOY_COLORS[toy_name], toy_rect, border_radius=6)
                pygame.draw.rect(screen, (255, 255, 255), toy_rect, 2, border_radius=6)
            pygame.draw.rect(screen, (115, 75, 35), self.toy_box, border_radius=5)
            pygame.draw.rect(screen, (225, 180, 90), self.toy_box, 3, border_radius=5)
            box_label = self.small_font.render("Pudelko", True, (255, 255, 255))
            screen.blit(box_label, box_label.get_rect(center=self.toy_box.center))
            counter = self.small_font.render(
                f"Zabawki: {len(self.quest_state['toys_collected'])}/{len(self.toys)}", True, (255, 255, 255)
            )
            screen.blit(counter, (self.toy_box.left - 15, self.toy_box.bottom + 5))

        if self.room_id == "study":
            pygame.draw.rect(screen, (140, 95, 55), self.office_inspect, 3)
            if self.quest_state["office_seen"]:
                inspected = self.small_font.render("Biuro sprawdzone", True, (150, 240, 150))
                screen.blit(inspected, (self.office_inspect.left, self.office_inspect.top - 22))

        # Switch next to the exit door.
        switch_color = (245, 220, 100) if self.lights_on[self.room_id] else (100, 65, 50)
        pygame.draw.rect(screen, (35, 35, 35), self.light_switch.inflate(6, 6), border_radius=5)
        pygame.draw.rect(screen, switch_color, self.light_switch, border_radius=4)
        self.player.draw(screen)

        if not self.lights_on[self.room_id]:
            self._draw_darkness(screen)

        title = self.font.render(room["name"], True, (255, 255, 255))
        screen.blit(title, (35, 32))
        self._draw_tasks(screen)
        if self.quest_state["meal_ready"]:
            plate = self.small_font.render("TALERZ Z JEDZENIEM", True, (255, 235, 130))
            screen.blit(plate, (SCREEN_WIDTH - plate.get_width() - 12, 20))
        if self.quest_state["toys_collected"]:
            toy_count = self.small_font.render(f"Zabawki: {len(self.quest_state['toys_collected'])}/5", True, (255, 255, 255))
            screen.blit(toy_count, (SCREEN_WIDTH - toy_count.get_width() - 12, 45))
        if self.quest_state["flashlight_on"]:
            self._draw_key_icon(screen, SCREEN_WIDTH - 40, SCREEN_HEIGHT - 32)

        if self._near_light_switch():
            prompt_text = "E: wlacz swiatlo" if not self.lights_on[self.room_id] else "E: wylacz swiatlo"
        elif self.room_id == "kitchen" and self._near_microwave():
            if self.quest_state["meal_ready"]:
                prompt_text = "Talerz gotowy - E, aby zabrac go" if self.quest_state["meal_ready"] else ""
            elif self.microwave_started_at is not None:
                prompt_text = "Mikrofalowka pracuje - poczekaj 10 sekund"
            else:
                prompt_text = "Kliknij mikrofalowke lub E, aby wlaczyc timer"
        elif self.room_id == "my_room":
            if len(self.quest_state["toys_collected"]) == len(self.toys) and self._near_rect(self.toy_box, 35):
                prompt_text = "E: wloz zabawki do pudelka"
            elif any(name not in self.quest_state["toys_collected"] and self._near_rect(rect, 30)
                     for name, rect in self.toys.items()):
                prompt_text = "E: podnies zabawke"
            else:
                prompt_text = "Zbierz 5 kolorowych zabawek i zanies do pudelka"
        elif self.room_id == "study" and self._near_rect(self.office_inspect, 45):
            prompt_text = "E: sprawdz biurko ojca"
        elif self._at_exit():
            prompt_text = "Nacisnij E, aby wrocic do korytarza"
        else:
            prompt_text = "F: latarka | Podejdz do wlacznika lub drzwi"
        prompt = self.small_font.render(prompt_text, True, (255, 255, 255))
        screen.blit(prompt, (35, SCREEN_HEIGHT - 30))
