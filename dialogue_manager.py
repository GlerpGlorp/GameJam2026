import types

import pygame


DIALOGUE_DURATION_MS = 5000


class DialogueManager:
    """Capture scene dialogue and display queued messages globally, in order."""

    def __init__(self, quest_state, scenes):
        self.quest_state = quest_state
        self.pending = quest_state.setdefault("dialogue_queue", [])
        self.active_text = quest_state.get("dialogue", "")
        self.active_until = quest_state.get("dialogue_until", 0)
        self.font = pygame.font.Font(None, 34)
        self.padding = 18

        for scene in scenes:
            self._wrap_message_producer(scene, "handle_event")
            self._wrap_message_producer(scene, "update")

    def _wrap_message_producer(self, scene, method_name):
        original = getattr(scene, method_name)

        def wrapped(_scene, *args, **kwargs):
            previous_text = self.quest_state.get("dialogue", "")
            previous_until = self.quest_state.get("dialogue_until", 0)
            result = original(*args, **kwargs)
            new_text = self.quest_state.get("dialogue", "")
            new_until = self.quest_state.get("dialogue_until", 0)

            if new_text and (new_text != previous_text or new_until != previous_until):
                # Scene code may still write directly to quest_state; intercept
                # that write so it cannot replace the currently visible line.
                self.quest_state["dialogue"] = previous_text
                self.quest_state["dialogue_until"] = previous_until
                self.pending.append(new_text)
            return result

        setattr(scene, method_name, types.MethodType(wrapped, scene))

    def update(self):
        now = pygame.time.get_ticks()
        if self.active_text and now < self.active_until:
            return

        self.active_text = self.pending.pop(0) if self.pending else ""
        self.active_until = now + DIALOGUE_DURATION_MS if self.active_text else 0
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
