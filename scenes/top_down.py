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


class TopDown:
    """Interior room view. Its only doorway leads back to the side-view hall."""

    def __init__(self):
        self.room_id = "kitchen"
        self.player = Player(380, 380, width=40, height=40)
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 28)
        self.exit_door = pygame.Rect(SCREEN_WIDTH // 2 - 45, SCREEN_HEIGHT - 64, 90, 24)

    def enter_room(self, room_id):
        """Enter a room at its hallway door, choosing a clear nearby spot."""
        if room_id not in ROOMS:
            return

        self.room_id = room_id
        room = ROOMS[room_id]
        bounds = room["bounds"]
        door_x = self.exit_door.centerx
        # Put the player just inside the room, close enough to use E immediately.
        door_y = self.exit_door.top - self.player.rect.height // 2 - 8

        # Search nearby positions in case furniture is later placed by the doorway.
        offsets = [(0, 0)]
        for distance in (48, 80, 120, 160, 200):
            offsets.extend([
                (-distance, 0), (distance, 0),
                (-distance, -48), (distance, -48),
                (0, -distance),
            ])

        for offset_x, offset_y in offsets:
            candidate = self.player.rect.copy()
            candidate.center = (door_x + offset_x, door_y + offset_y)
            if not bounds.contains(candidate):
                continue
            if any(candidate.colliderect(obstacle) for _name, obstacle in room["furniture"]):
                continue
            self.player.rect = candidate
            return

        # Fallback to room center if all door-adjacent positions are blocked.
        self.player.rect.center = bounds.center

    def _at_exit(self):
        return self.player.rect.colliderect(self.exit_door.inflate(12, 12))

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_e and self._at_exit():
            return "side", "corridor"
        return None

    def _move_axis(self, amount, axis, bounds, furniture):
        """Move pixel-by-pixel on one axis; blocked movement is cancelled, not pushed."""
        direction = 1 if amount > 0 else -1
        for _ in range(abs(amount)):
            if axis == "x":
                self.player.rect.x += direction
            else:
                self.player.rect.y += direction

            self.player.rect.clamp_ip(bounds)
            if any(self.player.rect.colliderect(obstacle) for _name, obstacle in furniture):
                if axis == "x":
                    self.player.rect.x -= direction
                else:
                    self.player.rect.y -= direction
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
        bounds = room["bounds"]
        self._move_axis(dx * self.player.speed, "x", bounds, room["furniture"])
        self._move_axis(dy * self.player.speed, "y", bounds, room["furniture"])

    def draw(self, screen):
        room = ROOMS[self.room_id]
        screen.fill((25, 25, 25))
        pygame.draw.rect(screen, room["color"], room["bounds"])
        pygame.draw.rect(screen, (190, 185, 170), room["bounds"], 20)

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

        if self._at_exit():
            prompt_text = "Nacisnij E, aby wrocic do korytarza"
        else:
            prompt_text = "Podejdz do jedynych drzwi i nacisnij E"
        prompt = self.small_font.render(prompt_text, True, (255, 255, 255))
        screen.blit(prompt, (35, SCREEN_HEIGHT - 45))
