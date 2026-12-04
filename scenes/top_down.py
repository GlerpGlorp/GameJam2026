import pygame

from player import Player
from settings import SCREEN_HEIGHT, SCREEN_WIDTH


ROOMS = {
    "kitchen": {
        "name": "Kuchnia",
        "color": (130, 112, 78),
        "bounds": pygame.Rect(40, 40, 720, 720),
        "furniture": [
            ("Szafka", pygame.Rect(80, 110, 230, 70)),
            ("Lodowka", pygame.Rect(650, 110, 100, 130)),
            ("Stol", pygame.Rect(320, 390, 180, 100)),
        ],
    },
    "bathroom": {
        "name": "Lazienka",
        "color": (90, 125, 145),
        "bounds": pygame.Rect(60, 40, 680, 720),
        "furniture": [
            ("Wanna", pygame.Rect(100, 110, 260, 100)),
            ("Umywalka", pygame.Rect(540, 130, 120, 75)),
            ("Toaleta", pygame.Rect(560, 440, 90, 110)),
        ],
    },
    "living_room": {
        "name": "Salon",
        "color": (85, 110, 82),
        "bounds": pygame.Rect(30, 70, 740, 660),
        "furniture": [
            ("Sofa", pygame.Rect(80, 540, 300, 90)),
            ("Telewizor", pygame.Rect(600, 150, 130, 35)),
            ("Stolik", pygame.Rect(350, 390, 170, 90)),
        ],
    },
    "study": {
        "name": "Gabinet",
        "color": (76, 96, 116),
        "bounds": pygame.Rect(80, 40, 640, 720),
        "furniture": [
            ("Biurko", pygame.Rect(500, 140, 170, 90)),
            ("Komputer", pygame.Rect(535, 105, 100, 30)),
            ("Regal", pygame.Rect(100, 520, 220, 110)),
        ],
    },
    "brothers_room": {
        **{
            "color": (85, 110, 82),
            "bounds": pygame.Rect(30, 70, 740, 660),
            "furniture": [
                ("Sofa", pygame.Rect(80, 540, 300, 90)),
                ("Telewizor", pygame.Rect(600, 150, 130, 35)),
                ("Stolik", pygame.Rect(350, 390, 170, 90)),
            ],
        },
        "name": "Pokój brata",
    },
    "parents_room": {
        **{
            "color": (76, 96, 116),
            "bounds": pygame.Rect(80, 40, 640, 720),
            "furniture": [
                ("Biurko", pygame.Rect(500, 140, 170, 90)),
                ("Komputer", pygame.Rect(535, 105, 100, 30)),
                ("Regal", pygame.Rect(100, 520, 220, 110)),
            ],
        },
        "name": "Pokój rodziców",
    },
    "my_room": {
        **{
            "color": (130, 112, 78),
            "bounds": pygame.Rect(40, 40, 720, 720),
            "furniture": [
                ("Szafka", pygame.Rect(80, 110, 230, 70)),
                ("Lodowka", pygame.Rect(650, 110, 100, 130)),
                ("Stol", pygame.Rect(320, 390, 180, 100)),
            ],
        },
        "name": "Mój pokój",
    },
    "upstairs_bathroom": {
        **{
            "color": (90, 125, 145),
            "bounds": pygame.Rect(60, 40, 680, 720),
            "furniture": [
                ("Wanna", pygame.Rect(100, 110, 260, 100)),
                ("Umywalka", pygame.Rect(540, 130, 120, 75)),
                ("Toaleta", pygame.Rect(560, 440, 90, 110)),
            ],
        },
        "name": "Łazienka",
    },
}

WALL_THICKNESS = 20
LIGHT_RADIUS = 190


class TopDown:
    """Interior room view. Each room has an independent light and corridor exit."""

    def __init__(self):
        self.room_id = "kitchen"
        self.player = Player(380, 380, width=40, height=40)
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 28)
        self.lights_on = {room_id: True for room_id in ROOMS}
        self.exit_door = pygame.Rect(0, 0, 100, WALL_THICKNESS)
        self.light_switch = pygame.Rect(0, 0, 28, 38)
        self._position_room_objects()

    def _position_room_objects(self):
        bounds = ROOMS[self.room_id]["bounds"]
        self.exit_door = pygame.Rect(
            bounds.centerx - 50, bounds.bottom - WALL_THICKNESS, 100, WALL_THICKNESS
        )
        # Wall switch near the upper-left corner, clear of room furniture.
        self.light_switch = pygame.Rect(bounds.left + 28, bounds.top + 28, 28, 38)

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
            if walkable.contains(candidate) and not any(
                candidate.colliderect(obstacle) for _name, obstacle in room["furniture"]
            ):
                self.player.rect = candidate
                return

    def _at_exit(self):
        return self.player.rect.colliderect(self.exit_door.inflate(20, 42).move(0, -12))

    def _near_light_switch(self):
        return self.player.rect.colliderect(self.light_switch.inflate(48, 48))

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_e:
            if self._near_light_switch():
                self.lights_on[self.room_id] = not self.lights_on[self.room_id]
            elif self._at_exit():
                return "side", self.room_id
        return None

    def _move_axis(self, amount, axis, bounds, furniture):
        direction = 1 if amount > 0 else -1
        for _ in range(abs(amount)):
            previous_position = self.player.rect.topleft
            if axis == "x":
                self.player.rect.x += direction
            else:
                self.player.rect.y += direction
            self.player.rect.clamp_ip(bounds)
            if any(self.player.rect.colliderect(obstacle) for _name, obstacle in furniture):
                self.player.rect.topleft = previous_position
                break

    def update(self):
        keys = pygame.key.get_pressed()
        dx = int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - int(
            keys[pygame.K_a] or keys[pygame.K_LEFT]
        )
        dy = int(keys[pygame.K_s] or keys[pygame.K_DOWN]) - int(
            keys[pygame.K_w] or keys[pygame.K_UP]
        )
        room = ROOMS[self.room_id]
        walkable = room["bounds"].inflate(-WALL_THICKNESS * 2, -WALL_THICKNESS * 2)
        self._move_axis(dx * self.player.speed, "x", walkable, room["furniture"])
        self._move_axis(dy * self.player.speed, "y", walkable, room["furniture"])

    def _apply_darkness(self, screen):
        """Dim the room while keeping a soft circle of visibility around the player."""
        mask = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        mask.fill((34, 34, 34))
        center = self.player.rect.center
        center_x = max(-LIGHT_RADIUS, min(SCREEN_WIDTH + LIGHT_RADIUS, center[0]))
        center_y = max(-LIGHT_RADIUS, min(SCREEN_HEIGHT + LIGHT_RADIUS, center[1]))
        for radius in range(LIGHT_RADIUS, 0, -5):
            brightness = 34 + int(215 * (1 - radius / LIGHT_RADIUS))
            pygame.draw.circle(mask, (brightness, brightness, brightness),
                               (center_x, center_y), radius)
        screen.blit(mask, (0, 0), special_flags=pygame.BLEND_RGB_MULT)

    def draw(self, screen):
        room = ROOMS[self.room_id]
        screen.fill((25, 25, 25))
        pygame.draw.rect(screen, room["color"], room["bounds"])
        pygame.draw.rect(screen, (190, 185, 170), room["bounds"], WALL_THICKNESS)
        pygame.draw.rect(screen, room["color"], self.exit_door)
        pygame.draw.rect(screen, (139, 69, 19), self.exit_door)
        pygame.draw.rect(screen, (220, 180, 120), self.exit_door, 2)

        for name, furniture_rect in room["furniture"]:
            pygame.draw.rect(screen, (75, 55, 35), furniture_rect)
            pygame.draw.rect(screen, (220, 190, 130), furniture_rect, 3)
            label = self.small_font.render(name, True, (255, 255, 255))
            screen.blit(label, label.get_rect(center=furniture_rect.center))

        # Wall switch: green when the room light is on, red when off.
        switch_color = (245, 220, 100) if self.lights_on[self.room_id] else (100, 65, 50)
        pygame.draw.rect(screen, (35, 35, 35), self.light_switch.inflate(6, 6), border_radius=5)
        pygame.draw.rect(screen, switch_color, self.light_switch, border_radius=4)
        self.player.draw(screen)

        if not self.lights_on[self.room_id]:
            self._apply_darkness(screen)

        title = self.font.render(room["name"], True, (255, 255, 255))
        screen.blit(title, (35, 32))
        if self._near_light_switch():
            prompt_text = "E: wlacz swiatlo" if not self.lights_on[self.room_id] else "E: wylacz swiatlo"
        elif self._at_exit():
            prompt_text = "Nacisnij E, aby wrocic do korytarza"
        else:
            prompt_text = "Podejdz do wlacznika lub drzwi i nacisnij E"
        prompt = self.small_font.render(prompt_text, True, (255, 255, 255))
        screen.blit(prompt, (35, SCREEN_HEIGHT - 45))
