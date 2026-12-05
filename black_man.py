import math
from pathlib import Path
import types

import pygame

from scenes.side_view import CORRIDOR_TOP, FLOOR_Y, WORLD_WIDTH
from settings import SCREEN_WIDTH


TEXTURE_PATH = Path(__file__).parent / "textures free make no mistakes" / "Black_man.png"
FLASHLIGHT_HALF_ANGLE = math.radians(38)
CATCH_DISTANCE = 54
LEFT_END = 220
RIGHT_END = WORLD_WIDTH - 220


def apply_black_man(side):
    """Spawn and control the pursuit character in the side-view corridor."""
    side.black_man_image = None
    if TEXTURE_PATH.is_file():
        image = pygame.image.load(str(TEXTURE_PATH)).convert_alpha()
        original_size = image.get_size()
        scale = min(82 / max(1, original_size[0]), 124 / max(1, original_size[1]))
        side.black_man_image = pygame.transform.smoothscale(
            image,
            (max(1, round(original_size[0] * scale)),
             max(1, round(original_size[1] * scale))),
        )

    side.black_man_rect = pygame.Rect(0, 0, 82, 124)
    side.black_man_active = False
    side.black_man_caught = False
    side.black_man_was_lit = False
    side.black_man_location = None

    def place_at_end(self, location):
        location = "left" if location == "left" else "right"
        x = LEFT_END if location == "left" else RIGHT_END
        self.black_man_rect.size = self.black_man_image.get_size() if self.black_man_image else (82, 124)
        self.black_man_rect.midbottom = (x, FLOOR_Y)
        self.black_man_location = location

        hallway = pygame.Rect(0, CORRIDOR_TOP, WORLD_WIDTH, FLOOR_Y - CORRIDOR_TOP)
        self.black_man_rect.clamp_ip(hallway)
        self.black_man_rect.bottom = FLOOR_Y

    side.place_black_man_at_end = types.MethodType(place_at_end, side)

    def end_is_visible(self, location):
        x = LEFT_END if location == "left" else RIGHT_END
        visible_left = self.camera_x
        visible_right = self.camera_x + SCREEN_WIDTH
        margin = 40
        return visible_left - margin <= x <= visible_right + margin

    side.black_man_end_is_visible = types.MethodType(end_is_visible, side)

    def activate_black_man(self):
        player_x = self.player.rect.centerx
        if abs(player_x - LEFT_END) >= abs(player_x - RIGHT_END):
            initial_location = "left"
        else:
            initial_location = "right"

        # Do not place him on a corridor end currently visible to the player.
        if self.black_man_end_is_visible(initial_location):
            initial_location = "right" if initial_location == "left" else "left"
        if self.black_man_end_is_visible(initial_location):
            initial_location = "right" if abs(player_x - RIGHT_END) >= abs(player_x - LEFT_END) else "left"

        self.place_black_man_at_end(initial_location)
        self.black_man_active = True
        self.black_man_caught = False
        self.black_man_was_lit = False

    side.activate_black_man = types.MethodType(activate_black_man, side)

    def black_man_is_lit(self):
        if not self.quest_state.get("flashlight_on", False):
            return False
        now = pygame.time.get_ticks()
        epoch = self.quest_state.get("flashlight_epoch", now)
        if (now - epoch) % 5000 < 130:
            return False

        dx = self.black_man_rect.centerx - self.player.rect.centerx
        dy = self.black_man_rect.centery - self.player.rect.centery
        distance = math.hypot(dx, dy)
        if distance == 0:
            return True
        if distance > 520:
            return False

        fx, fy = self.facing
        facing_length = math.hypot(fx, fy)
        if facing_length == 0:
            return False
        dot = (dx * fx + dy * fy) / (distance * facing_length)
        return dot >= math.cos(FLASHLIGHT_HALF_ANGLE)

    def relocate_black_man(self):
        other_location = "right" if self.black_man_location == "left" else "left"

        # If the alternate end is visible, he stays at the current end.
        if self.black_man_end_is_visible(other_location):
            return

        self.place_black_man_at_end(other_location)

    side.black_man_is_lit = types.MethodType(black_man_is_lit, side)
    side.relocate_black_man = types.MethodType(relocate_black_man, side)

    original_update = side.update

    def update_with_black_man(self):
        if self.quest_state.get("black_man_pending", False):
            self.activate_black_man()
            self.quest_state["black_man_pending"] = False
            self.quest_state["black_man_appeared"] = True

        original_update()

        if not self.black_man_active or self.black_man_caught:
            return

        lit = self.black_man_is_lit()
        if lit and not self.black_man_was_lit:
            self.relocate_black_man()
        self.black_man_was_lit = lit

        if abs(self.player.rect.centerx - self.black_man_rect.centerx) <= CATCH_DISTANCE:
            self.black_man_caught = True

    side.update = types.MethodType(update_with_black_man, side)

    original_draw = side.draw

    def draw_with_black_man(self, screen):
        if not self.black_man_active:
            original_draw(screen)
            return

        original_player_draw = self.player.draw

        def draw_player_and_enemy(target):
            enemy_rect = self.black_man_rect.move(-self.camera_x, 0)
            if self.black_man_image is not None:
                target.blit(self.black_man_image, enemy_rect)
            else:
                pygame.draw.rect(target, (8, 8, 12), enemy_rect)
            original_player_draw(target)

        self.player.draw = draw_player_and_enemy
        try:
            original_draw(screen)
        finally:
            self.player.draw = original_player_draw

    side.draw = types.MethodType(draw_with_black_man, side)
