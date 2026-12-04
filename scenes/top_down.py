import pygame

from player import Player
from settings import SCREEN_HEIGHT, SCREEN_WIDTH


ROOMS = {
    "kitchen": {
        "name": "Kuchnia",
        "color": (130, 112, 78),
        "bounds": pygame.Rect(40, 40, 720, 720),
        "doors": {"north": "bedroom", "east": "living_room", "west": "study"},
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
        "doors": {"south": "kitchen", "east": "living_room"},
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
        "doors": {"west": "kitchen", "north": "bedroom", "south": "study"},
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
        "doors": {"east": "kitchen", "north": "living_room"},
        "furniture": [
            ("Biurko", pygame.Rect(500, 140, 170, 90)),
            ("Komputer", pygame.Rect(535, 105, 100, 30)),
            ("Regal", pygame.Rect(100, 520, 220, 110)),
        ],
    },
}

OPPOSITE_DIRECTION = {
    "north": "south",
    "south": "north",
    "east": "west",
    "west": "east",
}


class TopDown:
    def __init__(self):
        self.room_id = "kitchen"
        self.player = Player(380, 380, width=40, height=40)
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 28)
        self.doorways = {}
        self._build_doors()

    def _build_doors(self):
        room = ROOMS[self.room_id]
        bounds = room["bounds"]
        center_x, center_y = bounds.center
        door_width, door_depth = 72, 24
        self.doorways = {}

        for direction, destination in room["doors"].items():
            if direction == "north":
                rect = pygame.Rect(center_x - door_width // 2, bounds.top, door_width, door_depth)
            elif direction == "south":
                rect = pygame.Rect(center_x - door_width // 2, bounds.bottom - door_depth, door_width, door_depth)
            elif direction == "east":
                rect = pygame.Rect(bounds.right - door_depth, center_y - door_width // 2, door_depth, door_width)
            else:  # west
                rect = pygame.Rect(bounds.left, center_y - door_width // 2, door_depth, door_width)
            self.doorways[direction] = (rect, destination)

    def enter_room(self, room_id):
        """Called by the side-view corridor when a room door is entered."""
        if room_id in ROOMS:
            self.room_id = room_id
            self.player.rect.center = ROOMS[room_id]["bounds"].center
            self._build_doors()

    def _nearby_door(self):
        for direction, (rect, destination) in self.doorways.items():
            if self.player.rect.colliderect(rect.inflate(24, 24)):
                return direction, destination
        return None

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_e:
            nearby_door = self._nearby_door()
            if nearby_door:
                direction, destination = nearby_door
                entry_direction = OPPOSITE_DIRECTION[direction]
                self.room_id = destination
                self._build_doors()
                bounds = ROOMS[destination]["bounds"]
                cx, cy = bounds.center
                spawn_positions = {
                    "north": (cx, bounds.top + 55),
                    "south": (cx, bounds.bottom - 55),
                    "east": (bounds.right - 55, cy),
                    "west": (bounds.left + 55, cy),
                }
                self.player.rect.center = spawn_positions[entry_direction]
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_BACKSPACE:
            return "side"
        return None

    def _move_axis(self, amount, axis, bounds, furniture):
        """Move one axis at a time to slide smoothly along furniture corners."""
        if amount == 0:
            return

        if axis == "x":
            self.player.rect.x += amount
        else:
            self.player.rect.y += amount

        self.player.rect.clamp_ip(bounds)
        for _name, obstacle in furniture:
            if not self.player.rect.colliderect(obstacle):
                continue
            if axis == "x":
                if amount > 0:
                    self.player.rect.right = obstacle.left
                else:
                    self.player.rect.left = obstacle.right
            else:
                if amount > 0:
                    self.player.rect.bottom = obstacle.top
                else:
                    self.player.rect.top = obstacle.bottom
            self.player.rect.clamp_ip(bounds)

    def update(self):
        keys = pygame.key.get_pressed()
        dx = int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - int(
            keys[pygame.K_a] or keys[pygame.K_LEFT]
        )
        dy = int(keys[pygame.K_s] or keys[pygame.K_DOWN]) - int(
            keys[pygame.K_w] or keys[pygame.K_UP]
        )

        room = ROOMS[self.room_id]
        bounds = room["bounds"].inflate(-self.player.rect.width, -self.player.rect.height)
        self._move_axis(dx * self.player.speed, "x", bounds, room["furniture"])
        self._move_axis(dy * self.player.speed, "y", bounds, room["furniture"])

    def draw(self, screen):
        room = ROOMS[self.room_id]
        screen.fill((25, 25, 25))
        pygame.draw.rect(screen, room["color"], room["bounds"])
        pygame.draw.rect(screen, (190, 185, 170), room["bounds"], 20)

        for name, furniture_rect in room["furniture"]:
            pygame.draw.rect(screen, (75, 55, 35), furniture_rect)
            pygame.draw.rect(screen, (220, 190, 130), furniture_rect, 3)
            label = self.small_font.render(name, True, (255, 255, 255))
            screen.blit(label, label.get_rect(center=furniture_rect.center))

        for door_rect, _destination in self.doorways.values():
            pygame.draw.rect(screen, (139, 69, 19), door_rect)
            pygame.draw.rect(screen, (220, 180, 120), door_rect, 2)

        self.player.draw(screen)
        title = self.font.render(room["name"], True, (255, 255, 255))
        screen.blit(title, (35, 32))

        nearby_door = self._nearby_door()
        if nearby_door:
            destination_name = ROOMS[nearby_door[1]]["name"]
            prompt_text = f"Nacisnij E, aby wejsc: {destination_name}"
        else:
            prompt_text = "Podejdz do brazowych drzwi i nacisnij E"
        prompt = self.small_font.render(prompt_text, True, (255, 255, 255))
        screen.blit(prompt, (35, SCREEN_HEIGHT - 45))
