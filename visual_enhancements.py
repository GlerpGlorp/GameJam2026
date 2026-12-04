import math
import types
import pygame

from settings import SCREEN_HEIGHT, SCREEN_WIDTH


def _paint_forward_beam(scene, screen, world_offset_x=0):
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    overlay.fill((18, 18, 23))
    center = (scene.player.rect.centerx - world_offset_x, scene.player.rect.centery)
    if scene.quest_state.get("flashlight_on", False):
        now = pygame.time.get_ticks()
        epoch = scene.quest_state.get("flashlight_epoch", now)
        flicker = (now - epoch) % 5000 < 130
        if not flicker:
            fx, fy = getattr(scene, "facing", (1, 0))
            angle = math.atan2(fy, fx)
            beam_length = 300
            half_angle = math.radians(31)
            for radius in range(beam_length, 0, -6):
                fade = radius / beam_length
                brightness = max(24, int(255 * (1.0 - 0.84 * fade)))
                left = (center[0] + math.cos(angle - half_angle) * radius,
                        center[1] + math.sin(angle - half_angle) * radius)
                right = (center[0] + math.cos(angle + half_angle) * radius,
                         center[1] + math.sin(angle + half_angle) * radius)
                pygame.draw.polygon(overlay, (brightness,) * 3, (center, left, right))
        else:
            pygame.draw.circle(overlay, (72, 72, 78), center, 48)
    else:
        pygame.draw.circle(overlay, (75, 75, 82), center, 52)
    screen.blit(overlay, (0, 0), special_flags=pygame.BLEND_RGB_MULT)


def _rain_windows(side, screen):
    now = pygame.time.get_ticks()
    screen_rect = screen.get_rect()
    for index, world_rect in enumerate(side.rain_windows):
        rect = world_rect.move(-side.camera_x, 0)
        if not screen_rect.colliderect(rect):
            continue
        pygame.draw.rect(screen, (12, 24, 66), rect)
        inner = rect.inflate(-10, -10)
        pygame.draw.rect(screen, (35, 57, 112), inner)

        old_clip = screen.get_clip()
        screen.set_clip(inner)
        for drop in range(64):
            x = inner.x + 4 + ((drop * 29 + index * 21) % max(1, inner.width - 8))
            speed = 4 + (drop % 6)
            phase = drop * 17 + index * 43
            y = inner.y + ((now // speed + phase) % max(1, inner.height))
            length = 8 + (drop % 9)
            pygame.draw.line(screen, (145, 185, 225), (x, y), (x - 4, y + length), 2)
        screen.set_clip(old_clip)

        pygame.draw.rect(screen, (135, 180, 225), rect, 5)
        pygame.draw.line(screen, (135, 180, 225), rect.midtop, rect.midbottom, 4)
        pygame.draw.line(screen, (135, 180, 225), rect.topleft, rect.topright, 4)


def apply_visual_enhancements(side, top):
    """Scale the side-view world and route all corridor props through the same layout."""
    # Make the main character clearly larger in the corridor.
    side.player.rect.size = (72, 108)
    side.player.rect.bottom = 710
    side.player.speed = 7

    # Match stair size to the larger character and keep it grounded.
    side.stairs.size = (250, 190)
    side.stairs.left = 45
    side.stairs.bottom = 710

    # Doors occupy roughly half the screen height and remain centered on their room positions.
    for door in side.doors.values():
        center_x = door.centerx
        door.size = (220, 390)
        door.centerx = center_x
        door.bottom = 710

    # Windows sit in the gaps between adjacent doors: 520/1030, 1030/1540, 1540/2050.
    side.rain_windows = [
        pygame.Rect(685, 220, 180, 145),
        pygame.Rect(1195, 220, 180, 145),
        pygame.Rect(1705, 220, 180, 145),
    ]

    side._draw_rain_windows = types.MethodType(_rain_windows, side)
    side._apply_darkness = types.MethodType(
        lambda self, screen: _paint_forward_beam(self, screen, self.camera_x), side
    )

    # Increase room-view player and larger interaction objects.
    top.player.rect.size = (54, 54)
    top.player.speed = 6
    for toy in top.toys.values():
        toy.width = max(toy.width, 48)
        toy.height = max(toy.height, 42)
    top.toy_box.inflate_ip(22, 18)
    top.key_rect.size = (44, 24)
    top.office_key.size = (44, 24)
    top.toilet_rect.inflate_ip(20, 20)
    top.family_photo.inflate_ip(20, 16)
    top.microwave_rect.inflate_ip(20, 14)

    original_position_objects = top._position_room_objects

    def position_enlarged_room_objects(self):
        original_position_objects()
        self.exit_door.width = 150
        bounds = __import__("scenes.top_down", fromlist=["ROOMS"]).ROOMS[self.room_id]["bounds"]
        self.exit_door.centerx = bounds.centerx
        self.light_switch.size = (36, 52)
        self.light_switch.midbottom = (self.exit_door.right + 20, self.exit_door.top - 8)

    top._position_room_objects = types.MethodType(position_enlarged_room_objects, top)
    top._draw_darkness = types.MethodType(lambda self, screen: _paint_forward_beam(self, screen), top)
    top._position_room_objects()
