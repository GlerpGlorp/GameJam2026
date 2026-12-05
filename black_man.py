import math
from pathlib import Path
import types

import pygame

from scenes.side_view import CORRIDOR_TOP, FLOOR_Y, WORLD_WIDTH


TEXTURE_PATH = Path(__file__).parent / "textures free make no mistakes" / "Black_man.png"
FLASHLIGHT_HALF_ANGLE = math.radians(38)
TELEPORT_OFFSET = 420
CATCH_DISTANCE = 54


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

    def activate_black_man(self):
        if self.floor_number == 1:
            x = self.doors["living_room"].centerx
        else:
            x = self.player.rect.centerx
        self.black_man_rect.size = self.black_man_image.get_size() if self.black_man_image else (82, 124)
        self.black_man_rect.midbottom = (x, FLOOR_Y)
        hallway = pygame.Rect(0, CORRIDOR_TOP, WORLD_WIDTH, FLOOR_Y - CORRIDOR_TOP)
        self.black_man_rect.clamp_ip(hallway)
        self.black_man_rect.bottom = FLOOR_Y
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
        distance = abs(dx)
        if distance == 0 or distance > 520:
            return False
        return dx * self.facing[0] > 0

    def teleport_black_man(self):
        player_x = self.player.rect.centerx
        target_x = player_x - TELEPORT_OFFSET if self.black_man_rect.centerx >= player_x else player_x + TELEPORT_OFFSET
        hallway = pygame.Rect(0, CORRIDOR_TOP, WORLD_WIDTH, FLOOR_Y - CORRIDOR_TOP)
        target_x = max(hallway.left + self.black_man_rect.width // 2,
                       min(hallway.right - self.black_man_rect.width // 2, target_x))
        self.black_man_rect.centerx = target_x
        self.black_man_rect.bottom = FLOOR_Y

    side.black_man_is_lit = types.MethodType(black_man_is_lit, side)
    side.teleport_black_man = types.MethodType(teleport_black_man, side)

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
            self.teleport_black_man()
        self.black_man_was_lit = lit

        distance = self.player.rect.centerx - self.black_man_rect.centerx
        if abs(distance) <= CATCH_DISTANCE:
            self.black_man_caught = True
            return

        direction = 1 if distance > 0 else -1
        self.black_man_rect.x += direction * self.player.speed
        hallway = pygame.Rect(0, CORRIDOR_TOP, WORLD_WIDTH, FLOOR_Y - CORRIDOR_TOP)
        self.black_man_rect.clamp_ip(hallway)
        self.black_man_rect.bottom = FLOOR_Y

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
