import math
import types

import pygame

from scenes.side_view import FLOOR_TWO_ROOM_ORDER, ROOM_ORDER
from scenes.top_down import ROOMS


BUTTON_SIZE = (42, 34)


def _draw_floating_e(screen, font, anchor, phase=0):
    """Draw an animated E keycap floating over an available interaction."""
    x, y = anchor
    y += round(math.sin(pygame.time.get_ticks() / 220 + phase) * 5)
    rect = pygame.Rect(0, 0, *BUTTON_SIZE)
    rect.midbottom = (x, y)
    rect.clamp_ip(screen.get_rect())
    pygame.draw.ellipse(screen, (0, 0, 0), (rect.x + 5, rect.bottom - 2, rect.width - 10, 8))
    pygame.draw.rect(screen, (28, 31, 39), rect.move(0, 3), border_radius=9)
    pygame.draw.rect(screen, (255, 222, 105), rect, border_radius=9)
    pygame.draw.rect(screen, (255, 246, 202), rect, 2, border_radius=9)
    label = font.render("E", True, (48, 39, 20))
    screen.blit(label, label.get_rect(center=rect.center))


def _top_interaction(top):
    """Return the most relevant E target in this room."""
    if top.toilet_phase is not None:
        return None
    if top._at_exit():
        return top.exit_door
    if top._near_key() and not top.quest_state["has_key"]:
        return top.key_rect
    if top._can_use_toilet():
        return top.toilet_rect
    if top._near_light_switch():
        return top.light_switch

    if top.room_id == "kitchen":
        kitchen_items = ROOMS["kitchen"]["furniture"]
        fridge = next(rect for name, rect in kitchen_items if name == "Lodowka")
        if top._near_rect(fridge, 40):
            if (top.quest_state.get("hand_item") is None
                    and not top.quest_state.get("meal_delivered")
                    and not top.quest_state.get("meal_ready")
                    and top.microwave_started_at is None):
                return fridge
        if top._near_microwave():
            held = top.quest_state.get("hand_item")
            if held == "dinner_raw" or top.quest_state.get("meal_ready") or top.microwave_started_at is None:
                return top.microwave_rect

    if top.room_id == "my_room":
        for name, rect in top.toys.items():
            if name not in top.quest_state["toys_collected"] and top._near_rect(rect, 30):
                return rect if top.quest_state.get("hand_item") is None else None
        held = top.quest_state.get("hand_item")
        if (held in {"toy_1", "toy_2", "toy_3", "toy_4", "toy_5"}
                and top._near_rect(top.toy_box, 35)
                and not top.quest_state.get("toys_delivered", False)):
            return top.toy_box

    if top.room_id == "study" and top._near_rect(top.office_inspect, 45):
        return top.office_inspect
    if (top.room_id == "living_room"
            and not top.quest_state.get("fuse_box_opened", False)
            and top._near_rect(top.fuse_box_rect, 48)):
        return top.fuse_box_rect
    return None


def _draw_fuse_box(screen, rect, opened):
    """Draw a simple fuse box, showing its empty interior after opening."""
    pygame.draw.rect(screen, (47, 45, 42), rect.inflate(8, 8))
    pygame.draw.rect(screen, (107, 111, 112), rect)
    pygame.draw.rect(screen, (205, 207, 195), rect, 4)
    if opened:
        interior = rect.inflate(-14, -14)
        pygame.draw.rect(screen, (24, 25, 26), interior)
        pygame.draw.rect(screen, (132, 135, 128),
                         pygame.Rect(rect.x + 5, rect.y - 20, rect.width - 10, 18))
        pygame.draw.line(screen, (205, 207, 195),
                         (rect.x + 12, interior.y + 8),
                         (rect.right - 12, interior.y + 8), 2)
    else:
        pygame.draw.line(screen, (76, 78, 76), rect.midtop, rect.midbottom, 2)
        pygame.draw.circle(screen, (235, 204, 100), (rect.right - 10, rect.centery), 3)


def _side_interaction(side):
    """Find hallway actions from the active floor's explicit room-to-door mapping."""
    if side.stair_transition_started is not None:
        return None
    if side._near_light_switch():
        return side.light_switches[side.floor_number]
    if side._nearby_stairs():
        return side.stairs

    order = ROOM_ORDER if side.floor_number == 1 else FLOOR_TWO_ROOM_ORDER
    for index, room_id in enumerate(order):
        door = side.doors[ROOM_ORDER[index]]
        if side.player.rect.colliderect(door.inflate(24, 0)):
            if (side.floor_number == 1 and room_id == "living_room"
                    and not side.quest_state.get("basement_unlocked")):
                return door
            if room_id == "brothers_room":
                return door
            if side.floor_number == 1 and room_id == "study" and not side.study_unlocked:
                return door
            return door
    return None


def apply_interaction_hints_and_basement(side, top, quest_state):
    """Rename the living room to the basement and add interaction indicators."""
    basement = ROOMS["living_room"]
    basement["name"] = "Piwnica"
    basement["color"] = (66, 65, 72)
    basement["furniture"] = [("Skrzynka bezpieczników", pygame.Rect(545, 485, 100, 78))]
    side_labels = __import__("scenes.side_view", fromlist=["ROOM_LABELS"]).ROOM_LABELS
    side_labels["living_room"] = "PIWNICA"
    quest_state.setdefault("fuse_box_opened", False)
    top.fuse_box_rect = basement["furniture"][0][1]

    original_top_event = top.handle_event

    def handle_top_event(self, event):
        if (event.type == pygame.KEYDOWN and event.key == pygame.K_e
                and self.room_id == "living_room"
                and not self.quest_state.get("fuse_box_opened", False)
                and self._near_rect(self.fuse_box_rect, 48)):
            self.quest_state["fuse_box_opened"] = True
            self.quest_state["dialogue"] = "Jest pusta?!?!?"
            self.quest_state["dialogue_until"] = pygame.time.get_ticks() + 5000
            return None
        return original_top_event(event)

    top.handle_event = types.MethodType(handle_top_event, top)
    original_top_draw = top.draw

    def draw_top_with_hints(self, screen):
        original_top_draw(screen)
        if self.room_id == "living_room":
            _draw_fuse_box(screen, self.fuse_box_rect,
                           self.quest_state.get("fuse_box_opened", False))
            # Draw above the box itself so the label is not covered by the lid art.
            label = self.small_font.render("Skrzynka bezpieczników", True, (255, 255, 255))
            screen.blit(label, label.get_rect(midbottom=(self.fuse_box_rect.centerx,
                                                         self.fuse_box_rect.top - 8)))
        target = _top_interaction(self)
        if target is not None:
            _draw_floating_e(screen, self.small_font, (target.centerx, target.top - 8))

    top.draw = types.MethodType(draw_top_with_hints, top)

    original_side_draw = side.draw

    def draw_side_with_hints(self, screen):
        original_side_draw(screen)
        target = _side_interaction(self)
        if target is not None:
            shown = self._screen_rect(target)
            _draw_floating_e(screen, self.small_font, (shown.centerx, shown.top - 8))

    side.draw = types.MethodType(draw_side_with_hints, side)
