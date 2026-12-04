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
            ("Stolik", pygame.Rect(580, 250, 170, 58)),
            ("Telewizor", pygame.Rect(610, 145, 110, 110)),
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


def _draw_tv(screen, rect):
    """Draw a simple TV from shapes; no external image is used."""
    pygame.draw.rect(screen, (28, 29, 34), rect, border_radius=8)
    pygame.draw.rect(screen, (115, 115, 120), rect, 3, border_radius=8)
    screen_rect = pygame.Rect(rect.x + 9, rect.y + 8, rect.width - 18, 68)
    pygame.draw.rect(screen, (17, 21, 28), screen_rect, border_radius=4)
    pygame.draw.rect(screen, (78, 111, 139), screen_rect.inflate(-6, -6), border_radius=3)
    pygame.draw.rect(screen, (89, 132, 82),
                     (screen_rect.x + 3, screen_rect.centery, screen_rect.width - 6,
                      screen_rect.height // 2 - 3))
    pygame.draw.circle(screen, (224, 193, 113),
                       (screen_rect.right - 17, screen_rect.y + 16), 5)
    pygame.draw.rect(screen, (45, 45, 49), (rect.centerx - 15, rect.bottom - 20, 30, 10))
    pygame.draw.rect(screen, (38, 38, 42),
                     (rect.x + 17, rect.bottom - 10, rect.width - 34, 8))
    pygame.draw.rect(screen, (190, 45, 40), (rect.right - 12, rect.bottom - 20, 4, 4))


def _draw_brown_table(screen, rect):
    """Draw a sturdy brown table with continuous, full-length legs."""
    shadow = rect.move(3, 4)
    pygame.draw.rect(screen, (55, 39, 30), shadow, border_radius=3)

    # Draw two broad supports from the apron all the way to the floor edge;
    # this avoids the disconnected-looking short leg fragments.
    support_width = max(15, rect.width // 9)
    support_top = rect.y + max(29, rect.height // 3)
    support_bottom = rect.bottom - 3
    for support_x in (rect.x + 15, rect.right - 15 - support_width):
        support = pygame.Rect(support_x, support_top, support_width, support_bottom - support_top)
        pygame.draw.rect(screen, (102, 59, 35), support)
        pygame.draw.line(screen, (153, 94, 57), support.topleft,
                         (support.left, support.bottom), 2)
        pygame.draw.line(screen, (72, 43, 29), support.topright,
                         support.bottomright, 2)

    apron = pygame.Rect(rect.x + 7, rect.y + 24, rect.width - 14, max(10, rect.height // 7))
    pygame.draw.rect(screen, (119, 68, 39), apron)
    pygame.draw.line(screen, (83, 47, 29), apron.bottomleft, apron.bottomright, 2)

    top_height = max(24, rect.height // 3)
    top = pygame.Rect(rect.x, rect.y, rect.width, top_height)
    pygame.draw.rect(screen, (133, 77, 43), top, border_radius=4)
    pygame.draw.rect(screen, (177, 112, 64), top.inflate(-6, -6), border_radius=3)
    pygame.draw.line(screen, (211, 154, 96),
                     (top.x + 7, top.y + 5), (top.right - 8, top.y + 5), 2)
    pygame.draw.line(screen, (151, 91, 52),
                     (top.x + 18, top.y + top_height // 2),
                     (top.right - 20, top.y + top_height // 2), 1)
    pygame.draw.line(screen, (105, 60, 35), top.bottomleft, top.bottomright, 2)


def _draw_desk_cabinet(screen, rect):
    """Draw the father's desk as a dark wooden cabinet, with no separate legs."""
    # Cabinet body clearly distinguishes the storage base from its thick top.
    body = pygame.Rect(rect.x + 5, rect.y + rect.height // 3, rect.width - 10,
                       rect.height - rect.height // 3 - 3)
    pygame.draw.rect(screen, (64, 42, 31), body)
    pygame.draw.rect(screen, (105, 67, 43), body, 2)
    pygame.draw.rect(screen, (84, 53, 36),
                     pygame.Rect(body.x + 5, body.y + 5, body.width - 10, body.height - 8))

    # Two cabinet doors and a center seam make the base read as a komoda.
    panel_gap = 4
    panel_width = max(1, (body.width - 16 - panel_gap) // 2)
    panel_height = max(1, body.height - 16)
    for index in range(2):
        panel = pygame.Rect(body.x + 7 + index * (panel_width + panel_gap),
                            body.y + 6, panel_width, panel_height)
        pygame.draw.rect(screen, (112, 72, 45), panel)
        pygame.draw.rect(screen, (74, 47, 34), panel, 2)
        handle_x = panel.right - 7
        pygame.draw.circle(screen, (214, 174, 91), (handle_x, panel.centery), 2)

    top_height = max(18, rect.height // 4)
    top = pygame.Rect(rect.x, rect.y, rect.width, top_height)
    pygame.draw.rect(screen, (61, 39, 29), top.move(2, 3), border_radius=3)
    pygame.draw.rect(screen, (91, 57, 37), top, border_radius=3)
    pygame.draw.rect(screen, (128, 83, 51), top.inflate(-6, -6), border_radius=2)
    pygame.draw.line(screen, (167, 116, 72),
                     (top.x + 7, top.y + 5), (top.right - 8, top.y + 5), 2)
    pygame.draw.line(screen, (70, 44, 31), top.bottomleft, top.bottomright, 2)


def _draw_sofa(screen, rect):
    """Draw a pixel-art beige sofa inspired by the provided reference."""
    pygame.draw.rect(screen, (47, 42, 37), rect.move(0, 5), border_radius=9)
    pygame.draw.rect(screen, (106, 79, 57), rect, border_radius=9)
    arm_width = max(24, rect.width // 8)
    back_height = max(28, rect.height // 3)
    seat_y = rect.y + back_height + 13
    seat_height = rect.bottom - seat_y - 15

    pygame.draw.rect(screen, (164, 129, 96),
                     (rect.x + 4, rect.y + 13, arm_width, rect.height - 23), border_radius=6)
    pygame.draw.rect(screen, (164, 129, 96),
                     (rect.right - arm_width - 4, rect.y + 13, arm_width, rect.height - 23),
                     border_radius=6)
    pygame.draw.line(screen, (207, 177, 139),
                     (rect.x + 9, rect.y + 20), (rect.x + 9, rect.bottom - 21), 3)
    pygame.draw.line(screen, (207, 177, 139),
                     (rect.right - 10, rect.y + 20), (rect.right - 10, rect.bottom - 21), 3)

    cushion_gap = 5
    inner_left = rect.x + arm_width + 7
    inner_width = rect.width - 2 * (arm_width + 7)
    cushion_width = (inner_width - cushion_gap) // 2
    cushion_height = max(25, back_height - 3)
    for index in range(2):
        cushion = pygame.Rect(inner_left + index * (cushion_width + cushion_gap),
                              rect.y + 7, cushion_width, cushion_height)
        pygame.draw.rect(screen, (185, 153, 119), cushion, border_radius=5)
        pygame.draw.rect(screen, (218, 191, 157), cushion.inflate(-7, -7), border_radius=4)
        pygame.draw.line(screen, (157, 125, 94),
                         (cushion.x + 7, cushion.bottom - 5),
                         (cushion.right - 7, cushion.bottom - 5), 2)

    seat = pygame.Rect(inner_left, seat_y, inner_width, seat_height)
    pygame.draw.rect(screen, (174, 139, 103), seat, border_radius=5)
    pygame.draw.rect(screen, (198, 164, 127), seat.inflate(-5, -5), border_radius=4)
    pygame.draw.line(screen, (151, 116, 84),
                     (seat.x + 5, seat.y + 5), (seat.right - 5, seat.y + 5), 2)
    pygame.draw.line(screen, (139, 105, 77),
                     (rect.x + arm_width + 5, rect.bottom - 13),
                     (rect.right - arm_width - 5, rect.bottom - 13), 3)
    foot_width = max(10, rect.width // 16)
    for foot_x in (rect.x + 20, rect.right - 20 - foot_width):
        pygame.draw.rect(screen, (48, 47, 43),
                         (foot_x, rect.bottom - 1, foot_width, 9))


class TopDown:
    """Top-down rooms with interactables, tasks, lights, and inventory."""

    TOILET_FADE_OUT_MS = 700
    TOILET_FADE_HOLD_MS = 1200
    TOILET_FADE_IN_MS = 900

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
        self.facing = (0, 1)
        self.toys = {
            "czerwony klocek": pygame.Rect(120, 300, 32, 32),
            "niebieski samochodzik": pygame.Rect(220, 430, 42, 24),
            "zielona pilka": pygame.Rect(350, 300, 32, 32),
            "zolty miś": pygame.Rect(420, 470, 36, 36),
            "fioletowa ksiazka": pygame.Rect(270, 560, 38, 30),
        }
        self.toy_box = pygame.Rect(650, 560, 70, 60)
        self.office_inspect = pygame.Rect(500, 140, 170, 90)
        self.key_rect = pygame.Rect(665, 218, 34, 18)
        self.toilet_rect = pygame.Rect(560, 440, 90, 110)
        self.toilet_phase = None
        self.toilet_phase_started = 0
        self._position_room_objects()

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

    def _at_exit(self):
        return self.player.rect.colliderect(self.exit_door.inflate(20, 42).move(0, -12))

    def _near_rect(self, rect, margin=38):
        return self.player.rect.colliderect(rect.inflate(margin, margin))

    def _near_light_switch(self):
        return self._near_rect(self.light_switch, 48)

    def _near_microwave(self):
        return self._near_rect(self.microwave_rect, 40)

    def _near_key(self):
        return self.room_id == "bathroom" and self._near_rect(self.key_rect, 48)

    def _near_toilet(self):
        return self.room_id == "bathroom" and self._near_rect(self.toilet_rect, 48)

    def _can_use_toilet(self):
        return (self._near_toilet() and self.quest_state["meal_delivered"]
                and self.quest_state["toys_delivered"] and not self.quest_state["bathroom_done"]
                and self.toilet_phase is None)

    def _start_toilet_fade(self):
        self.toilet_phase = "out"
        self.toilet_phase_started = pygame.time.get_ticks()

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
                if self.toilet_phase is not None:
                    return None
                if self._at_exit():
                    return "side", self.room_id
                if self._near_key() and not self.quest_state["has_key"]:
                    self.quest_state["has_key"] = True
                    self.quest_state["dialogue"] = "Znalazłem klucz do gabinetu w łazience."
                    self.quest_state["dialogue_until"] = pygame.time.get_ticks() + 4500
                elif self._can_use_toilet():
                    self._start_toilet_fade()
                elif self._near_light_switch():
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
        if self.toilet_phase is not None:
            elapsed = pygame.time.get_ticks() - self.toilet_phase_started
            if self.toilet_phase == "out" and elapsed >= self.TOILET_FADE_OUT_MS:
                self.quest_state["bathroom_done"] = True
                self.quest_state["lights_out"] = True
                self.quest_state["dialogue"] = "Zrobiło się ciemno. Światła przestały działać."
                self.quest_state["dialogue_until"] = pygame.time.get_ticks() + 5000
                self.toilet_phase = "hold"
                self.toilet_phase_started = pygame.time.get_ticks()
            elif self.toilet_phase == "hold" and elapsed >= self.TOILET_FADE_HOLD_MS:
                self.toilet_phase = "in"
                self.toilet_phase_started = pygame.time.get_ticks()
            elif self.toilet_phase == "in" and elapsed >= self.TOILET_FADE_IN_MS:
                self.toilet_phase = None
            return

        keys = pygame.key.get_pressed()
        dx = int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - int(keys[pygame.K_a] or keys[pygame.K_LEFT])
        dy = int(keys[pygame.K_s] or keys[pygame.K_DOWN]) - int(keys[pygame.K_w] or keys[pygame.K_UP])
        if dx or dy:
            if dx and dy:
                self.facing = (dx, dy)
            elif dx:
                self.facing = (dx, 0)
            else:
                self.facing = (0, dy)
        room = ROOMS[self.room_id]
        walkable = room["bounds"].inflate(-WALL_THICKNESS * 2, -WALL_THICKNESS * 2)
        self._move_axis(dx * self.player.speed, "x", walkable, room["furniture"])
        self._move_axis(dy * self.player.speed, "y", walkable, room["furniture"])

        remaining = self._timer_remaining()
        if remaining == 0 and self.microwave_started_at is not None:
            self.quest_state["meal_ready"] = True

    def _draw_darkness(self, screen):
        mask = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        mask.fill((10, 10, 14))
        center = self.player.rect.center
        flashlight_on = self.quest_state["flashlight_on"]
        radius = 260 if flashlight_on else 38
        for current_radius in range(radius, 0, -4):
            brightness = 20 + int(235 * (1 - current_radius / radius))
            pygame.draw.circle(mask, (brightness, brightness, brightness), center, current_radius)
        screen.blit(mask, (0, 0), special_flags=pygame.BLEND_RGB_MULT)

    def _draw_key_icon(self, screen, x, y):
        yellow = (255, 215, 0)
        pygame.draw.circle(screen, yellow, (x + 7, y + 7), 6, 2)
        pygame.draw.line(screen, yellow, (x + 13, y + 7), (x + 28, y + 7), 3)
        pygame.draw.line(screen, yellow, (x + 22, y + 7), (x + 22, y + 12), 2)

    def _draw_world_key(self, screen, rect):
        gold = (255, 205, 45)
        pygame.draw.circle(screen, (95, 62, 18), (rect.x + 9, rect.y + 10), 8, 5)
        pygame.draw.circle(screen, gold, (rect.x + 9, rect.y + 10), 7, 3)
        pygame.draw.line(screen, gold, (rect.x + 16, rect.y + 10), (rect.right + 8, rect.y + 10), 5)
        pygame.draw.line(screen, gold, (rect.x + 27, rect.y + 10), (rect.x + 27, rect.y + 17), 4)
        pygame.draw.line(screen, gold, (rect.right + 5, rect.y + 10), (rect.right + 5, rect.y + 15), 3)

    def _draw_toilet_fade(self, screen):
        if self.toilet_phase is None:
            return
        elapsed = pygame.time.get_ticks() - self.toilet_phase_started
        if self.toilet_phase == "out":
            alpha = min(255, int(255 * elapsed / self.TOILET_FADE_OUT_MS))
        elif self.toilet_phase == "hold":
            alpha = 255
        else:
            alpha = max(0, 255 - int(255 * elapsed / self.TOILET_FADE_IN_MS))
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill((0, 0, 0))
        overlay.set_alpha(alpha)
        screen.blit(overlay, (0, 0))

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

        for name, furniture_rect in room["furniture"]:
            if name == "Telewizor":
                _draw_tv(screen, furniture_rect)
            elif name in ("Stolik", "Stol"):
                _draw_brown_table(screen, furniture_rect)
            elif name == "Biurko":
                _draw_desk_cabinet(screen, furniture_rect)
            elif name == "Sofa":
                _draw_sofa(screen, furniture_rect)
            else:
                color = (75, 55, 35)
                if name == "Mikrofalowka":
                    color = (130, 135, 140)
                pygame.draw.rect(screen, color, furniture_rect)
                pygame.draw.rect(screen, (220, 190, 130), furniture_rect, 3)

            label = self.small_font.render(name, True, (255, 255, 255))
            if name in ("Telewizor", "Stolik", "Stol", "Sofa", "Biurko"):
                label_rect = label.get_rect(midtop=(furniture_rect.centerx, furniture_rect.bottom + 2))
            else:
                label_rect = label.get_rect(center=furniture_rect.center)
            screen.blit(label, label_rect)

        if self.room_id == "bathroom" and not self.quest_state["has_key"]:
            self._draw_world_key(screen, self.key_rect)
            if self._near_key():
                screen.blit(self.small_font.render("E: podnies klucz", True, (255, 230, 80)),
                            (self.key_rect.left - 38, self.key_rect.top - 25))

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

        switch_color = (245, 220, 100) if self.lights_on[self.room_id] else (100, 65, 50)
        pygame.draw.rect(screen, (35, 35, 35), self.light_switch.inflate(6, 6), border_radius=5)
        pygame.draw.rect(screen, switch_color, self.light_switch, border_radius=4)
        self.player.draw(screen)

        if not self.lights_on[self.room_id] or self.quest_state.get("lights_out", False):
            self._draw_darkness(screen)

        title = self.font.render(room["name"], True, (255, 255, 255))
        screen.blit(title, (35, 32))
        self._draw_tasks(screen)
        if self.quest_state["has_key"]:
            screen.blit(self.small_font.render("KLUCZ DO GABINETU", True, (255, 220, 50)),
                        (SCREEN_WIDTH - 200, 20))
        if self.quest_state["basement_key"]:
            screen.blit(self.small_font.render("KLUCZ DO PIWNICY", True, (255, 220, 50)),
                        (SCREEN_WIDTH - 200, 44))
        if self.quest_state["meal_ready"]:
            plate = self.small_font.render("TALERZ Z JEDZENIEM", True, (255, 235, 130))
            screen.blit(plate, (SCREEN_WIDTH - plate.get_width() - 12, 68))
        if self.quest_state["flashlight_on"]:
            self._draw_key_icon(screen, SCREEN_WIDTH - 40, SCREEN_HEIGHT - 32)

        if self._can_use_toilet():
            prompt_text = "Nacisnij E, aby skorzystac z toalety"
        elif self._at_exit():
            prompt_text = "Nacisnij E, aby wrocic do korytarza"
        elif self._near_key() and not self.quest_state["has_key"]:
            prompt_text = "E: podnies klucz do gabinetu"
        elif self._near_light_switch():
            prompt_text = "E: wlacz swiatlo" if not self.lights_on[self.room_id] else "E: wylacz swiatlo"
        elif self.room_id == "kitchen" and self._near_microwave():
            if self.quest_state["meal_ready"]:
                prompt_text = "Talerz gotowy - E, aby zabrac go"
            elif self.microwave_started_at is not None:
                prompt_text = "Mikrofalowka pracuje - poczekaj 10 sekund"
            else:
                prompt_text = "Kliknij mikrofalke lub E, aby wlaczyc timer"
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
        else:
            prompt_text = "F: latarka | Podejdz do wlacznika lub drzwi"
        prompt = self.small_font.render(prompt_text, True, (255, 255, 255))
        screen.blit(prompt, (35, SCREEN_HEIGHT - 30))
        self._draw_toilet_fade(screen)
