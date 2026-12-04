import math
import types
import pygame

from settings import SCREEN_HEIGHT, SCREEN_WIDTH


def _paint_forward_beam(scene, screen, world_offset_x=0):
    """Apply a soft, directional flashlight beam over the darkened scene."""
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
            # Nested wedge shapes produce a soft fade instead of a hard beam edge.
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
        # Slightly larger ambient visibility circle when the flashlight is off.
        pygame.draw.circle(overlay, (75, 75, 82), center, 52)
    screen.blit(overlay, (0, 0), special_flags=pygame.BLEND_RGB_MULT)


def _rain_windows(side, screen):
    """Draw crisp corridor windows and rain, clipped so drops stay inside the glass."""
    now = pygame.time.get_ticks()
    screen_rect = screen.get_rect()
    for index, world_rect in enumerate(side.rain_windows):
        rect = world_rect.move(-side.camera_x, 0)
        if not screen_rect.colliderect(rect):
            continue
        pygame.draw.rect(screen, (12, 24, 66), rect)
        inner = rect.inflate(-10, -10)
        pygame.draw.rect(screen, (35, 57, 112), inner)
        # Subtle reflections in the dark-blue glass.
        for band in range(4):
            y = inner.y + 9 + band * max(1, inner.height // 5)
            pygame.draw.line(screen, (43, 68, 128), (inner.x + 4, y), (inner.right - 4, y), 1)

        old_clip = screen.get_clip()
        screen.set_clip(inner)
        # Dense, multi-length rain streaks with deterministic motion.
        for drop in range(48):
            x = inner.x + 4 + ((drop * 37 + index * 19) % max(1, inner.width - 8))
            speed = 5 + (drop % 5)
            phase = drop * 23 + index * 47
            y = inner.y + ((now // speed + phase) % max(1, inner.height))
            length = 7 + (drop % 8)
            color = (105 + drop % 50, 150 + drop % 55, 205 + drop % 45)
            pygame.draw.line(screen, color, (x, y), (x - 3, y + length), 2)
        screen.set_clip(old_clip)
        pygame.draw.rect(screen, (135, 180, 225), rect, 5)
        pygame.draw.line(screen, (135, 180, 225), rect.midtop, rect.midbottom, 4)
        pygame.draw.line(screen, (135, 180, 225), rect.topleft, rect.topright, 4)


def apply_visual_enhancements(side, top):
    """Enlarge hallway/room props and improve rain and lighting visuals."""
    # The corridor doors are now tall, prominent entrances (about half the screen).
    side.player.rect.size = (60, 90)
    side.player.rect.bottom = side.FLOOR_Y if hasattr(side, "FLOOR_Y") else 710
    side.player.speed = 6
    side.stairs.width = 250
    side.stairs.height = 190
    side.stairs.bottom = 710
    for door in side.doors.values():
        center_x = door.centerx
        door.width = 220
        door.height = 390
        door.centerx = center_x
        door.bottom = 710
    for floor, switch in side.light_switches.items():
        switch.size = (38, 54)
        switch.topleft = (280, 710 - 62)
    # Windows are placed just above the enlarged doors, at a consistent corridor height.
    side.rain_windows = [pygame.Rect(x, 178, 180, 112) for x in (300, 790, 1280, 1770, 2260)]

    side._draw_rain_windows = types.MethodType(_rain_windows, side)
    side._apply_darkness = types.MethodType(
        lambda self, screen: _paint_forward_beam(self, screen, self.camera_x), side
    )

    # Enlarge the player and room exits/interactables without moving room boundaries.
    top.player.rect.size = (54, 54)
    top.player.speed = 6
    for item in (top.toys.values()):
        item.width = max(item.width, 48)
        item.height = max(item.height, 42)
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
        self.exit_door.centerx = __import__("scenes.top_down", fromlist=["ROOMS"]).ROOMS[self.room_id]["bounds"].centerx
        self.light_switch.size = (36, 52)
        self.light_switch.midbottom = (self.exit_door.right + 20, self.exit_door.top - 8)

    top._position_room_objects = types.MethodType(position_enlarged_room_objects, top)
    top._draw_darkness = types.MethodType(lambda self, screen: _paint_forward_beam(self, screen), top)
    top._position_room_objects()
