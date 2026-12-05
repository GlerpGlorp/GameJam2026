import types

import pygame

from scenes.top_down import ROOMS


TOY_ITEMS = {
    "czerwony klocek": "toy_1",
    "niebieski samochodzik": "toy_2",
    "zielona pilka": "toy_3",
    "zolty miś": "toy_4",
    "fioletowa ksiazka": "toy_5",
}
ITEM_LABELS = {
    "toy_1": "Zabawka",
    "toy_2": "Zabawka",
    "toy_3": "Zabawka",
    "toy_4": "Zabawka",
    "toy_5": "Zabawka",
    "dinner_raw": "Kolacja niegotowa",
    "dinner_cooked": "Kolacja ugotowana",
    "flashlight": "Latarka",
    "key_study": "Klucz",
    "key_basement": "Klucz",
}
TOY_ITEM_VALUES = set(TOY_ITEMS.values())
FOOD_ITEMS = {"dinner_raw", "dinner_cooked"}
KEY_ITEMS = {"key_study", "key_basement"}
BUSY_HAND_ITEMS = TOY_ITEM_VALUES | FOOD_ITEMS | KEY_ITEMS


def _say(state, text):
    state["dialogue"] = text
    state["dialogue_until"] = pygame.time.get_ticks() + 1000


def _draw_hand_slot(screen, font, state):
    slot = pygame.Rect(18, screen.get_height() - 54, 285, 38)
    pygame.draw.rect(screen, (13, 14, 18), slot, border_radius=8)
    pygame.draw.rect(screen, (205, 190, 145), slot, 2, border_radius=8)
    item = state.get("hand_item")
    label = ITEM_LABELS.get(item, "Pusto")
    screen.blit(font.render(f"Ręka: {label}", True, (255, 255, 255)),
                (slot.x + 12, slot.y + 8))


def _draw_padlock(screen, rect):
    center_x, center_y = rect.center
    pygame.draw.arc(screen, (235, 205, 112),
                    pygame.Rect(center_x - 13, center_y - 19, 26, 29), 0, 3.14159, 5)
    body = pygame.Rect(center_x - 17, center_y - 3, 34, 27)
    pygame.draw.rect(screen, (70, 52, 28), body, border_radius=5)
    pygame.draw.rect(screen, (255, 220, 125), body, 3, border_radius=5)
    pygame.draw.circle(screen, (255, 220, 125), (center_x, center_y + 7), 3)
    pygame.draw.line(screen, (255, 220, 125),
                     (center_x, center_y + 9), (center_x, center_y + 15), 2)


def _hide_key_hud_and_sprites(scene, original_draw, screen, is_top):
    state = scene.quest_state
    old_has_key = state.get("has_key", False)
    old_basement_key = state.get("basement_key", False)
    old_draw_world_key = getattr(scene, "_draw_world_key", None)
    old_draw_key_icon = getattr(scene, "_draw_key_icon", None)
    try:
        state["has_key"] = False
        state["basement_key"] = False
        if old_draw_key_icon is not None:
            scene._draw_key_icon = lambda *_args, **_kwargs: None
        if is_top and old_draw_world_key is not None:
            scene._draw_world_key = lambda *_args, **_kwargs: None
        original_draw(screen)
    finally:
        state["has_key"] = old_has_key
        state["basement_key"] = old_basement_key
        if old_draw_key_icon is not None:
            scene._draw_key_icon = old_draw_key_icon
        if is_top and old_draw_world_key is not None:
            scene._draw_world_key = old_draw_world_key


def apply_inventory_and_basement_lock(side, top, quest_state):
    quest_state.setdefault("hand_item", None)
    quest_state.setdefault("toys_deposited", set())
    quest_state.setdefault("basement_unlocked", False)
    quest_state.setdefault("dinner_raw_collected", False)

    fridge = next(rect for name, rect in ROOMS["kitchen"]["furniture"] if name == "Lodowka")
    original_top_event = top.handle_event

    def handle_top_event(self, event):
        if event.type != pygame.KEYDOWN:
            return original_top_event(event)
        state = self.quest_state
        held = state.get("hand_item")

        if event.key == pygame.K_f:
            if held in BUSY_HAND_ITEMS:
                _say(state, "Mam zajęte ręce.")
            elif held == "flashlight":
                state["hand_item"] = None
                state["flashlight_on"] = False
            else:
                state["hand_item"] = "flashlight"
                state["flashlight_on"] = True
            return None

        if event.key != pygame.K_e or self.toilet_phase is not None:
            return original_top_event(event)

        if self._near_key() and not state.get("has_key", False):
            if held is None:
                state["hand_item"] = "key_study"
                state["has_key"] = True
                _say(state, "Podniosłem klucz.")
            else:
                _say(state, "Mam zajęte ręce.")
            return None

        if (self.room_id == "study"
                and (self._near_rect(self.family_photo_rect, 48)
                     or self._near_rect(self.office_inspect, 45))):
            if held is not None:
                _say(state, "Mam zajęte ręce.")
                return None
            if not state.get("family_photo_seen", False):
                state["family_photo_seen"] = True
                state["office_seen"] = True
                state["basement_key"] = True
                state["hand_item"] = "key_basement"
                _say(state, "Znalazłem klucz.")
            else:
                _say(state, "Nie ma nic więcej.")
            return None

        if self.room_id == "kitchen":
            if self._near_rect(fridge, 40):
                if held is not None:
                    _say(state, "Mam zajęte ręce.")
                elif state.get("meal_delivered"):
                    _say(state, "Kolacja już została zabrana.")
                elif state.get("meal_ready") or self.microwave_started_at is not None:
                    _say(state, "Kolacja jest w mikrofalówce.")
                else:
                    state["hand_item"] = "dinner_raw"
                    state["dinner_raw_collected"] = True
                    _say(state, "Wyjąłem kolację.")
                return None

            if self._near_microwave():
                if held == "dinner_raw" and self.microwave_started_at is None:
                    state["hand_item"] = None
                    state["dinner_raw_collected"] = False
                    state["meal_ready"] = False
                    self.microwave_started_at = pygame.time.get_ticks()
                    _say(state, "Włożyłem kolację.")
                elif state.get("meal_ready") and held is None:
                    state["hand_item"] = "dinner_cooked"
                    state["meal_ready"] = False
                    self.microwave_started_at = None
                    _say(state, "Kolacja gotowa.")
                elif held is not None:
                    _say(state, "Mam zajęte ręce.")
                elif self.microwave_started_at is not None:
                    _say(state, "Kolacja się podgrzewa.")
                else:
                    _say(state, "Najpierw wyjmij kolację.")
                return None

        if self.room_id == "my_room":
            for toy_name, toy_rect in self.toys.items():
                if toy_name not in state["toys_collected"] and self._near_rect(toy_rect, 30):
                    if held is not None:
                        _say(state, "Mam zajęte ręce.")
                    else:
                        state["toys_collected"].add(toy_name)
                        state["hand_item"] = TOY_ITEMS[toy_name]
                        _say(state, "Podniosłem zabawkę.")
                    return None

            if self._near_rect(self.toy_box, 35):
                if held in TOY_ITEM_VALUES:
                    toy_name = next(name for name, item in TOY_ITEMS.items() if item == held)
                    state["toys_deposited"].add(toy_name)
                    state["hand_item"] = None
                    if len(state["toys_deposited"]) == len(self.toys):
                        state["toys_delivered"] = True
                        _say(state, "Włożyłem wszystkie zabawki.")
                    else:
                        _say(state, "Odłożyłem zabawkę.")
                elif held is None and len(state["toys_deposited"]) == len(self.toys):
                    return None
                elif held is not None:
                    _say(state, "Mogę włożyć tylko zabawkę.")
                else:
                    _say(state, "Podejdź z zabawką.")
                return None

        return original_top_event(event)

    top.handle_event = types.MethodType(handle_top_event, top)

    original_side_event = side.handle_event

    def handle_side_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_f:
            state = self.quest_state
            held = state.get("hand_item")
            if held in BUSY_HAND_ITEMS:
                _say(state, "Mam zajęte ręce.")
            elif held == "flashlight":
                state["hand_item"] = None
                state["flashlight_on"] = False
            else:
                state["hand_item"] = "flashlight"
                state["flashlight_on"] = True
            return None

        if event.type == pygame.KEYDOWN and event.key == pygame.K_e:
            state = self.quest_state
            room_id = self._nearby_door()
            if room_id == "brothers_room" and state.get("fuse_box_opened"):
                if not state.get("brother_warning_sequence_started", False):
                    state["brother_warning_sequence_started"] = True
                    state["dialogue_sequence"] = [
                        "Talerz jest pusty.Widać że był głodny",
                        "Tylko wejde na sekunde i go ostrzege przed brakiem światła...",
                        "*RING RING*",
                        "o, to rodzice!",
                        "mama: hej, jak się trzymasz?",
                        "dobrze, zrobiłem bratu kolację, ale wysiadły korki",
                        "mama: co? przecież twój brat jest z nami...",
                    ]
                return None

            if self.floor_number == 1 and room_id == "study" and not self.study_unlocked:
                if state.get("hand_item") == "key_study":
                    state["hand_item"] = None
                    state["has_key"] = False
                    self.study_unlocked = True
                    _say(state, "Otworzyłem biuro.")
                else:
                    _say(state, "Biuro jest zamknięte.")
                return None

            if self.floor_number == 1 and room_id == "living_room" and not state.get("basement_unlocked"):
                if state.get("hand_item") == "key_basement":
                    state["hand_item"] = None
                    state["basement_key"] = False
                    state["basement_unlocked"] = True
                    _say(state, "Otworzyłem piwnicę.")
                else:
                    _say(state, "Piwnica jest zamknięta.")
                return None

            if room_id == "brothers_room":
                if state.get("hand_item") == "dinner_cooked":
                    state["hand_item"] = None
                    state["meal_delivered"] = True
                    _say(state, "Zostawiłem kolację.")
                elif state.get("hand_item") in ("dinner_raw", "flashlight"):
                    _say(state, "Brat czeka na kolację.")
                elif state.get("hand_item") in TOY_ITEM_VALUES:
                    _say(state, "Najpierw odłóż zabawkę.")
                elif not state.get("meal_delivered"):
                    _say(state, "Brat śpi.")
                else:
                    _say(state, "Kolacja dostarczona.")
                return None

        return original_side_event(event)

    side.handle_event = types.MethodType(handle_side_event, side)

    original_top_draw = top.draw
    original_side_draw = side.draw

    def draw_top_with_inventory(self, screen):
        _hide_key_hud_and_sprites(self, original_top_draw, screen, is_top=True)
        _draw_hand_slot(screen, self.small_font, self.quest_state)

    def draw_side_with_inventory(self, screen):
        _hide_key_hud_and_sprites(self, original_side_draw, screen, is_top=False)
        _draw_hand_slot(screen, self.small_font, self.quest_state)
        if (self.floor_number == 1 and not self.quest_state.get("basement_unlocked")
                and self._nearby_door() == "living_room"):
            _draw_padlock(screen, self._screen_rect(self.doors["living_room"]))

    top.draw = types.MethodType(draw_top_with_inventory, top)
    side.draw = types.MethodType(draw_side_with_inventory, side)
