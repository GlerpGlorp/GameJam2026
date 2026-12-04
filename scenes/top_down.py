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
    "bedroom": {
        "name": "Sypialnia",
        "color": (105, 82, 105),
        "bounds": pygame.Rect(60, 40, 680, 720),
        "furniture": [
            ("Lozko", pygame.Rect(100, 180, 260, 180)),
            ("Szafa", pygame.Rect(570, 110, 110, 220)),
            ("Stolik", pygame.Rect(570, 430, 110, 70)),
        ],
    },
    "living_room": {
        "name": "Salon",
        "color": (85, 110, 82),
        "bounds": pygame.Rect(30, 70, 740, 660),
        "furniture": [
            ("Sofa", pygame.Rect(80, 540, 300, 90)),
            ("Telewizor", pygame.Rect(600, 150, 130, 35)),
            ("Stolik kawowy", pygame.Rect(350, 390, 170, 90)),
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
        """Spawn just inside this room's exit, away from furniture."""
        if room_id not in ROOMS:
            return

        self.room_id = room_id
        self._position_exit_door()
        room = ROOMS[room_id]
        bounds = room["bounds"].inflate(-WALL_THICKNESS * 2, -WALL_THICKNESS * 2)

        # Place the player near the exit; try nearby positions if furniture is added there.
        spawn_x = self.exit_door.centerx
        spawn_y = self.exit_door.top - self.player.rect.height // 2 - 12
        offsets = [(0, 0)]
        for distance in (55, 90, 130, 175, 220):
            offsets.extend(((-distance, 0), (distance, 0), (0, -distance)))

        for offset_x, offset_y in offsets:
            candidate = self.player.rect.copy()
            candidate.center = (spawn_x + offset_x, spawn_y + offset_y)
            if bounds.contains(candidate) and not any(
                candidate.colliderect(obstacle) for _name, obstacle in room["furniture"]
            ):
                self.player.rect = candidate
                return

        # Last-resort search on a grid ensures we don't leave the player inside furniture.
        for y in range(bounds.bottom - self.player.rect.height, bounds.top, -30):
            for x in range(bounds.left, bounds.right - self.player.rect.width, 30):
                candidate = self.player.rect.copy()
                candidate.topleft = (x, y)
                if not any(candidate.colliderect(obstacle) for _name, obstacle in room["furniture"]):
                    self.player.rect = candidate
                    return

        self.player.rect.center = bounds.center

    def _at_exit(self):
        # The interaction area extends a little inside the room so the player
        # can press E without walking into the wall.
        interaction_area = self.exit_door.inflate(20, 42).move(0, -12)
        return self.player.rect.colliderect(interaction_area)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_e and self._at_exit():
            # Keep the room ID so the corridor can return the player to that door.
            return "side", self.room_id
        return None

    def _move_axis(self, amount, axis, bounds, furniture):
        """Resolve each pixel separately to prevent wall/furniture corner jitter."""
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
        # Keep the whole player inside the inner edge of the walls.
        walkable_bounds = room["bounds"].inflate(-WALL_THICKNESS * 2, -WALL_THICKNESS * 2)
        self._move_axis(dx * self.player.speed, "x", walkable_bounds, room["furniture"])
        self._move_axis(dy * self.player.speed, "y", walkable_bounds, room["furniture"])

    def draw(self, screen):
        room = ROOMS[self.room_id]
        screen.fill((25, 25, 25))
        pygame.draw.rect(screen, room["color"], room["bounds"])
        pygame.draw.rect(screen, (190, 185, 170), room["bounds"], WALL_THICKNESS)

        # Leave a visible opening in the bottom wall for the corridor exit.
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

        prompt_text = (
            "Nacisnij E, aby wrocic do korytarza"
            if self._at_exit()
            else "Podejdz do drzwi i nacisnij E, aby wrocic"
        )
        prompt = self.small_font.render(prompt_text, True, (255, 255, 255))
        screen.blit(prompt, (35, SCREEN_HEIGHT - 45))
