import pygame

from player import Player
from settings import SCREEN_HEIGHT, SCREEN_WIDTH


ROOM_RECT = pygame.Rect(20, 20, SCREEN_WIDTH - 40, SCREEN_HEIGHT - 40)
ROOM_BOUNDS = ROOM_RECT.inflate(-20, -20)


ROOMS = {
    "kitchen": {
        "name": "Kuchnia",
        "color": (130, 112, 78),
        "bounds": pygame.Rect(40, 40, 720, 720),
        "furniture": [
            ("Szafka", pygame.Rect(80, 80, 230, 70)),
            ("Lodowka", pygame.Rect(650, 80, 100, 130)),
            ("Stol", pygame.Rect(320, 390, 180, 100)),
        ],
    },
    "bedroom": {
        "name": "Sypialnia",
        "color": (105, 82, 105),
        "bounds": pygame.Rect(60, 40, 680, 720),
        "furniture": [
            ("Lozko", pygame.Rect(100, 180, 260, 180)),
            ("Szafa", pygame.Rect(570, 80, 110, 220)),
            ("Stolik", pygame.Rect(570, 430, 110, 70)),
        ],
    },
    "living_room": {
        "name": "Salon",
        "color": (85, 110, 82),
        "bounds": pygame.Rect(30, 70, 740, 660),
        "furniture": [
            ("Sofa", pygame.Rect(80, 540, 300, 90)),
            ("Telewizor", pygame.Rect(600, 120, 130, 35)),
            ("Stolik kawowy", pygame.Rect(350, 390, 170, 90)),
        ],
    },
    "study": {
        "name": "Gabinet",
        "color": (76, 96, 116),
        "bounds": pygame.Rect(80, 40, 640, 720),
        "furniture": [
            ("Biurko", pygame.Rect(500, 100, 170, 90)),
            ("Komputer", pygame.Rect(560, 75, 100, 30)),
            ("Regał", pygame.Rect(100, 520, 220, 110)),
        ],
    },
}


class TopDown:
    def __init__(self):
        self.room_id = "kitchen"
        self.player = Player(380, 380, width=40, height=40)
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 28)

    def enter_room(self, room_id):
        if room_id in ROOMS:
            self.room_id = room_id
            room = ROOMS[room_id]
            self.player.rect.center = room["bounds"].center

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return "side"
        return None

    def update(self):
        keys = pygame.key.get_pressed()
        dx = int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - int(
            keys[pygame.K_a] or keys[pygame.K_LEFT]
        )
        dy = int(keys[pygame.K_s] or keys[pygame.K_DOWN]) - int(
            keys[pygame.K_w] or keys[pygame.K_UP]
        )

        room = ROOMS[self.room_id]
        self.player.move(dx, dy, room["bounds"])

        for _name, furniture_rect in room["furniture"]:
            if self.player.rect.colliderect(furniture_rect):
                self.player.rect.clamp_ip(room["bounds"])
                if dx:
                    if dx > 0:
                        self.player.rect.right = min(
                            self.player.rect.right,
                            furniture_rect.left,
                        )
                    else:
                        self.player.rect.left = max(
                            self.player.rect.left,
                            furniture_rect.right,
                        )
                if dy:
                    if dy > 0:
                        self.player.rect.bottom = min(
                            self.player.rect.bottom,
                            furniture_rect.top,
                        )
                    else:
                        self.player.rect.top = max(
                            self.player.rect.top,
                            furniture_rect.bottom,
                        )

    def draw(self, screen):
        room = ROOMS[self.room_id]

        screen.fill((25, 25, 25))
        pygame.draw.rect(screen, room["color"], room["bounds"])
        pygame.draw.rect(screen, (190, 185, 170), room["bounds"], 20)

        for name, furniture_rect in room["furniture"]:
            pygame.draw.rect(screen, (75, 55, 35), furniture_rect)
            pygame.draw.rect(screen, (220, 190, 130), furniture_rect, 3)

            label = self.small_font.render(name, True, (255, 255, 255))
            label_rect = label.get_rect(center=furniture_rect.center)
            screen.blit(label, label_rect)

        self.player.draw(screen)

        title = self.font.render(room["name"], True, (255, 255, 255))
        screen.blit(title, (35, 32))

        hint = self.small_font.render("ESC - powrot do korytarza", True, (255, 255, 255))
        screen.blit(hint, (35, SCREEN_HEIGHT - 45))
