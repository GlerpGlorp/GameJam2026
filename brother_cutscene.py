import types

import pygame

from scenes.side_view import FLOOR_Y
from settings import SCREEN_WIDTH


CUTSCENE_DURATION_FALLBACK_MS = 2000


def apply_brother_cutscene(side):
    """Draw and move a slow approaching character during the brother-door sequence."""

    quest_state = side.quest_state
    quest_state.setdefault("brother_cutscene_active", False)
    quest_state.setdefault("brother_cutscene_impact", False)

    cutscene_rect = pygame.Rect(0, 0, side.player.rect.width * 3, side.player.rect.height * 3)
    cutscene_started = False
    cutscene_start_x = 0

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
        nonlocal cutscene_started, cutscene_start_x

        active = quest_state.get("brother_cutscene_active", False)
        impact = quest_state.get("brother_cutscene_impact", False)
        if active or impact:
            if getattr(self, "black_man_active", False):
                self.black_man_active = False

            if not cutscene_started:
                size = getattr(getattr(self, "black_man_image", None), "get_size", lambda: cutscene_rect.size)()
                cutscene_rect.size = size
                cutscene_rect.midbottom = (
                    self.camera_x + SCREEN_WIDTH - 35,
                    FLOOR_Y,
                )
                cutscene_start_x = cutscene_rect.centerx
                cutscene_started = True

            # Keep the player locked while the dinner dialogue is on screen.
            player_before = self.player.rect.copy()
            original_update()
            self.player.rect = player_before
            self._update_camera()

            if impact:
                cutscene_rect.centerx = self.player.rect.centerx
                cutscene_rect.bottom = FLOOR_Y
                cutscene_started = False
                return

            started_at = quest_state.get("brother_cutscene_started_at", pygame.time.get_ticks())
            until = quest_state.get("dialogue_until", 0)
            duration = max(1, until - started_at)
            progress = min(1.0, max(0.0,
                (pygame.time.get_ticks() - started_at) / duration))
            target_x = self.player.rect.centerx
            cutscene_rect.centerx = round(
                cutscene_start_x + (target_x - cutscene_start_x) * progress
            )
            cutscene_rect.bottom = FLOOR_Y
            return

        cutscene_started = False
        original_update()

    side.update = types.MethodType(update_cutscene, side)

    original_draw = side.draw

    def draw_cutscene(self, screen):
        # Hide the roaming enemy during the phone dialogue sequence. The
        # cutscene character appears when the dinner dialogue starts, avoiding
        # an early spawn before the scene.
        hide_roaming_enemy = quest_state.get("dialogue_sequence_slow_active", False)
        black_man_was_active = getattr(self, "black_man_active", False)
        if hide_roaming_enemy:
            self.black_man_active = False
        try:
            original_draw(screen)
        finally:
            if hide_roaming_enemy:
                self.black_man_active = black_man_was_active

        if not (quest_state.get("brother_cutscene_active", False)
                or quest_state.get("brother_cutscene_impact", False)):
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
