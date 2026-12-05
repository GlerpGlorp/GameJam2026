import pygame

from scenes.side_view import SideView
from scenes.top_down import TopDown
from settings import FPS, SCREEN_HEIGHT, SCREEN_WIDTH
from visual_enhancements import apply_visual_enhancements
from room_details import apply_room_details
from furniture_squares import apply_plain_furniture
from interaction_hints import apply_interaction_hints_and_basement
from inventory_features import apply_inventory_and_basement_lock
from dialogue_manager import DialogueManager
from black_man import apply_black_man


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Name_of_the_game")
        self.clock = pygame.time.Clock()
        self.running = True
        self.quest_state = {
            "meal_cooked": False,
            "meal_ready": False,
            "meal_delivered": False,
            "toys_collected": set(),
            "toys_deposited": set(),
            "toys_delivered": False,
            "office_seen": False,
            "bathroom_done": False,
            "flashlight_on": False,
            "flashlight_epoch": pygame.time.get_ticks(),
            "lights_out": False,
            "has_key": False,
            "basement_key": False,
            "family_photo_seen": False,
            "fuse_box_opened": False,
            "basement_unlocked": False,
            "dinner_raw_collected": False,
            "hand_item": None,
            "dialogue": "",
            "dialogue_until": 0,
            "dialogue_queue": [],
            "black_man_pending": False,
            "black_man_appeared": False,
        }
        side = SideView(self.quest_state)
        top = TopDown(self.quest_state)
        apply_visual_enhancements(side, top)
        apply_room_details(top)
        apply_plain_furniture(top)
        apply_interaction_hints_and_basement(side, top, self.quest_state)
        apply_inventory_and_basement_lock(side, top, self.quest_state)
        apply_black_man(top)
        self.scenes = {"side": side, "top": top}
        self.dialogue_manager = DialogueManager(self.quest_state, self.scenes.values())
        side._draw_dialogue = lambda _screen: None
        top._draw_dialogue = lambda _screen: None

        top.enter_room("my_room")
        top.player.rect.center = (600, 330)
        self.dialogue_manager.enqueue(
            "Mama: Wychodzimy, nie będzie nas przez dłuższą chwilę. Pamiętaj, co miałeś zrobić."
        )
        self.current_scene_name = "top"
        self.current_scene = top

    def change_scene(self, scene_name, scene_argument=None):
        if scene_name not in self.scenes:
            return
        if (self.current_scene_name == "top" and scene_name == "side"
                and getattr(self.current_scene, "room_id", None) == "living_room"
                and self.quest_state.get("basement_unlocked", False)):
            self.quest_state["black_man_pending"] = True
        self.current_scene_name = scene_name
        self.current_scene = self.scenes[scene_name]
        if scene_argument is not None and hasattr(self.current_scene, "enter_room"):
            self.current_scene.enter_room(scene_argument)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.running = False
            else:
                result = self.current_scene.handle_event(event)
                if isinstance(result, tuple):
                    self.change_scene(*result)
                elif result:
                    self.change_scene(result)

    def update(self):
        # Activate/expire dialogue before scene update, so movement is locked for
        # the complete five-second display interval (including the first frame).
        self.dialogue_manager.update()
        self.current_scene.update()

    def draw(self):
        self.current_scene.draw(self.screen)
        self.dialogue_manager.draw(self.screen)
        pygame.display.flip()

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        pygame.quit()


if __name__ == "__main__":
    Game().run()
