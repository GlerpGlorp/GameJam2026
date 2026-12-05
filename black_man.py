import math
from pathlib import Path
import types

import pygame

from scenes.side_view import CORRIDOR_TOP, FLOOR_Y, WORLD_WIDTH
from settings import SCREEN_WIDTH


TEXTURE_PATH = Path(__file__).parent / "textures free make no mistakes" / "Black_man.png"
FLASHLIGHT_HALF_ANGLE = math.radians(38)
CATCH_DISTANCE = 54
SPAWN_DISTANCE = 320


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

    def place_near_player(self, preferred_location=None):
        # Keep him inside the camera view: placing him at a distant corridor end
        # made the encounter active but invisible for most of the game.
        view_left = max(40, self.camera_x + 40)
        view_right = min(WORLD_WIDTH - 40, self.camera_x + SCREEN_WIDTH - 40)
        player_x = self.player.rect.centerx

        if preferred_location == "left":
            direction = -1
        elif preferred_location == "right":
            direction = 1
        else:
            # Initially appear behind the direction the player is facing.
            direction = -1 if self.facing[0] >= 0 else 1

        x = player_x + direction * SPAWN_DISTANCE
        if x < view_left or x > view_right:
            direction *= -1
            x = player_x + direction * SPAWN_DISTANCE
        x = max(view_left, min(view_right, x))

        self.black_man_rect.size = (
            self.black_man_image.get_size() if self.black_man_image else (82, 124)
        )
        self.black_man_rect.midbottom = (round(x), FLOOR_Y)
        hallway = pygame.Rect(0, CORRIDOR_TOP, WORLD_WIDTH, FLOOR_Y - CORRIDOR_TOP)
        self.black_man_rect.clamp_ip(hallway)
        self.black_man_rect.bottom = FLOOR_Y
        self.black_man_location = "left" if x < player_x else "right"

    side.place_black_man_near_player = types.MethodType(place_near_player, side)

    def activate_black_man(self):
        self.place_black_man_near_player()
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
        # He may teleport when caught in the flashlight beam, but remains in the
        # visible corridor instead of vanishing at an off-screen endpoint.
        other_location = "right" if self.black_man_location == "left" else "left"
        self.place_black_man_near_player(other_location)

    side.black_man_is_lit = types.MethodType(black_man_is_lit, side)
    side.relocate_black_man = types.MethodType(relocate_black_man, side)

    def draw_black_man(self, screen):
        if not self.black_man_active or self.black_man_caught:
            return
        enemy_rect = self.black_man_rect.move(-self.camera_x, 0)
        if self.black_man_image is not None:
            screen.blit(self.black_man_image, enemy_rect)
        else:
            pygame.draw.rect(screen, (8, 8, 12), enemy_rect)

    side._draw_black_man = types.MethodType(draw_black_man, side)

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
            self.quest_state["black_man_caught"] = True

    side.update = types.MethodType(update_with_black_man, side)
