import pygame
import types


BED_DARK = (63, 42, 34)
BED_WOOD = (112, 72, 53)
BED_WOOD_LIGHT = (157, 111, 81)
SHEET = (231, 221, 197)
SHEET_SHADOW = (183, 170, 147)
DUVET = (92, 123, 151)
DUVET_LIGHT = (124, 153, 175)
DUVET_DARK = (58, 84, 111)


def _draw_bed(screen, rect):
    """Draw a richly detailed top-down bed from layered pixel-art shapes."""
    shadow = rect.move(5, 6)
    pygame.draw.rect(screen, (37, 31, 29), shadow, border_radius=5)
    frame = rect.inflate(-2, -2)
    pygame.draw.rect(screen, BED_DARK, frame, border_radius=5)
    pygame.draw.rect(screen, BED_WOOD, frame.inflate(-7, -7), border_radius=4)

    margin_x = max(8, rect.width // 18)
    margin_y = max(8, rect.height // 16)
    headboard_h = max(13, rect.height // 9)
    headboard = pygame.Rect(rect.x + 3, rect.y + 2, rect.width - 6, headboard_h)
    pygame.draw.rect(screen, (71, 45, 34), headboard, border_radius=4)
    pygame.draw.rect(screen, BED_WOOD_LIGHT, headboard.inflate(-5, -4), border_radius=3)
    pygame.draw.line(screen, (190, 145, 105),
                     (headboard.x + 8, headboard.y + 4),
                     (headboard.right - 8, headboard.y + 4), 2)
    pygame.draw.line(screen, (83, 53, 39), headboard.midleft, headboard.midright, 1)
    for x in (headboard.x + 6, headboard.right - 7):
        pygame.draw.circle(screen, (209, 171, 112), (x, headboard.centery), 2)

    mattress = pygame.Rect(rect.x + margin_x, headboard.bottom - 1,
                           rect.width - margin_x * 2, rect.height - headboard_h - margin_y - 1)
    pygame.draw.rect(screen, (111, 94, 78), mattress.move(0, 3), border_radius=6)
    pygame.draw.rect(screen, SHEET_SHADOW, mattress, border_radius=6)
    inner_mattress = mattress.inflate(-4, -4)
    pygame.draw.rect(screen, (239, 232, 214), inner_mattress, border_radius=5)
    pygame.draw.line(screen, (211, 201, 181),
                     (inner_mattress.x + 5, inner_mattress.y + 5),
                     (inner_mattress.right - 5, inner_mattress.y + 5), 1)
    pygame.draw.line(screen, (159, 143, 123), mattress.bottomleft, mattress.bottomright, 2)
    pygame.draw.line(screen, (159, 143, 123), mattress.bottomleft, mattress.topleft, 2)
    pygame.draw.line(screen, (159, 143, 123), mattress.bottomright, mattress.topright, 2)

    pillow_gap = max(4, rect.width // 45)
    pillow_w = max(20, (mattress.width - pillow_gap * 3) // 2)
    pillow_h = max(13, min(rect.height // 5, mattress.height // 2))
    pillow_y = mattress.y + max(3, rect.height // 30)
    for i in range(2):
        pillow = pygame.Rect(mattress.x + pillow_gap + i * (pillow_w + pillow_gap),
                             pillow_y, pillow_w, pillow_h)
        pygame.draw.rect(screen, (188, 177, 157), pillow.move(1, 2), border_radius=5)
        pygame.draw.rect(screen, (250, 246, 232), pillow, border_radius=5)
        pygame.draw.rect(screen, (220, 212, 194), pillow.inflate(-4, -4), border_radius=4)
        pygame.draw.line(screen, (205, 196, 177),
                         (pillow.x + 5, pillow.y + 4),
                         (pillow.right - 5, pillow.y + 4), 1)
        for stitch_x in (pillow.x + 4, pillow.right - 5):
            pygame.draw.line(screen, (182, 170, 151),
                             (stitch_x, pillow.y + 6), (stitch_x, pillow.bottom - 5), 1)

    duvet_top = pillow_y + pillow_h + max(4, rect.height // 28)
    duvet = pygame.Rect(mattress.x + 3, duvet_top, mattress.width - 6,
                        max(12, mattress.bottom - duvet_top - 5))
    pygame.draw.rect(screen, DUVET_DARK, duvet.move(1, 2), border_radius=5)
    pygame.draw.rect(screen, DUVET, duvet, border_radius=5)
    pygame.draw.rect(screen, DUVET_LIGHT, duvet.inflate(-5, -5), border_radius=4)
    pygame.draw.line(screen, (197, 211, 213),
                     (duvet.x + 5, duvet.y + 4), (duvet.right - 5, duvet.y + 4), 1)
    pygame.draw.line(screen, (76, 105, 129),
                     (duvet.x + 5, duvet.bottom - 4), (duvet.right - 5, duvet.bottom - 4), 2)
    panel_count = 3 if duvet.width >= 100 else 2
    for i in range(1, panel_count):
        seam_x = duvet.x + (duvet.width * i) // panel_count
        pygame.draw.line(screen, (99, 127, 149),
                         (seam_x, duvet.y + 6), (seam_x, duvet.bottom - 7), 1)
        pygame.draw.line(screen, (157, 180, 193),
                         (seam_x + 2, duvet.y + 8), (seam_x + 2, duvet.bottom - 9), 1)
    pygame.draw.line(screen, (219, 218, 198),
                     (duvet.x + 8, duvet.centery), (duvet.right - 8, duvet.centery), 1)

    rail_y = rect.bottom - max(8, rect.height // 14)
    pygame.draw.line(screen, (79, 49, 37),
                     (rect.x + 8, rail_y), (rect.right - 8, rail_y), 4)
    foot_w = max(7, rect.width // 28)
    for foot_x in (rect.x + 8, rect.right - 8 - foot_w):
        pygame.draw.rect(screen, (54, 39, 32),
                         (foot_x, rect.bottom - 5, foot_w, 7))
        pygame.draw.line(screen, (161, 111, 75),
                         (foot_x + 2, rect.bottom - 4), (foot_x + 2, rect.bottom), 1)


def _draw_family_photo(screen, rect, key_revealed):
    """Draw the portrait in place; reveal the hidden key without moving it."""
    if key_revealed:
        # The key remains tucked behind the stationary frame, with its shaft showing.
        key_y = rect.centery + 3
        pygame.draw.circle(screen, (110, 75, 26), (rect.x + 10, key_y), 7, 4)
        pygame.draw.circle(screen, (255, 211, 83), (rect.x + 10, key_y), 6, 2)
        pygame.draw.line(screen, (255, 211, 83),
                         (rect.x + 16, key_y), (rect.right + 15, key_y), 4)
        pygame.draw.line(screen, (255, 211, 83),
                         (rect.right + 8, key_y), (rect.right + 8, key_y + 7), 3)

    # The frame never changes position when inspected.
    pygame.draw.rect(screen, (52, 36, 27), rect.inflate(6, 6), border_radius=3)
    pygame.draw.rect(screen, (183, 132, 78), rect.inflate(2, 2), border_radius=2)
    pygame.draw.rect(screen, (226, 211, 173), rect)
    image = rect.inflate(-6, -6)
    pygame.draw.rect(screen, (113, 157, 171), image)
    pygame.draw.rect(screen, (83, 117, 93),
                     (image.x, image.y + image.height // 2,
                      image.width, image.height - image.height // 2))
    people = [
        (image.x + image.width // 4, (238, 193, 149), (86, 102, 139)),
        (image.centerx, (224, 177, 136), (146, 83, 72)),
        (image.x + image.width * 3 // 4, (245, 205, 163), (91, 126, 91)),
    ]
    for x, skin, clothes in people:
        head_y = image.y + max(7, image.height // 3)
        pygame.draw.circle(screen, skin, (x, head_y), max(3, min(6, image.width // 9)))
        body = pygame.Rect(x - max(4, image.width // 8), head_y + 4,
                           max(8, image.width // 4), max(7, image.height // 3))
        pygame.draw.rect(screen, clothes, body, border_radius=3)
        pygame.draw.line(screen, (255, 225, 190),
                         (body.x + 2, body.y + 3), (body.right - 2, body.y + 3), 1)
    pygame.draw.rect(screen, (245, 221, 157), image, 1)


def apply_room_details(top):
    """Add detailed beds and one shared desk/photo interaction."""
    # Place the portrait on the desk's upper surface.
    top.family_photo_rect = pygame.Rect(548, 141, 42, 20)
    original_handle_event = top.handle_event

    def handle_event_with_desk(self, event):
        if (event.type == pygame.KEYDOWN and event.key == pygame.K_e
                and self.room_id == "study"
                and (self._near_rect(self.family_photo_rect, 48)
                     or self._near_rect(self.office_inspect, 45))):
            if not self.quest_state.get("family_photo_seen", False):
                self.quest_state["family_photo_seen"] = True
                self.quest_state["office_seen"] = True
                self.quest_state["basement_key"] = True
                self.quest_state["dialogue"] = "Sprawdziłem komodę. Za rodzinnym zdjęciem był klucz do piwnicy!"
                self.quest_state["dialogue_until"] = pygame.time.get_ticks() + 5500
            else:
                self.quest_state["dialogue"] = "Za rodzinnym zdjęciem znalazłem już klucz do piwnicy."
                self.quest_state["dialogue_until"] = pygame.time.get_ticks() + 4000
            return None
        return original_handle_event(event)

    top.handle_event = types.MethodType(handle_event_with_desk, top)
    original_draw = top.draw
    original_draw_tasks = top._draw_tasks

    def draw_with_room_details(self, screen):
        # Suppress the old separate "Biuro sprawdzone" caption; restore state
        # immediately afterward, then redraw the quest list with the true value.
        office_seen = self.quest_state.get("office_seen", False)
        if self.room_id == "study" and office_seen:
            self.quest_state["office_seen"] = False
        self._draw_tasks = lambda _screen: None
        try:
            original_draw(screen)
        finally:
            self._draw_tasks = original_draw_tasks
            self.quest_state["office_seen"] = office_seen
        self._draw_tasks(screen)

        if self.toilet_phase is not None:
            return

        room = __import__("scenes.top_down", fromlist=["ROOMS"]).ROOMS[self.room_id]
        for name, rect in room["furniture"]:
            if name == "Lozko":
                _draw_bed(screen, rect)

        if self.room_id == "study":
            # Repaint the cabinet after its normal furniture pass, so no old
            # tinted pixels show through the all-brown cabinet surface.
            from scenes.top_down import _draw_desk_cabinet
            desk_rect = next((rect for name, rect in room["furniture"] if name == "Biurko"), None)
            if desk_rect is not None:
                _draw_desk_cabinet(screen, desk_rect)
            _draw_family_photo(screen, self.family_photo_rect,
                               self.quest_state.get("family_photo_seen", False))
            if not self.quest_state.get("family_photo_seen", False) and (
                    self._near_rect(self.family_photo_rect, 48)
                    or self._near_rect(self.office_inspect, 45)):
                hint = self.small_font.render("E: sprawdz komode i zdjecie", True, (255, 235, 170))
                screen.blit(hint, (self.office_inspect.left - 10,
                                   self.office_inspect.bottom + 5))

    top.draw = types.MethodType(draw_with_room_details, top)
