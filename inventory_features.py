import types

import pygame

from scenes.side_view import FLOOR_TWO_ROOM_ORDER, ROOM_ORDER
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
}


def _say(state, text):
    state["dialogue"] = text
    state["dialogue_until"] = pygame.time.get_ticks() + 5000


def _draw_hand_slot(screen, font, state):
    slot = pygame.Rect(18, screen.get_height() - 78, 285, 58)
    pygame.draw.rect(screen, (13, 14, 18), slot, border_radius=8)
    pygame.draw.rect(screen, (205, 190, 145), slot, 2, border_radius=8)
    item = state.get("hand_item")
    label = ITEM_LABELS.get(item, "Pusto")
    rendered = font.render(f"Ręka: {label}", True, (255, 255, 255))
    screen.blit(rendered, (slot.x + 12, slot.y + 8))
    pocket = "Latarka: w ręce" if item == "flashlight" else "F: latarka z kieszeni"
    screen.blit(font.render(pocket, True, (205, 205, 205)), (slot.x + 12, slot.y + 31))


def _draw_padlock(screen, rect):
    """Draw a clear padlock on a locked basement door."""
    center_x = rect.centerx
    center_y = rect.centery
    pygame.draw.arc(screen, (235, 205, 112),
                    pygame.Rect(center_x - 13, center_y - 19, 26, 29), 0, 3.14159, 5)
    body = pygame.Rect(center_x - 17, center_y - 3, 34, 27)
    pygame.draw.rect(screen, (70, 52, 28), body, border_radius=5)
    pygame.draw.rect(screen, (255, 220, 125), body, 3, border_radius=5)
    pygame.draw.circle(screen, (255, 220, 125), (center_x, center_y + 7), 3)
    pygame.draw.line(screen, (255, 220, 125),
                     (center_x, center_y + 9), (center_x, center_y + 15), 2)


def apply_inventory_and_basement_lock(side, top, quest_state):
    """Add a one-item hand slot, staged meal cooking, toy deposits and basement lock."""
    quest_state.setdefault("hand_item", None)
    quest_state.setdefault("toys_deposited", set())
    quest_state.setdefault("basement_unlocked", False)
    quest_state.setdefault("dinner_raw_collected", False)

    fridge = next(rect for name, rect in ROOMS["kitchen"]["furniture"] if name == "Lodowka")
    microwave = top.microwave_rect

    original_top_event = top.handle_event

    def handle_top_event(self, event):
        if event.type != pygame.KEYDOWN:
            return original_top_event(event)
        state = self.quest_state
        if event.key == pygame.K_f:
            held = state.get("hand_item")
            if held in TOY_ITEMS.values() or held in ("dinner_raw", "dinner_cooked"):
                _say(state, "Mam zajęte ręce. Najpierw odłóż to, co trzymam.")
                return None
            if held == "flashlight":
                state["hand_item"] = None
                state["flashlight_on"] = False
            else:
                state["hand_item"] = "flashlight"
                state["flashlight_on"] = True
            return None

        if event.key != pygame.K_e or self.toilet_phase is not None:
            return original_top_event(event)

        if self.room_id == "kitchen":
            if self._near_rect(fridge, 40):
                if state.get("hand_item") is not None:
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
                held = state.get("hand_item")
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
                if (toy_name not in state["toys_collected"]
                        and self._near_rect(toy_rect, 30)):
                    if state.get("hand_item") is not None:
                        _say(state, "Mam już coś w ręce. Najpierw odłóż ten przedmiot.")
                    else:
                        state["toys_collected"].add(toy_name)
                        state["hand_item"] = TOY_ITEMS[toy_name]
                        _say(state, f"Podniosłem {ITEM_LABELS[TOY_ITEMS[toy_name]].lower()}.")
                    return None

            if self._near_rect(self.toy_box, 35):
                held = state.get("hand_item")
                if held in TOY_ITEMS.values():
                    toy_name = next(name for name, item in TOY_ITEMS.items() if item == held)
                    state["toys_deposited"].add(toy_name)
                    state["hand_item"] = None
                    if len(state["toys_deposited"]) == len(self.toys):
                        state["toys_delivered"] = True
                        _say(state, "Włożyłem wszystkie zabawki do pudełka!")
                    else:
                        _say(state, "Odłożyłem zabawkę do pudełka.")
                elif held is None and len(state["toys_deposited"]) == len(self.toys):
                    # Nothing left to do; this also suppresses the obsolete interaction.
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
            if held in TOY_ITEMS.values() or held in ("dinner_raw", "dinner_cooked"):
                _say(state, "Mam zajęte ręce. Najpierw odłóż zabawkę lub kolację.")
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
            if self.floor_number == 1 and room_id == "living_room" and not state.get("basement_unlocked"):
                if not state.get("basement_key"):
                    _say(state, "Piwnica jest zamknięta na kłódkę. Potrzebuję klucza.")
                else:
                    state["basement_unlocked"] = True
                    _say(state, "Otworzyłem kłódkę do piwnicy.")
                return None

            if room_id == "brothers_room":
                if state.get("hand_item") == "dinner_cooked":
                    state["hand_item"] = None
                    state["meal_delivered"] = True
                    _say(state, "Zostawiłem ugotowaną kolację pod drzwiami brata.")
                elif state.get("hand_item") in ("dinner_raw", "flashlight"):
                    _say(state, "Brat czeka na ugotowaną kolację.")
                elif state.get("hand_item") in TOY_ITEMS.values():
                    _say(state, "Mam zabawkę w ręce. Najpierw odłóż ją do pudełka.")
                elif not state.get("meal_delivered"):
                    _say(state, "Nie mam ugotowanej kolacji. Brat śpi.")
                else:
                    _say(state, "Kolacja została już dostarczona.")
                return None

        return original_side_event(event)

    side.handle_event = types.MethodType(handle_side_event, side)

    original_top_draw = top.draw

    def draw_top_with_hand_slot(self, screen):
        original_top_draw(screen)
        _draw_hand_slot(screen, self.small_font, self.quest_state)

    top.draw = types.MethodType(draw_top_with_hand_slot, top)

    original_side_draw = side.draw

    def draw_side_with_hand_slot(self, screen):
        original_side_draw(screen)
        _draw_hand_slot(screen, self.small_font, self.quest_state)
        if (self.floor_number == 1 and not self.quest_state.get("basement_unlocked")
                and self._nearby_door() == "living_room"):
            _draw_padlock(screen, self._screen_rect(self.doors["living_room"]))

    side.draw = types.MethodType(draw_side_with_hand_slot, side)
