import pygame
from config import WIDTH, HEIGHT, CELL_SIZE, GRID_W, GRID_H, HOME_DEPOSIT_RADIUS_CELLS


class Renderer:
    def __init__(self):
        pygame.init()
        # Main surface where each frame is rendered.
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        # Two font sizes for primary and secondary HUD information.
        self.font = pygame.font.SysFont("consolas", 14)
        self.font_small = pygame.font.SysFont("consolas", 12)

    def draw(self, sim, hud=None):
        # Clear previous frame to avoid visual trails.
        self.screen.fill((10, 10, 10))

        # Layer 1: food.
        for x in range(GRID_W):
            for y in range(GRID_H):
                if sim.env.food[y][x] > 0:
                    pygame.draw.rect(self.screen, (0,255,0), (x*CELL_SIZE,y*CELL_SIZE,CELL_SIZE,CELL_SIZE))

        # Layer 2: pheromone maps with separate trails (to_home and to_food).
        # Each colony has two colors, one per trail type.
        trail_colors = {
            0: {"to_home": (255, 185, 0), "to_food": (255, 35, 120)},
            1: {"to_home": (80, 255, 190), "to_food": (95, 70, 255)},
        }
        for cid in sim.env.pheromone:
            for x in range(GRID_W):
                for y in range(GRID_H):
                    home_val = sim.env.pheromone[cid]["to_home"][y][x]
                    if home_val > 0.08:
                        home_intensity = min(255, int(home_val * 15))
                        s_home = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
                        s_home.fill((*trail_colors[cid]["to_home"], home_intensity))
                        self.screen.blit(s_home, (x * CELL_SIZE, y * CELL_SIZE))

                    food_val = sim.env.pheromone[cid]["to_food"][y][x]
                    if food_val > 0.08:
                        food_intensity = min(255, int(food_val * 15))
                        s_food = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
                        s_food.fill((*trail_colors[cid]["to_food"], food_intensity))
                        self.screen.blit(s_food, (x * CELL_SIZE, y * CELL_SIZE))

        # Layer 3: colony bases.
        for col in sim.colonies:
            center = (col['home'][0] * CELL_SIZE, col['home'][1] * CELL_SIZE)
            deposit_radius_px = max(4, int(HOME_DEPOSIT_RADIUS_CELLS * CELL_SIZE))
            pygame.draw.circle(self.screen, (200, 200, 255), center, deposit_radius_px)

        # Layer 4: ants (color by current task state).
        for ant in sim.ants:
            if ant.carrying:
                # Yellow = carrying resource to base.
                ant_color = (255, 235, 59)
            else:
                # Red/blue = searching food for the colony.
                ant_color = (255, 80, 80) if ant.colony['id'] == 0 else (80, 200, 255)

            # Cell center keeps drawing aligned to the grid.
            cx = ant.x * CELL_SIZE + CELL_SIZE // 2
            cy = ant.y * CELL_SIZE + CELL_SIZE // 2
            pygame.draw.circle(self.screen, ant_color, (cx, cy), max(2, CELL_SIZE // 2))

        if hud is not None:
            # Centered HUD panel for real-time tracking.
            panel_rect = pygame.Rect((WIDTH - 540) // 2, (HEIGHT - 150) // 2, 540, 150)
            panel = pygame.Surface((panel_rect.w, panel_rect.h), pygame.SRCALPHA)
            # Semi-transparent background and soft border.
            pygame.draw.rect(panel, (12, 12, 12, 185), panel.get_rect(), border_radius=10)
            pygame.draw.rect(panel, (230, 230, 230, 60), panel.get_rect(), width=1, border_radius=10)
            self.screen.blit(panel, panel_rect.topleft)

            header = (
                f"Generation {hud['generation']}/{hud['total_generations']}  |  "
                f"Matchup {hud['matchup']}/{hud['total_matchups']}"
            )
            step_text = f"Current step: {hud['step']}/{hud['total_steps']}"
            self.screen.blit(self.font.render(header, True, (240, 240, 240)), (panel_rect.x + 12, panel_rect.y + 10))
            self.screen.blit(self.font_small.render(step_text, True, (215, 215, 215)), (panel_rect.x + 12, panel_rect.y + 30))

            red_label = (
                f"Red Colony - Score: {hud['score_0']} | "
                f"Carrying: {hud['carrying_0']} | Home signal: {hud['home_signal_0']}"
            )
            blue_label = (
                f"Blue Colony - Score: {hud['score_1']} | "
                f"Carrying: {hud['carrying_1']} | Home signal: {hud['home_signal_1']}"
            )
            self.screen.blit(self.font_small.render(red_label, True, (255, 120, 120)), (panel_rect.x + 12, panel_rect.y + 50))
            self.screen.blit(self.font_small.render(blue_label, True, (120, 210, 255)), (panel_rect.x + 12, panel_rect.y + 67))

            # Horizontal legend for cleaner reading.
            legend_title_x = panel_rect.x + 12
            legend_y = panel_rect.y + 84
            self.screen.blit(self.font_small.render("Trail legend:", True, (230, 230, 230)), (legend_title_x, legend_y))

            legend_items = [
                (trail_colors[0]["to_home"], "Red Home"),
                (trail_colors[0]["to_food"], "Red Food"),
                (trail_colors[1]["to_home"], "Blue Home"),
                (trail_colors[1]["to_food"], "Blue Food"),
            ]
            cursor_x = legend_title_x + 108
            for color, label in legend_items:
                pygame.draw.rect(self.screen, color, (cursor_x, legend_y + 2, 10, 10), border_radius=2)
                self.screen.blit(self.font_small.render(label, True, (220, 220, 220)), (cursor_x + 14, legend_y))
                cursor_x += 98

            # Proportion bar for quick score comparison.
            total_score = max(1, hud['score_0'] + hud['score_1'])
            bar_x, bar_y, bar_w, bar_h = panel_rect.x + 12, panel_rect.y + 118, panel_rect.w - 24, 11
            red_w = int(bar_w * (hud['score_0'] / total_score))
            pygame.draw.rect(self.screen, (40, 40, 40), (bar_x, bar_y, bar_w, bar_h), border_radius=5)
            pygame.draw.rect(self.screen, (255, 80, 80), (bar_x, bar_y, red_w, bar_h), border_radius=5)
            pygame.draw.rect(self.screen, (80, 200, 255), (bar_x + red_w, bar_y, bar_w - red_w, bar_h), border_radius=5)

            food_text = f"Food remaining on map: {hud['food_remaining']}"
            self.screen.blit(self.font_small.render(food_text, True, (220, 230, 220)), (panel_rect.x + 12, panel_rect.y + 133))

        # Present rendered frame.
        pygame.display.flip()