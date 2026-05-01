# -*- coding: utf-8 -*-
import pygame
import math
import random
from constants import (
    BUBBLE_RADIUS, BUBBLE_SPEED, BUBBLE_COLORS,
    SPECIAL_BOMB, SPECIAL_RAINBOW, SPECIAL_CHAIN,
    GRID_TOP, GRID_COLS, GRID_ROWS, SCREEN_WIDTH
)
from utils import create_bubble_surface

class Bubble:
    def __init__(self, color_idx=None, special=None, row=0, col=0):
        self.color_idx = color_idx
        self.special = special
        self.row = row
        self.col = col
        self.x = 0
        self.y = 0
        self.vx = 0
        self.vy = 0
        self.is_flying = False
        self.is_falling = False
        self.fall_speed = 2
        self.rotation = 0
        self.chain_broken = False
        
        if special:
            self.image = create_bubble_surface(special=special)
        elif color_idx is not None:
            self.image = create_bubble_surface(color_idx=color_idx)
        else:
            self.image = None
    
    def get_grid_position(self):
        offset_x = BUBBLE_RADIUS * 2 if self.row % 2 == 1 else 0
        grid_x = self.col * BUBBLE_RADIUS * 2 + BUBBLE_RADIUS + offset_x
        grid_y = self.row * int(BUBBLE_RADIUS * math.sqrt(3)) + BUBBLE_RADIUS + GRID_TOP
        return grid_x, grid_y
    
    def set_grid_position(self):
        self.x, self.y = self.get_grid_position()
    
    def shoot(self, angle):
        rad = math.radians(angle - 90)
        self.vx = math.cos(rad) * BUBBLE_SPEED
        self.vy = math.sin(rad) * BUBBLE_SPEED
        self.is_flying = True
    
    def update(self):
        if self.is_flying:
            self.x += self.vx
            self.y += self.vy
            
            if self.x - BUBBLE_RADIUS <= 0:
                self.x = BUBBLE_RADIUS
                self.vx = abs(self.vx)
            elif self.x + BUBBLE_RADIUS >= SCREEN_WIDTH:
                self.x = SCREEN_WIDTH - BUBBLE_RADIUS
                self.vx = -abs(self.vx)
            
            self.rotation += 5
        
        elif self.is_falling:
            self.y += self.fall_speed
            self.fall_speed += 0.2
            self.rotation += 10
    
    def check_collision(self, other):
        dx = self.x - other.x
        dy = self.y - other.y
        distance = math.sqrt(dx * dx + dy * dy)
        return distance < BUBBLE_RADIUS * 2
    
    def get_neighbors(self):
        neighbors = []
        
        col_offsets_even = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1)]
        col_offsets_odd = [(-1, 0), (1, 0), (0, -1), (0, 1), (1, -1), (1, 1)]
        
        if self.row % 2 == 0:
            offsets = col_offsets_even
        else:
            offsets = col_offsets_odd
        
        for col_offset, row_offset in offsets:
            new_row = self.row + row_offset
            new_col = self.col + col_offset
            if 0 <= new_row < GRID_ROWS and 0 <= new_col < GRID_COLS:
                neighbors.append((new_row, new_col))
        
        return neighbors
    
    def is_connected_to_top(self, grid):
        visited = set()
        queue = [(self.row, self.col)]
        visited.add((self.row, self.col))
        
        while queue:
            row, col = queue.pop(0)
            if row == 0:
                return True
            
            bubble = grid[row][col]
            if bubble:
                for neighbor_row, neighbor_col in bubble.get_neighbors():
                    if (neighbor_row, neighbor_col) not in visited:
                        neighbor = grid[neighbor_row][neighbor_col]
                        if neighbor:
                            visited.add((neighbor_row, neighbor_col))
                            queue.append((neighbor_row, neighbor_col))
        
        return False
    
    def matches_color(self, other):
        if self.special == SPECIAL_RAINBOW or other.special == SPECIAL_RAINBOW:
            return True
        
        if self.special == SPECIAL_BOMB or other.special == SPECIAL_BOMB:
            return True
        
        if self.special == SPECIAL_CHAIN or other.special == SPECIAL_CHAIN:
            if self.special == SPECIAL_CHAIN and self.chain_broken:
                return self.color_idx == other.color_idx
            if other.special == SPECIAL_CHAIN and other.chain_broken:
                return self.color_idx == other.color_idx
            return False
        
        return self.color_idx == other.color_idx
    
    def draw(self, surface):
        if self.image:
            rotated_image = pygame.transform.rotate(self.image, self.rotation)
            rect = rotated_image.get_rect(center=(self.x, self.y))
            surface.blit(rotated_image, rect.topleft)

class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(2, 6)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.life = random.randint(20, 40)
        self.size = random.randint(2, 5)
    
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.1
        self.life -= 1
    
    def draw(self, surface):
        if self.life > 0:
            alpha = int((self.life / 40) * 255)
            temp_surface = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
            pygame.draw.circle(temp_surface, (*self.color, alpha), (self.size, self.size), self.size)
            surface.blit(temp_surface, (self.x - self.size, self.y - self.size))
