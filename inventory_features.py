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
    "toy_1": "Zabawka 1",
    "toy_2": "Zabawka 2",
    "toy_3": "Zabawka 3",
    "toy_4": "Zabawka 4",
    "toy_5": "Zabawka 5",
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
    state["dialogue_until"] = pygame.time.get_ticks() + 5000


def _draw_hand_slot(screen, font, state):
    slot = pygame.Rect(18, screen.get_height() - 54, 285, 38)
    pygame.draw.rect(screen, (13, 14, 18), slot, border_radius=8)
    pygame.draw.rect(screen, (205, 190, 145), slot, 2, border_radius=8)
    item = state.get("hand_item")
    label = ITEM_LABELS.get(item, "Pusto")
    screen.blit(font.render(f"Ręka: {label}", True, (255, 255, 255)),
                (slot.x + 12, slot.y + 8))


def _draw_padlock(screen, rect):
    """Draw a clear padlock on a locked basement door."""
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
    """Hide legacy key icons/text while retaining actual key inventory state."""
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
    """Add key pickup/use, one-item hand slot, meal steps, and toy deposits."""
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
                _say(state, "Mam zajęte ręce. Najpierw odłóż trzymany przedmiot.")
            elif held == "flashlight":
                state["hand_item"] = None
                state["flashlight_on"] = False
            else:
                state["hand_item"] = "flashlight"
                state["flashlight_on"] = True
            return None

        if event.key != pygame.K_e or self.toilet_phase is not None:
            return original_top_event(event)

        # Pick up the bathroom key into the sole hand slot; it disappears from the room.
        if self._near_key() and not state.get("has_key", False):
            if held is None:
                state["hand_item"] = "key_study"
                state["has_key"] = True
                _say(state, "Podniosłem klucz do biura.")
            else:
                _say(state, "Mam zajęte ręce. Nie mogę teraz podnieść klucza.")
            return None

        # The key to the basement is found behind the family photo and also takes a hand slot.
        if (self.room_id == "study"
                and (self._near_rect(self.family_photo_rect, 48)
                     or self._near_rect(self.office_inspect, 45))):
            if held is not None:
                _say(state, "Mam zajęte ręce. Najpierw odłóż trzymany przedmiot.")
                return None
            if not state.get("family_photo_seen", False):
                state["family_photo_seen"] = True
                state["office_seen"] = True
                state["basement_key"] = True
                state["hand_item"] = "key_basement"
                _say(state, "Za zdjęciem znalazłem klucz do piwnicy.")
            else:
                _say(state, "Za zdjęciem nie ma już nic więcej.")
            return None

        if self.room_id == "kitchen":
            if self._near_rect(fridge, 40):
                if held is not None:
                    _say(state, "Mam już coś w ręce. Nie mogę wyjąć kolacji z lodówki.")
                elif state.get("meal_delivered"):
                    _say(state, "Kolacja została już zaniesiona bratu.")
                elif state.get("meal_ready") or self.microwave_started_at is not None:
                    _say(state, "Kolacja jest już w mikrofalówce.")
                else:
                    state["hand_item"] = "dinner_raw"
                    state["dinner_raw_collected"] = True
                    _say(state, "Wyjąłem niegotową kolację z lodówki.")
                return None

            if self._near_microwave():
                if held == "dinner_raw" and self.microwave_started_at is None:
                    state["hand_item"] = None
                    state["dinner_raw_collected"] = False
                    state["meal_ready"] = False
                    self.microwave_started_at = pygame.time.get_ticks()
                    _say(state, "Włożyłem kolację do mikrofalówki. Poczekaj, aż się podgrzeje.")
                elif state.get("meal_ready") and held is None:
                    state["hand_item"] = "dinner_cooked"
                    state["meal_ready"] = False
                    self.microwave_started_at = None
                    _say(state, "Kolacja jest gotowa. Wyjąłem ją z mikrofalówki.")
                elif held is not None:
                    _say(state, "Mam zajęte ręce. Nie mogę teraz obsłużyć mikrofalówki.")
                elif self.microwave_started_at is not None:
                    _say(state, "Kolacja jeszcze się podgrzewa.")
                else:
                    _say(state, "Najpierw wyjmij kolację z lodówki.")
                return None

        if self.room_id == "my_room":
            for toy_name, toy_rect in self.toys.items():
                if toy_name not in state["toys_collected"] and self._near_rect(toy_rect, 30):
                    if held is not None:
                        _say(state, "Mam już coś w ręce. Najpierw odłóż ten przedmiot.")
                    else:
                        state["toys_collected"].add(toy_name)
                        state["hand_item"] = TOY_ITEMS[toy_name]
                        _say(state, f"Podniosłem {ITEM_LABELS[TOY_ITEMS[toy_name]].lower()}.")
                    return None

            if self._near_rect(self.toy_box, 35):
                if held in TOY_ITEM_VALUES:
                    toy_name = next(name for name, item in TOY_ITEMS.items() if item == held)
                    state["toys_deposited"].add(toy_name)
                    state["hand_item"] = None
                    if len(state["toys_deposited"]) == len(self.toys):
                        state["toys_delivered"] = True
                        _say(state, "Włożyłem wszystkie zabawki do pudełka!")
                    else:
                        _say(state, "Odłożyłem zabawkę do pudełka.")
                elif held is None and len(state["toys_deposited"]) == len(self.toys):
                    return None
                elif held is not None:
                    _say(state, "Do pudełka mogę włożyć tylko zabawkę.")
                else:
                    _say(state, "Podejdź z zabawką, żeby włożyć ją do pudełka.")
                return None

        return original_top_event(event)

    top.handle_event = types.MethodType(handle_top_event, top)

    original_side_event = side.handle_event

    def handle_side_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_f:
            state = self.quest_state
            held = state.get("hand_item")
            if held in BUSY_HAND_ITEMS:
                _say(state, "Mam zajęte ręce. Najpierw odłóż trzymany przedmiot.")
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
            if self.floor_number == 1 and room_id == "study" and not self.study_unlocked:
                if state.get("hand_item") == "key_study":
                    state["hand_item"] = None
                    state["has_key"] = False
                    self.study_unlocked = True
                    _say(state, "Użyłem klucza i otworzyłem biuro. Naciśnij E ponownie, żeby wejść.")
                else:
                    _say(state, "Biuro ojca jest zamknięte. Potrzebuję klucza.")
                return None

            if self.floor_number == 1 and room_id == "living_room" and not state.get("basement_unlocked"):
                if state.get("hand_item") == "key_basement":
                    state["hand_item"] = None
                    state["basement_key"] = False
                    state["basement_unlocked"] = True
                    _say(state, "Użyłem klucza i otworzyłem kłódkę do piwnicy.")
                else:
                    _say(state, "Piwnica jest zamknięta na kłódkę. Potrzebuję klucza.")
                return None

            if room_id == "brothers_room":
                if state.get("hand_item") == "dinner_cooked":
                    state["hand_item"] = None
                    state["meal_delivered"] = True
                    _say(state, "Zostawiłem ugotowaną kolację pod drzwiami brata.")
                elif state.get("hand_item") in ("dinner_raw", "flashlight"):
                    _say(state, "Brat czeka na ugotowaną kolację.")
                elif state.get("hand_item") in TOY_ITEM_VALUES:
                    _say(state, "Mam zabawkę w ręce. Najpierw odłóż ją do pudełka.")
                elif not state.get("meal_delivered"):
                    _say(state, "Nie mam ugotowanej kolacji. Brat śpi.")
                else:
                    _say(state, "Kolacja została już dostarczona.")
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
