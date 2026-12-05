        pygame.draw.rect(screen, self.player.color, self.player.rect.move(-self.camera_x, 0))
        draw_black_man = getattr(self, "_draw_black_man", None)
        if draw_black_man is not None:
            draw_black_man(screen)
        if not self.corridor_light_on[self.floor_number] or self.quest_state["lights_out"]:
