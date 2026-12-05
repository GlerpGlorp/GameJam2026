import math
from pathlib import Path
import types

import pygame

from scenes.top_down import ROOMS, WALL_THICKNESS
from settings import SCREEN_HEIGHT, SCREEN_WIDTH


TEXTURE_PATH = Path(__file__).parent / "textures free make no mistakes" / "Black_man.png"
FLASHLIGHT_HALF_ANGLE = math.radians(38)
TELEPORT_DISTANCE = 190
MIN_CHASE_DISTANCE = 48


def apply_black_man(top):
    """Add the basement-triggered pursuer to the top-down kitchen scene."""
    top.black_man_image = None
    if TEXTURE_PATH.is_file():
        image = pygame.image.load(str(TEXTURE_PATH)).convert_alpha()
        image_size = image.get_size()
        scale = min(76 / max(1, image_size[0]), 122 / max(1, image_size[1]))
        top.black_man_image = pygame.transform.smoothscale(
            image, (max(1, round(image_size[0] * scale)),
                    max(1, round(image_size[1] * scale)))
        )

    top.black_man_rect = pygame.Rect(0, 0, 48, 80)
    top.black_man_active = False

    original_enter_room = top.enter_room

    def enter_room_with_black_man(self, room_id):
        original_enter_room(room_id)
        state = self.quest_state
        if (room_id == "kitchen" and state.get("black_man_pending", False)
                and not state.get("black_man_appeared", False)):
            state["black_man_pending"] = False
            state["black_man_appeared"] = True
            self.black_man_active = True
            self.black_man_rect.size = self.black_man_image.get_size() if self.black_man_image else (48, 80)
            self.black_man_rect.midbottom = (self.exit_door.centerx, self.exit_door.top - 6)
        elif room_id == "kitchen" and state.get("black_man_appeared", False):
            self.black_man_active = True

    top.enter_room = types.MethodType(enter_room_with_black_man, top)

    def _black_man_is_lit(self):
        if not self.quest_state.get("flashlight_on", False):
            return False
        now = pygame.time.get_ticks()
        epoch = self.quest_state.get("flashlight_epoch", now)
        if (now - epoch) % 5000 < 130:
            return False

        dx = self.black_man_rect.centerx - self.player.rect.centerx
        dy = self.black_man_rect.centery - self.player.rect.centery
        distance = math.hypot(dx, dy)
        if distance == 0 or distance > math.hypot(SCREEN_WIDTH, SCREEN_HEIGHT):
            return False
        fx, fy = self.facing
        facing_length = math.hypot(fx, fy)
        if not facing_length:
            return False
        dot = (dx * fx + dy * fy) / (distance * facing_length)
        return dot >= math.cos(FLASHLIGHT_HALF_ANGLE)

    def _black_man_teleport(self):
        player_x, player_y = self.player.rect.center
        away_x = self.black_man_rect.centerx - player_x
        away_y = self.black_man_rect.centery - player_y
        if away_x == 0 and away_y == 0:
            away_x, away_y = -self.facing[0], -self.facing[1]
        base_angle = math.atan2(away_y, away_x)
        bounds = ROOMS[self.room_id]["bounds"].inflate(-WALL_THICKNESS * 2, -WALL_THICKNESS * 2)
        obstacles = [rect for _name, rect in ROOMS[self.room_id]["furniture"]]
        # Prefer the far side of the player, trying nearby angles if a wall or
        # piece of furniture blocks the ideal landing spot.
        for angle_offset in (0, -0.55, 0.55, -1.05, 1.05, -1.57, 1.57, math.pi):
            angle = base_angle + angle_offset
            candidate = self.black_man_rect.copy()
            candidate.center = (
                round(player_x + math.cos(angle) * TELEPORT_DISTANCE),
                round(player_y + math.sin(angle) * TELEPORT_DISTANCE),
            )
            if bounds.contains(candidate) and not any(candidate.colliderect(rect) for rect in obstacles):
                self.black_man_rect = candidate
                return

    def _move_black_man(self, amount, axis, bounds, obstacles):
        direction = 1 if amount > 0 else -1
        for _ in range(abs(amount)):
            if axis == "x":
                self.black_man_rect.x += direction
            else:
                self.black_man_rect.y += direction
            self.black_man_rect.clamp_ip(bounds)
            if any(self.black_man_rect.colliderect(rect) for rect in obstacles):
                if axis == "x":
                    self.black_man_rect.x -= direction
                else:
                    self.black_man_rect.y -= direction
                break

    original_update = top.update

    def update_with_black_man(self):
        original_update()
        if not self.black_man_active or self.room_id != "kitchen":
            return
        if self._black_man_is_lit():
            self._black_man_teleport()
            return

        dx = self.player.rect.centerx - self.black_man_rect.centerx
        dy = self.player.rect.centery - self.black_man_rect.centery
        distance = math.hypot(dx, dy)
        if distance <= MIN_CHASE_DISTANCE or distance == 0:
            return
        speed = self.player.speed
        move_x = round(dx / distance * speed)
        move_y = round(dy / distance * speed)
        room = ROOMS[self.room_id]
        walkable = room["bounds"].inflate(-WALL_THICKNESS * 2, -WALL_THICKNESS * 2)
        obstacles = [rect for _name, rect in room["furniture"]]
        self._move_black_man(move_x, "x", walkable, obstacles)
        self._move_black_man(move_y, "y", walkable, obstacles)

    top.update = types.MethodType(update_with_black_man, top)

    original_draw = top.draw

    def draw_with_black_man(self, screen):
        if not self.black_man_active or self.room_id != "kitchen":
            original_draw(screen)
            return

        original_player_draw = self.player.draw

        def draw_player_and_black_man(target):
            if self.black_man_image is not None:
                target.blit(self.black_man_image, self.black_man_rect)
            else:
                pygame.draw.rect(target, (8, 8, 12), self.black_man_rect)
            original_player_draw(target)

        self.player.draw = draw_player_and_black_man
        try:
            original_draw(screen)
        finally:
            self.player.draw = original_player_draw

    top.draw = types.MethodType(draw_with_black_man, top)
