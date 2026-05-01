# -*- coding: utf-8 -*-
import pygame
import math
import random
from constants import (
    GRID_TOP, GRID_COLS, GRID_ROWS, BUBBLE_RADIUS,
    SCORE_PER_BUBBLE, SCORE_PER_GROUP, LEVEL_UP_SCORE,
    SPECIAL_BOMB, SPECIAL_RAINBOW, SPECIAL_CHAIN,
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, GRAY, DARK_GRAY, YELLOW, RED,
    BUBBLE_COLORS
)
from utils import create_background_surface, draw_text
from bubble import Bubble, Particle
from shooter import Shooter

class GameManager:
    def __init__(self):
        self.grid = [[None for _ in range(GRID_COLS)] for _ in range(GRID_ROWS)]
        self.shooter = Shooter()
        self.flying_bubble = None
        self.falling_bubbles = []
        self.particles = []
        self.score = 0
        self.level = 1
        self.game_over = False
        self.game_won = False
        self.background = create_background_surface()
        self.available_colors = list(range(len(BUBBLE_COLORS)))
        self.animation_frame = 0
        self.shake_amount = 0
        self.new_row_pending = False
        self.new_row_timer = 0
        
    def init_grid(self):
        self.grid = [[None for _ in range(GRID_COLS)] for _ in range(GRID_ROWS)]
        rows_to_generate = min(5 + self.level // 2, GRID_ROWS - 3)
        
        for row in range(rows_to_generate):
            cols_to_fill = GRID_COLS if row % 2 == 0 else GRID_COLS - 1
            for col in range(cols_to_fill):
                if random.random() < 0.7 + (self.level * 0.02):
                    if random.random() < 0.03 * self.level:
                        special_types = [SPECIAL_BOMB, SPECIAL_RAINBOW, SPECIAL_CHAIN]
                        special_type = random.choice(special_types)
                        bubble = Bubble(special=special_type, row=row, col=col)
                        if special_type == SPECIAL_CHAIN:
                            bubble.color_idx = random.choice(range(len(BUBBLE_COLORS)))
                            bubble.image = self.shooter._create_chain_bubble_surface(bubble.color_idx)
                    else:
                        color_idx = random.choice(range(len(BUBBLE_COLORS)))
                        bubble = Bubble(color_idx=color_idx, row=row, col=col)
                    bubble.set_grid_position()
                    self.grid[row][col] = bubble
        
        self.update_available_colors()
    
    def update_available_colors(self):
        self.available_colors = self.shooter.get_available_colors(self.grid)
    
    def start_game(self):
        self.score = 0
        self.level = 1
        self.game_over = False
        self.game_won = False
        self.flying_bubble = None
        self.falling_bubbles = []
        self.particles = []
        self.new_row_pending = False
        self.new_row_timer = 0
        
        self.init_grid()
        self.shooter.load_bubbles(self.available_colors)
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.shooter.update_angle(event.pos)
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and not self.flying_bubble and not self.game_over and not self.game_won:
                self.flying_bubble = self.shooter.shoot()
                if self.flying_bubble:
                    self.shooter.load_bubbles(self.available_colors)
        
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and not self.flying_bubble and not self.game_over and not self.game_won:
                self.shooter.swap_bubbles()
    
    def update(self):
        self.animation_frame += 1
        
        if self.flying_bubble:
            self.flying_bubble.update()
            self.check_collision()
        
        for bubble in self.falling_bubbles[:]:
            bubble.update()
            if bubble.y > SCREEN_HEIGHT + 50:
                self.falling_bubbles.remove(bubble)
        
        for particle in self.particles[:]:
            particle.update()
            if particle.life <= 0:
                self.particles.remove(particle)
        
        if self.shake_amount > 0:
            self.shake_amount *= 0.9
            if self.shake_amount < 0.1:
                self.shake_amount = 0
        
        self.check_game_state()
    
    def check_collision(self):
        if not self.flying_bubble:
            return
        
        if self.flying_bubble.y - BUBBLE_RADIUS <= GRID_TOP:
            self.snap_bubble_to_grid()
            return
        
        for row in range(GRID_ROWS):
            for col in range(GRID_COLS):
                grid_bubble = self.grid[row][col]
                if grid_bubble and self.flying_bubble.check_collision(grid_bubble):
                    self.snap_bubble_to_grid()
                    return
    
    def snap_bubble_to_grid(self):
        if not self.flying_bubble:
            return
        
        best_row = -1
        best_col = -1
        min_distance = float('inf')
        
        for row in range(GRID_ROWS):
            for col in range(GRID_COLS):
                if self.grid[row][col] is None:
                    offset_x = BUBBLE_RADIUS * 2 if row % 2 == 1 else 0
                    grid_x = col * BUBBLE_RADIUS * 2 + BUBBLE_RADIUS + offset_x
                    grid_y = row * int(BUBBLE_RADIUS * math.sqrt(3)) + BUBBLE_RADIUS + GRID_TOP
                    
                    dx = self.flying_bubble.x - grid_x
                    dy = self.flying_bubble.y - grid_y
                    distance = math.sqrt(dx * dx + dy * dy)
                    
                    if distance < min_distance and distance < BUBBLE_RADIUS * 2.5:
                        min_distance = distance
                        best_row = row
                        best_col = col
        
        if best_row >= 0 and best_col >= 0:
            self.flying_bubble.row = best_row
            self.flying_bubble.col = best_col
            self.flying_bubble.set_grid_position()
            self.flying_bubble.is_flying = False
            
            self.grid[best_row][best_col] = self.flying_bubble
            self.handle_bubble_placement(best_row, best_col)
        
        self.flying_bubble = None
    
    def handle_bubble_placement(self, row, col):
        bubble = self.grid[row][col]
        if not bubble:
            return
        
        if bubble.special == SPECIAL_BOMB:
            self.handle_bomb_bubble(row, col)
            return
        
        if bubble.special == SPECIAL_RAINBOW:
            self.handle_rainbow_bubble(row, col)
            return
        
        if bubble.special == SPECIAL_CHAIN:
            if self.check_chain_bubble_match(row, col):
                bubble.chain_broken = True
                self.check_matches(row, col)
            return
        
        self.check_matches(row, col)
    
    def handle_bomb_bubble(self, row, col):
        self.shake_amount = 15
        
        to_remove = [(row, col)]
        bubble = self.grid[row][col]
        
        for n_row, n_col in bubble.get_neighbors():
            if self.grid[n_row][n_col]:
                to_remove.append((n_row, n_col))
                neighbor = self.grid[n_row][n_col]
                for nn_row, nn_col in neighbor.get_neighbors():
                    if self.grid[nn_row][nn_col] and (nn_row, nn_col) not in to_remove:
                        to_remove.append((nn_row, nn_col))
        
        for r, c in to_remove:
            if self.grid[r][c]:
                self.create_particles(self.grid[r][c].x, self.grid[r][c].y)
                self.score += SCORE_PER_BUBBLE
                self.grid[r][c] = None
        
        self.check_floating_bubbles()
        self.update_available_colors()
    
    def handle_rainbow_bubble(self, row, col):
        rainbow_bubble = self.grid[row][col]
        
        best_color = None
        max_match = 0
        
        for color_idx in range(len(BUBBLE_COLORS)):
            count = 0
            for n_row, n_col in rainbow_bubble.get_neighbors():
                neighbor = self.grid[n_row][n_col]
                if neighbor and neighbor.color_idx == color_idx:
                    count += 1
            if count > max_match:
                max_match = count
                best_color = color_idx
        
        if best_color is not None:
            rainbow_bubble.color_idx = best_color
            
            to_remove = set()
            visited = set()
            queue = [(row, col)]
            visited.add((row, col))
            
            while queue:
                r, c = queue.pop(0)
                to_remove.add((r, c))
                
                bubble = self.grid[r][c]
                if bubble:
                    for n_row, n_col in bubble.get_neighbors():
                        if (n_row, n_col) not in visited:
                            neighbor = self.grid[n_row][n_col]
                            if neighbor and neighbor.color_idx == best_color:
                                visited.add((n_row, n_col))
                                queue.append((n_row, n_col))
            
            if len(to_remove) >= 3:
                for r, c in to_remove:
                    if self.grid[r][c]:
                        self.create_particles(self.grid[r][c].x, self.grid[r][c].y)
                        self.score += SCORE_PER_BUBBLE
                        self.grid[r][c] = None
                
                self.score += SCORE_PER_GROUP
                self.check_floating_bubbles()
        
        self.update_available_colors()
    
    def check_chain_bubble_match(self, row, col):
        bubble = self.grid[row][col]
        if not bubble or bubble.special != SPECIAL_CHAIN:
            return False
        
        match_count = 0
        for n_row, n_col in bubble.get_neighbors():
            neighbor = self.grid[n_row][n_col]
            if neighbor and neighbor.color_idx == bubble.color_idx:
                match_count += 1
        
        return match_count >= 2
    
    def check_matches(self, row, col):
        bubble = self.grid[row][col]
        if not bubble:
            return
        
        to_remove = set()
        visited = set()
        queue = [(row, col)]
        visited.add((row, col))
        
        while queue:
            r, c = queue.pop(0)
            to_remove.add((r, c))
            
            current_bubble = self.grid[r][c]
            if current_bubble:
                for n_row, n_col in current_bubble.get_neighbors():
                    if (n_row, n_col) not in visited:
                        neighbor = self.grid[n_row][n_col]
                        if neighbor and current_bubble.matches_color(neighbor):
                            visited.add((n_row, n_col))
                            queue.append((n_row, n_col))
        
        if len(to_remove) >= 3:
            for r, c in to_remove:
                if self.grid[r][c]:
                    self.create_particles(self.grid[r][c].x, self.grid[r][c].y)
                    self.score += SCORE_PER_BUBBLE
                    self.grid[r][c] = None
            
            self.score += SCORE_PER_GROUP
            self.check_floating_bubbles()
        
        self.update_available_colors()
    
    def check_floating_bubbles(self):
        connected = set()
        
        for col in range(GRID_COLS):
            if self.grid[0][col]:
                self.find_connected(0, col, connected)
        
        for row in range(GRID_ROWS):
            for col in range(GRID_COLS):
                if self.grid[row][col] and (row, col) not in connected:
                    bubble = self.grid[row][col]
                    bubble.is_falling = True
                    self.falling_bubbles.append(bubble)
                    self.create_particles(bubble.x, bubble.y)
                    self.score += SCORE_PER_BUBBLE
                    self.grid[row][col] = None
    
    def find_connected(self, row, col, connected):
        if (row, col) in connected:
            return
        
        bubble = self.grid[row][col]
        if not bubble:
            return
        
        connected.add((row, col))
        
        for n_row, n_col in bubble.get_neighbors():
            if 0 <= n_row < GRID_ROWS and 0 <= n_col < GRID_COLS:
                if self.grid[n_row][n_col]:
                    self.find_connected(n_row, n_col, connected)
    
    def create_particles(self, x, y):
        colors = BUBBLE_COLORS + [WHITE, YELLOW]
        for _ in range(15):
            color = random.choice(colors)
            self.particles.append(Particle(x, y, color))
    
    def check_game_state(self):
        has_bubbles = False
        lowest_row = -1
        
        for row in range(GRID_ROWS):
            for col in range(GRID_COLS):
                if self.grid[row][col]:
                    has_bubbles = True
                    lowest_row = max(lowest_row, row)
        
        if not has_bubbles:
            self.game_won = True
            return
        
        if lowest_row >= GRID_ROWS - 2:
            self.game_over = True
            return
        
        if self.score >= self.level * LEVEL_UP_SCORE:
            pass
    
    def add_new_row(self):
        for row in range(GRID_ROWS - 1, 0, -1):
            for col in range(GRID_COLS):
                self.grid[row][col] = self.grid[row - 1][col]
                if self.grid[row][col]:
                    self.grid[row][col].row = row
                    self.grid[row][col].set_grid_position()
        
        for col in range(GRID_COLS):
            self.grid[0][col] = None
        
        cols_to_fill = GRID_COLS
        for col in range(cols_to_fill):
            if random.random() < 0.6 + (self.level * 0.03):
                color_idx = random.choice(range(len(BUBBLE_COLORS)))
                bubble = Bubble(color_idx=color_idx, row=0, col=col)
                bubble.set_grid_position()
                self.grid[0][col] = bubble
        
        self.update_available_colors()
    
    def draw(self, surface):
        offset_x = random.randint(-int(self.shake_amount), int(self.shake_amount)) if self.shake_amount > 0 else 0
        offset_y = random.randint(-int(self.shake_amount), int(self.shake_amount)) if self.shake_amount > 0 else 0
        
        temp_surface = surface.copy()
        temp_surface.blit(self.background, (offset_x, offset_y))
        
        for row in range(GRID_ROWS):
            for col in range(GRID_COLS):
                bubble = self.grid[row][col]
                if bubble:
                    bubble.draw(temp_surface)
        
        for bubble in self.falling_bubbles:
            bubble.draw(temp_surface)
        
        if self.flying_bubble:
            self.flying_bubble.draw(temp_surface)
        
        self.shooter.draw(temp_surface)
        
        for particle in self.particles:
            particle.draw(temp_surface)
        
        surface.blit(temp_surface, (0, 0))
        
        self.draw_ui(surface)
    
    def draw_ui(self, surface):
        draw_text(surface, f"分数: {self.score}", 20, 10, 32, WHITE)
        draw_text(surface, f"关卡: {self.level}", SCREEN_WIDTH - 120, 10, 32, WHITE)
        
        draw_text(surface, "下一个:", SCREEN_WIDTH - 150, SCREEN_HEIGHT - 120, 24, GRAY)
        self.shooter.draw_next_bubble(surface, SCREEN_WIDTH - 80, SCREEN_HEIGHT - 60)
        
        draw_text(surface, "空格键: 交换", 20, SCREEN_HEIGHT - 40, 20, GRAY)
        draw_text(surface, "鼠标: 瞄准发射", 20, SCREEN_HEIGHT - 60, 20, GRAY)
        
        if self.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            surface.blit(overlay, (0, 0))
            
            draw_text(surface, "游戏结束!", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50, 64, RED, center=True)
            draw_text(surface, f"最终分数: {self.score}", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2, 36, WHITE, center=True)
            draw_text(surface, "点击重新开始", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50, 28, YELLOW, center=True)
        
        elif self.game_won:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            surface.blit(overlay, (0, 0))
            
            draw_text(surface, "恭喜过关!", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50, 64, YELLOW, center=True)
            draw_text(surface, f"分数: {self.score}", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2, 36, WHITE, center=True)
            draw_text(surface, "点击进入下一关", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50, 28, GREEN, center=True)
