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
    "brother_room": {
        "name": "Pokoj brata",
        "color": (85, 105, 130),
        "bounds": pygame.Rect(40, 40, 720, 720),
        "furniture": [
            ("Lozko", pygame.Rect(80, 110, 250, 170)),
            ("Biurko", pygame.Rect(500, 100, 200, 90)),
            ("Komputer", pygame.Rect(540, 70, 110, 30)),
            ("Szafa", pygame.Rect(540, 430, 150, 220)),
        ],
    },
    "my_room": {
        "name": "Moj pokoj",
        "color": (115, 90, 125),
        "bounds": pygame.Rect(60, 50, 680, 700),
        "furniture": [
            ("Lozko", pygame.Rect(100, 430, 260, 180)),
            ("Biurko", pygame.Rect(430, 100, 220, 100)),
            ("Regał", pygame.Rect(100, 110, 100, 230)),
            ("Komoda", pygame.Rect(500, 400, 150, 80)),
        ],
    },
    "parents_room": {
        "name": "Pokoj rodzicow",
        "color": (115, 100, 85),
        "bounds": pygame.Rect(30, 50, 740, 700),
        "furniture": [
            ("Lozko", pygame.Rect(100, 130, 300, 190)),
            ("Szafa", pygame.Rect(550, 120, 160, 250)),
            ("Komoda", pygame.Rect(510, 480, 190, 90)),
            ("Stolik", pygame.Rect(110, 390, 100, 70)),
        ],
    },
    "toilet": {
        "name": "Toaleta",
        "color": (90, 130, 145),
        "bounds": pygame.Rect(220, 70, 360, 660),
        "furniture": [
            ("Toaleta", pygame.Rect(340, 140, 110, 140)),
            ("Umywalka", pygame.Rect(260, 390, 120, 80)),
            ("Szafka", pygame.Rect(420, 540, 110, 100)),
        ],
    },
}

WALL_THICKNESS = 20


class TopDown:
    """Interior room view. Each room has one exit back to the corridor."""

    def __init__(self):
        self.room_id = "kitchen"
        self.player = Player(380, 380, width=40, height=40)
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 28)
        self.exit_door = pygame.Rect(0, 0, 100, WALL_THICKNESS)
        self._position_exit_door()

    def _position_exit_door(self):
        bounds = ROOMS[self.room_id]["bounds"]
        self.exit_door = pygame.Rect(
            bounds.centerx - 50, bounds.bottom - WALL_THICKNESS, 100, WALL_THICKNESS
        )

    def enter_room(self, room_id):
        if room_id not in ROOMS:
            return

        self.room_id = room_id
        self._position_exit_door()
        room = ROOMS[room_id]
        walkable = room["bounds"].inflate(-WALL_THICKNESS * 2, -WALL_THICKNESS * 2)
        spawn_x = self.exit_door.centerx
        spawn_y = self.exit_door.top - self.player.rect.height // 2 - 12

        # Start inside the doorway and choose another nearby clear spot if needed.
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

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_e and self._at_exit():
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

        self.player.draw(screen)
        title = self.font.render(room["name"], True, (255, 255, 255))
        screen.blit(title, (35, 32))
        prompt_text = "Nacisnij E, aby wrocic do korytarza" if self._at_exit() else "Podejdz do drzwi i nacisnij E, aby wrocic"
        prompt = self.small_font.render(prompt_text, True, (255, 255, 255))
        screen.blit(prompt, (35, SCREEN_HEIGHT - 45))
