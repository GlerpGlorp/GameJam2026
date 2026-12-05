import math
import types
import pygame

from settings import SCREEN_HEIGHT, SCREEN_WIDTH


def _paint_player_aura(scene, screen, world_offset_x=0):
    """Draw a soft local aura and a long, fading flashlight beam."""
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    overlay.fill((18, 18, 23))
    center = (scene.player.rect.centerx - world_offset_x, scene.player.rect.centery)

    # Keep a little ambient light around the character, even while the phone
    # light is flickering.
    pygame.draw.circle(overlay, (92, 92, 98), center, 68)

    if scene.quest_state.get("flashlight_on", False):
        now = pygame.time.get_ticks()
        epoch = scene.quest_state.get("flashlight_epoch", now)
        flicker = (now - epoch) % 5000 < 130
        if not flicker:
            fx, fy = getattr(scene, "facing", (1, 0))
            angle = math.atan2(fy, fx)
            half_angle = math.radians(38)
            beam_length = math.hypot(SCREEN_WIDTH, SCREEN_HEIGHT)
            old_clip = overlay.get_clip()

            # Top-down rooms are smaller than the screen's diagonal. Clip the
            # beam to the room, so it reaches the walls but never leaks beyond.
            if hasattr(scene, "room_id"):
                from scenes.top_down import ROOMS
                room_bounds = ROOMS[scene.room_id]["bounds"]
                overlay.set_clip(room_bounds.clip(overlay.get_rect()))

            # Painting increasingly bright, nested wedges makes illumination
            # strongest at the player and fade smoothly toward the room edge.
            for radius in range(int(beam_length), 0, -8):
                fade = radius / beam_length
                brightness = max(28, int(255 * (1.0 - 0.88 * fade)))
                left = (center[0] + math.cos(angle - half_angle) * radius,
                        center[1] + math.sin(angle - half_angle) * radius)
                right = (center[0] + math.cos(angle + half_angle) * radius,
                         center[1] + math.sin(angle + half_angle) * radius)
                pygame.draw.polygon(overlay, (brightness,) * 3,
                                    (center, left, right))

            overlay.set_clip(old_clip)

    screen.blit(overlay, (0, 0), special_flags=pygame.BLEND_RGB_MULT)


def _draw_phone(scene, screen, world_offset_x=0):
    """Draw a small gray phone in front of the player when its flashlight is on."""
    if not scene.quest_state.get("flashlight_on", False):
        return

    fx, fy = getattr(scene, "facing", (1, 0))
    length = math.hypot(fx, fy)
    if not length:
        fx, fy, length = 1, 0, 1
    fx, fy = fx / length, fy / length

    player_rect = scene.player.rect
    # Offset past the character's edge in the direction they are facing.
    edge_distance = (abs(fx) * player_rect.width + abs(fy) * player_rect.height) / 2
    center = (round(player_rect.centerx - world_offset_x + fx * (edge_distance + 8)),
              round(player_rect.centery + fy * (edge_distance + 8)))

    phone = pygame.Surface((18, 10), pygame.SRCALPHA)
    pygame.draw.rect(phone, (105, 108, 112), phone.get_rect(), border_radius=2)
    pygame.draw.rect(phone, (175, 178, 181), phone.get_rect(), 1, border_radius=2)
    pygame.draw.line(phone, (220, 220, 215), (4, 3), (14, 3), 1)
    # Turn the phone a quarter turn so its long edge faces the character.
    rotated_phone = pygame.transform.rotate(
        phone, -math.degrees(math.atan2(fy, fx)) + 90
    )
    screen.blit(rotated_phone, rotated_phone.get_rect(center=center))


def _trim_sprite_to_visible_pixels(sprite):
    """Trim a cropped spritesheet tile to its largest visible sprite component."""
    mask = pygame.mask.from_surface(sprite, 1)
    components = mask.connected_components(8)
    if not components:
        return None

    largest_component = max(components, key=lambda component: component.count())
    if largest_component.count() < 8:
        return None

    bounds = largest_component.get_bounding_rects()
    if not bounds:
        return None
    bounds = max(bounds, key=lambda rect: rect.width * rect.height).clip(sprite.get_rect())
    if bounds.width < 2 or bounds.height < 2:
        return None
    return sprite.subsurface(bounds).copy()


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
        for drop in range(56):
            x = inner.x + 4 + ((drop * 31 + index * 23) % max(1, inner.width - 8))
            speed = 4 + (drop % 6)
            phase = drop * 19 + index * 41
            y = inner.y + ((now // speed + phase) % max(1, inner.height))
            length = 8 + (drop % 9)
            pygame.draw.line(screen, (145, 185, 225),
                             (x, y), (x - 4, y + length), 2)
        screen.set_clip(old_clip)

        pygame.draw.rect(screen, (135, 180, 225), rect, 5)
        pygame.draw.line(screen, (135, 180, 225), rect.midtop, rect.midbottom, 4)
        pygame.draw.line(screen, (135, 180, 225), rect.topleft, rect.topright, 4)


def apply_visual_enhancements(side, top):
    """Scale side-view props and apply windows and player aura safely."""

    side.player.rect.size = (82, 124)
    side.player.rect.bottom = 710
    side.player.speed = 7

    side.stairs.size = (250, 190)
    side.stairs.left = 45
    side.stairs.bottom = 710

    for door in side.doors.values():
        center_x = door.centerx
        door.size = (220, 390)
        door.centerx = center_x
        door.bottom = 710

    for switch in side.light_switches.values():
        switch.size = (38, 54)
        switch.topleft = (280, 648)

    side.rain_windows = [
        pygame.Rect(685, 330, 180, 145),
        pygame.Rect(1195, 330, 180, 145),
        pygame.Rect(1705, 330, 180, 145),
    ]

    side._draw_rain_windows = types.MethodType(_rain_windows, side)
    side_darkness = types.MethodType(
        lambda self, screen: _paint_player_aura(self, screen, self.camera_x), side
    )
    # SideView.draw calls _draw_darkness directly; set both names so the aura
    # is used regardless of which darkness hook a scene calls.
    side._draw_darkness = side_darkness
    side._apply_darkness = side_darkness

    # Draw the phone after each scene, including when the room lighting is on.
    original_side_draw = side.draw

    def draw_side_with_phone(self, screen):
        original_side_draw(screen)
        _draw_phone(self, screen, self.camera_x)

    side.draw = types.MethodType(draw_side_with_phone, side)

    top.player.rect.size = (68, 68)
    top.player.speed = 7

    # Remove stray pixels from sprite crops. Invalid/empty crops are discarded;
    # TopDown._draw_furniture then draws the original square placeholder.
    textures = getattr(top, "furniture_textures", {})
    for name, texture in tuple(textures.items()):
        trimmed = _trim_sprite_to_visible_pixels(texture)
        if trimmed is None:
            textures.pop(name, None)
        else:
            textures[name] = trimmed

    for toy in getattr(top, "toys", {}).values():
        toy.width = max(toy.width, 48)
        toy.height = max(toy.height, 42)

    toy_box = getattr(top, "toy_box", None)
    if toy_box is not None:
        toy_box.inflate_ip(22, 18)

    key_rect = getattr(top, "key_rect", None)
    if key_rect is not None:
        key_rect.size = (44, 24)

    office_key = getattr(top, "office_key", None)
    if office_key is not None:
        office_key.size = (44, 24)

    toilet_rect = getattr(top, "toilet_rect", None)
    if toilet_rect is not None:
        toilet_rect.inflate_ip(20, 20)

    family_photo = getattr(top, "family_photo", None)
    if family_photo is not None:
        family_photo.inflate_ip(20, 16)

    microwave_rect = getattr(top, "microwave_rect", None)
    if microwave_rect is not None:
        microwave_rect.inflate_ip(20, 14)

    original_position_objects = top._position_room_objects

    def position_enlarged_room_objects(self):
        original_position_objects()
        self.exit_door.width = 150
        bounds = __import__("scenes.top_down", fromlist=["ROOMS"]).ROOMS[self.room_id]["bounds"]
        self.exit_door.centerx = bounds.centerx
        self.light_switch.size = (36, 52)
        self.light_switch.midbottom = (self.exit_door.right + 20,
                                       self.exit_door.top - 8)

    top._position_room_objects = types.MethodType(position_enlarged_room_objects, top)
    top._draw_darkness = types.MethodType(
        lambda self, screen: _paint_player_aura(self, screen), top
    )

    original_top_draw = top.draw

    def draw_top_with_phone(self, screen):
        original_top_draw(screen)
        _draw_phone(self, screen)

    top.draw = types.MethodType(draw_top_with_phone, top)
    top._position_room_objects()
