import types

import pygame


DIALOGUE_DURATION_MS = 5000


class DialogueManager:
    """Queue scene dialogue so messages are visible in order for five seconds."""

    def __init__(self, quest_state, scenes):
        self.quest_state = quest_state
        self.pending = []
        self._active_text = quest_state.get("dialogue", "")
        self._active_until = quest_state.get("dialogue_until", 0)

        for scene in scenes:
            self._wrap_message_producer(scene, "handle_event")
            self._wrap_message_producer(scene, "update")

    def _wrap_message_producer(self, scene, method_name):
        original = getattr(scene, method_name)

        def wrapped(_scene, *args, **kwargs):
            before_text = self.quest_state.get("dialogue", "")
            before_until = self.quest_state.get("dialogue_until", 0)
            result = original(*args, **kwargs)
            produced_text = self.quest_state.get("dialogue", "")
            produced_until = self.quest_state.get("dialogue_until", 0)

            if produced_text and (produced_text != before_text or produced_until != before_until):
                self.quest_state["dialogue"] = before_text
                self.quest_state["dialogue_until"] = before_until
                self.enqueue(produced_text)
            return result

        setattr(scene, method_name, types.MethodType(wrapped, scene))

    def enqueue(self, text):
        self.pending.append(text)

    def update(self):
        now = pygame.time.get_ticks()
        if self._active_text and now < self._active_until:
            return

        if self.pending:
            self._active_text = self.pending.pop(0)
            self._active_until = now + DIALOGUE_DURATION_MS
        else:
            self._active_text = ""
            self._active_until = 0

        self.quest_state["dialogue"] = self._active_text
        self.quest_state["dialogue_until"] = self._active_until
