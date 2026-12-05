import types

import pygame


DEFAULT_DIALOGUE_DURATION_MS = 1000
MOTHER_DIALOGUE_DURATION_MS = 5000
RING_SEQUENCE_DIALOGUE_DURATION_MS = 2000
MOTHER_DIALOGUE_PREFIX = "Mama:"
RING_DIALOGUE_MARKER = "*RING RING*"
BROTHER_DINNER_DIALOGUE = "dobrze, zrobiłem bratu kolację, ale wysiadły korki"


class DialogueManager:
    """Queue scene dialogue and pause movement for opening and phone dialogues."""

    def __init__(self, quest_state, scenes):
        self.quest_state = quest_state
        self.pending = quest_state.setdefault("dialogue_queue", [])
        self.active_text = ""
        self.active_until = 0
        self.font = pygame.font.Font(None, 34)
        self.padding = 18

        for scene in scenes:
            self._wrap_message_producer(scene, "handle_event")
            self._wrap_message_producer(scene, "update")

    @property
    def is_blocking(self):
        """Pause movement during the opening speech and the complete phone sequence."""
        now = pygame.time.get_ticks()
        opening_speech = self.active_text.startswith(MOTHER_DIALOGUE_PREFIX)
        phone_sequence = self.quest_state.get("dialogue_sequence_slow_active", False)
        return (opening_speech or phone_sequence) and now < self.active_until

    def enqueue(self, text):
        """Add a dialogue message to the global queue."""
        if text:
            self.pending.append(text)

    def _wrap_message_producer(self, scene, method_name):
        original = getattr(scene, method_name)

        def wrapped(_scene, *args, **kwargs):
            if method_name == "handle_event" and args:
                event = args[0]
                if (event.type == pygame.KEYDOWN and event.key == pygame.K_f
                        and self.quest_state.get("phone_locked", False)):
                    return None

            previous_text = self.quest_state.get("dialogue", "")
            previous_until = self.quest_state.get("dialogue_until", 0)
            player_rect = getattr(getattr(scene, "player", None), "rect", None)
            position_before_update = player_rect.copy() if method_name == "update" and player_rect else None
            was_dialogue_blocking = method_name == "update" and self.is_blocking

            result = original(*args, **kwargs)

            # Keep the player still for the full duration of blocking dialogue.
            if was_dialogue_blocking and position_before_update is not None:
                scene.player.rect = position_before_update
                update_camera = getattr(scene, "_update_camera", None)
                if update_camera is not None:
                    update_camera()

            new_text = self.quest_state.get("dialogue", "")
            new_until = self.quest_state.get("dialogue_until", 0)
            if new_text and (new_text != previous_text or new_until != previous_until):
                self.quest_state["dialogue"] = ""
                self.quest_state["dialogue_until"] = 0
                self.enqueue(new_text)
            return result

        setattr(scene, method_name, types.MethodType(wrapped, scene))

    def _show_and_lock_phone(self):
        """Put the phone in the player's hand and prevent toggling it away."""
        self.quest_state["hand_item"] = "flashlight"
        self.quest_state["flashlight_on"] = True
        self.quest_state["phone_locked"] = True

    def update(self):
        now = pygame.time.get_ticks()
        self.quest_state["brother_cutscene_impact"] = False
        delayed_dialogue = self.quest_state.get("delayed_dialogue")
        if delayed_dialogue and now >= delayed_dialogue["at"]:
            self.enqueue(delayed_dialogue["text"])
            self.quest_state["delayed_dialogue"] = None

        if self.active_text and now < self.active_until:
            return

        if self.active_text == BROTHER_DINNER_DIALOGUE:
            # The approaching character reaches the player on the exact frame
            # this dialogue bubble expires.
            self.quest_state["brother_cutscene_active"] = False
            self.quest_state["brother_cutscene_impact"] = True

        # The opening lock lasts only while the intro bubble is active. The
        # ending ring event sets phone_locked_after_ring and keeps it locked.
        if (self.active_text.startswith(MOTHER_DIALOGUE_PREFIX)
                and not self.quest_state.get("phone_locked_after_ring", False)):
            self.quest_state["phone_locked"] = False

        sequence = self.quest_state.setdefault("dialogue_sequence", [])
        is_sequence_message = False
        is_ring_sequence = False
        if self.pending:
            self.active_text = self.pending.pop(0)
        elif sequence:
            if not self.quest_state.get("dialogue_sequence_slow_active", False):
                self.quest_state["dialogue_sequence_slow_active"] = any(
                    RING_DIALOGUE_MARKER in text.upper() for text in sequence
                )
            is_sequence_message = True
            is_ring_sequence = self.quest_state.get("dialogue_sequence_slow_active", False)
            self.active_text = sequence.pop(0)
        else:
            self.active_text = ""
            self.quest_state["dialogue_sequence_slow_active"] = False
            self.quest_state["brother_cutscene_active"] = False

        if RING_DIALOGUE_MARKER in self.active_text.upper():
            self._show_and_lock_phone()
            self.quest_state["phone_locked_after_ring"] = True

        if self.active_text == BROTHER_DINNER_DIALOGUE:
            self.quest_state["brother_cutscene_active"] = True
            self.quest_state["brother_cutscene_started_at"] = now

        if self.active_text.startswith(MOTHER_DIALOGUE_PREFIX):
            self._show_and_lock_phone()

        duration = (RING_SEQUENCE_DIALOGUE_DURATION_MS
                    if is_sequence_message and is_ring_sequence
                    else MOTHER_DIALOGUE_DURATION_MS
                    if self.active_text.startswith(MOTHER_DIALOGUE_PREFIX)
                    else DEFAULT_DIALOGUE_DURATION_MS)
        self.active_until = now + duration if self.active_text else 0
        self.quest_state["dialogue"] = self.active_text
        self.quest_state["dialogue_until"] = self.active_until

    def draw(self, screen):
        if not self.active_text or pygame.time.get_ticks() >= self.active_until:
            return

        max_text_width = screen.get_width() - 2 * self.padding - 36
        lines = []
        line = ""
        for word in self.active_text.split():
            candidate = f"{line} {word}".strip()
            if line and self.font.size(candidate)[0] > max_text_width:
                lines.append(line)
                line = word
            else:
                line = candidate
        if line:
            lines.append(line)

        line_height = self.font.get_linesize() + 4
        box_height = max(76, 2 * self.padding + len(lines) * line_height)
        box = pygame.Rect(24, screen.get_height() - box_height - 24,
                          screen.get_width() - 48, box_height)
        pygame.draw.rect(screen, (8, 9, 12), box, border_radius=10)
        pygame.draw.rect(screen, (235, 220, 175), box, 2, border_radius=10)
        for index, text in enumerate(lines):
            rendered = self.font.render(text, True, (255, 255, 255))
            screen.blit(rendered, (box.x + self.padding, box.y + self.padding + index * line_height))
