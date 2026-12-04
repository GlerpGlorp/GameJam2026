import pygame


def _draw_plain_furniture(screen, rect, name=None):
    """Draw furniture as the same plain rectangular placeholder throughout the game."""
    color = (130, 135, 140) if name == "Mikrofalowka" else (75, 55, 35)
    pygame.draw.rect(screen, color, rect)
    pygame.draw.rect(screen, (220, 190, 130), rect, 3)


def apply_plain_furniture(top):
    """Replace detailed/textured-looking furniture renderers with plain blocks."""
    import scenes.top_down as top_down
    import room_details

    def plain_renderer(screen, rect):
        _draw_plain_furniture(screen, rect)

    top_down._draw_tv = plain_renderer
    top_down._draw_brown_table = plain_renderer
    top_down._draw_desk_cabinet = plain_renderer
    top_down._draw_sofa = plain_renderer

    # Beds are drawn after the normal furniture pass by room_details.
    room_details._draw_bed = plain_renderer
