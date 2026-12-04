import pygame

TASK_FONT_SIZE = 23


def draw_task_list(screen, quest_state):
    """Draw the same quest checklist in every scene."""
    font = pygame.font.Font(None, TASK_FONT_SIZE)
    title_font = pygame.font.Font(None, TASK_FONT_SIZE)

    tasks = [
        ("Podaj kolacje bratu", quest_state["meal_delivered"]),
        ("Zbierz zabawki do pudelka", quest_state["toys_delivered"]),
        ("Sprawdz biuro ojca", quest_state["office_seen"]),
    ]
    if quest_state["meal_delivered"] and quest_state["toys_delivered"]:
        tasks.append(("Idz do lazienki na dole", quest_state["bathroom_done"]))

    screen_width = screen.get_width()
    panel_width = 280
    panel_height = 24 + len(tasks) * 27
    panel = pygame.Rect(screen_width - panel_width - 15, 92, panel_width, panel_height)

    pygame.draw.rect(screen, (12, 12, 15), panel, border_radius=8)
    pygame.draw.rect(screen, (150, 150, 150), panel, 2, border_radius=8)

    title = title_font.render("ZADANIA", True, (255, 225, 130))
    screen.blit(title, (panel.x + 12, panel.y + 7))

    for index, (text, done) in enumerate(tasks):
        mark = "[x]" if done else "[ ]"
        color = (150, 240, 150) if done else (245, 245, 245)
        label = font.render(f"{mark} {text}", True, color)
        screen.blit(label, (panel.x + 12, panel.y + 31 + index * 27))
