import types

import pygame

from scenes.side_view import FLOOR_Y
from settings import SCREEN_WIDTH


def apply_brother_cutscene(side):
    """Draw and move a slow approaching character during the brother-door sequence."""

    quest_state = side.quest_state
    quest_state.setdefault("brother_cutscene_active", False)

    cutscene_rect = pygame.Rect(0, 0, side.player.rect.width * 3, side.player.rect.height * 3)
    cutscene_started = False

    original_handle_event = side.handle_event

    def handle_event_without_stairs(self, event):
        # Block stairs and room interactions while the brother-phone sequence
        # is running, including the first bubbles before *RING RING*.
        if (event.type == pygame.KEYDOWN
                and event.key in (pygame.K_e, pygame.K_a, pygame.K_d,
                                  pygame.K_LEFT, pygame.K_RIGHT)
                and quest_state.get("dialogue_sequence_slow_active", False)):
            return None
        return original_handle_event(event)

    side.handle_event = types.MethodType(handle_event_without_stairs, side)

    original_update = side.update

    def update_cutscene(self):
        nonlocal cutscene_started

        active = quest_state.get("brother_cutscene_active", False)
        if active:
            if getattr(self, "black_man_active", False):
                self.black_man_active = False

            if not cutscene_started:
                size = getattr(getattr(self, "black_man_image", None), "get_size", lambda: cutscene_rect.size)()
                cutscene_rect.size = size
                cutscene_rect.midbottom = (
                    self.camera_x + SCREEN_WIDTH - 35,
                    FLOOR_Y,
                )
                cutscene_started = True

            # Keep the player locked while the full ring-and-phone sequence plays.
            player_before = self.player.rect.copy()
            original_update()
            self.player.rect = player_before
            self._update_camera()

            delta = self.player.rect.centerx - cutscene_rect.centerx
            if abs(delta) > 2:
                direction = 1 if delta > 0 else -1
                self.black_man_facing = direction
                cutscene_rect.x += direction * 1
            cutscene_rect.bottom = FLOOR_Y
            return

        cutscene_started = False
        original_update()

    side.update = types.MethodType(update_cutscene, side)

    original_draw = side.draw

    def draw_cutscene(self, screen):
        original_draw(screen)
        if not quest_state.get("brother_cutscene_active", False):
            return

        enemy_rect = cutscene_rect.move(-self.camera_x, 0)
        image = getattr(self, "black_man_image", None)
        if image is not None:
            facing = getattr(self, "black_man_facing", 1)
            if facing > 0:
                image = pygame.transform.flip(image, True, False)
            screen.blit(image, enemy_rect)
        else:
            pygame.draw.rect(screen, (8, 8, 12), enemy_rect)

    side.draw = types.MethodType(draw_cutscene, side)
