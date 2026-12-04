import pygame

from player import Player
from settings import SCREEN_HEIGHT, SCREEN_WIDTH


ROOM_RECT = pygame.Rect(20, 20, SCREEN_WIDTH - 40, SCREEN_HEIGHT - 40)
ROOM_BOUNDS = ROOM_RECT.inflate(-20, -20)
DOOR_SIZE = 70
DOOR_THICKNESS = 20
DOOR_COLOR = (139, 69, 19)


def make_door(direction, destination):
    """Create a door and the position where the player arrives in the next room."""
    center = SCREEN_WIDTH // 2

    if direction == "north":
        return pygame.Rect(center - DOOR_SIZE // 2, 20, DOOR_SIZE, DOOR_THICKNESS), destination, (center, 65)
    if direction == "south":
        return pygame.Rect(center - DOOR_SIZE // 2, SCREEN_HEIGHT - 40, DOOR_SIZE, DOOR_THICKNESS), destination, (center, SCREEN_HEIGHT - 65)
    if direction == "east":
        return pygame.Rect(SCREEN_WIDTH - 40, center - DOOR_SIZE // 2, DOOR_THICKNESS, DOOR_SIZE), destination, (SCREEN_WIDTH - 65, center)
    if direction == "west":
        return pygame.Rect(20, center - DOOR_SIZE // 2, DOOR_THICKNESS, DOOR_SIZE), destination, (65, center)
    raise ValueError(f"Unknown door direction: {direction}")


# Each room lists the doors it has and which room each one leads to.
ROOMS = {
    "hall": {
        "name": "Hall",
        "color": (105, 91, 77),
        "doors": {
            "north": "bedroom",
            "east": "living_room",
            "south": "kitchen",
            "west": "study",
        },
    },
    "bedroom": {
        "name": "Bedroom",
        "color": (105, 82, 105),
        "doors": {"south": "hall"},
    },
    "living_room": {
        "name": "Living room",
        "color": (85, 110, 82),
        "doors": {"west": "hall", "south": "kitchen"},
    },
    "kitchen": {
        "name": "Kitchen",
        "color": (130, 112, 78),
        "doors": {"north": "hall", "east": "living_room"},
    },
    "study": {
        "name": "Study",
        "color": (76, 96, 116),
        "doors": {"east": "hall"},
    },
}

SPAWN_FOR_ENTRY = {
    "north": (SCREEN_WIDTH // 2, 65),
    "south": (SCREEN_WIDTH // 2, SCREEN_HEIGHT - 65),
    "east": (SCREEN_WIDTH - 65, SCREEN_HEIGHT // 2),
    "west": (65, SCREEN_HEIGHT // 2),
}
OPPOSITE_DIRECTION = {
    "north": "south",
    "south": "north",
    "east": "west",
    "west": "east",
}


class TopDown:
    def __init__(self):
        self.room_id = "hall"
        self.player = Player(380, 380, width=40, height=40)
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 28)
        self.doorways = {}
        self._build_doors()

    def _build_doors(self):
        self.doorways = {}
        for direction, destination in ROOMS[self.room_id]["doors"].items():
            rect, _, _ = make_door(direction, destination)
            self.doorways[direction] = (rect, destination)

    def _nearby_door(self):
        # The small margin lets the player interact while standing right at the doorway.
        for direction, (rect, destination) in self.doorways.items():
            if self.player.rect.colliderect(rect.inflate(18, 18)):
                return direction, destination
        return None

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_e:
            nearby_door = self._nearby_door()
            if nearby_door:
                direction, destination = nearby_door
                entry_direction = OPPOSITE_DIRECTION[direction]
                self.room_id = destination
                self.player.rect.center = SPAWN_FOR_ENTRY[entry_direction]
                self._build_doors()
        return None

    def update(self):
        keys = pygame.key.get_pressed()
        dx = int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - int(
            keys[pygame.K_a] or keys[pygame.K_LEFT]
        )
        dy = int(keys[pygame.K_s] or keys[pygame.K_DOWN]) - int(
            keys[pygame.K_w] or keys[pygame.K_UP]
        )
        self.player.move(dx, dy, ROOM_BOUNDS)

    def draw(self, screen):
        room = ROOMS[self.room_id]
        screen.fill((25, 25, 25))
        pygame.draw.rect(screen, room["color"], ROOM_RECT)
        pygame.draw.rect(screen, (190, 185, 170), ROOM_RECT, 20)

        for rect, _destination in self.doorways.values():
            pygame.draw.rect(screen, DOOR_COLOR, rect)

        self.player.draw(screen)

        title = self.font.render(room["name"], True, (255, 255, 255))
        screen.blit(title, (35, 32))

        nearby_door = self._nearby_door()
        if nearby_door:
            direction, destination = nearby_door
            destination_name = ROOMS[destination]["name"]
            prompt_text = f"Nacisnij E, aby wejsc: {destination_name}"
        else:
            prompt_text = "Podejdz do brazowych drzwi i nacisnij E"

        prompt = self.small_font.render(prompt_text, True, (255, 255, 255))
        screen.blit(prompt, (35, SCREEN_HEIGHT - 45))
