# -*- coding: utf-8 -*-
import pygame
import math
import random
from constants import (
    SHOOTER_X, SHOOTER_Y, BUBBLE_RADIUS, BUBBLE_COLORS,
    MIN_ANGLE, MAX_ANGLE, SPECIAL_BOMB, SPECIAL_RAINBOW, SPECIAL_CHAIN,
    SCREEN_WIDTH
)
from utils import create_shooter_surface
from bubble import Bubble

class Shooter:
    def __init__(self):
        self.x = SHOOTER_X
        self.y = SHOOTER_Y
        self.angle = 90
        self.current_bubble = None
        self.next_bubble = None
        self.image = create_shooter_surface()
        self.special_chance = 0.05
    
    def generate_bubble(self, available_colors=None):
        if available_colors is None:
            available_colors = list(range(len(BUBBLE_COLORS)))
        
        if random.random() < self.special_chance:
            special_types = [SPECIAL_BOMB, SPECIAL_RAINBOW, SPECIAL_CHAIN]
            special_type = random.choice(special_types)
            bubble = Bubble(special=special_type)
            if special_type == SPECIAL_CHAIN:
                bubble.color_idx = random.choice(available_colors)
                bubble.image = None
                bubble.image = self._create_chain_bubble_surface(bubble.color_idx)
        else:
            color_idx = random.choice(available_colors)
            bubble = Bubble(color_idx=color_idx)
        
        return bubble
    
    def _create_chain_bubble_surface(self, color_idx):
        from utils import create_bubble_surface
        import pygame
        
        base_surface = create_bubble_surface(color_idx=color_idx)
        size = base_surface.get_size()
        surface = pygame.Surface(size, pygame.SRCALPHA)
        surface.blit(base_surface, (0, 0))
        
        center_x = size[0] // 2
        center_y = size[1] // 2
        
        from constants import DARK_GRAY
        for link_y in range(center_y - 8, center_y + 12, 8):
            pygame.draw.arc(surface, DARK_GRAY, (center_x - 6, link_y - 4, 12, 8), 0, math.pi, 3)
            pygame.draw.arc(surface, DARK_GRAY, (center_x - 6, link_y, 12, 8), math.pi, 2 * math.pi, 3)
        
        return surface
    
    def load_bubbles(self, available_colors=None):
        if self.current_bubble is None:
            self.current_bubble = self.generate_bubble(available_colors)
        if self.next_bubble is None:
            self.next_bubble = self.generate_bubble(available_colors)
        
        if self.current_bubble:
            self.current_bubble.x = self.x
            self.current_bubble.y = self.y
    
    def swap_bubbles(self):
        if self.current_bubble and self.next_bubble:
            self.current_bubble, self.next_bubble = self.next_bubble, self.current_bubble
            if self.current_bubble:
                self.current_bubble.x = self.x
                self.current_bubble.y = self.y
    
    def shoot(self):
        if self.current_bubble and not self.current_bubble.is_flying:
            bubble = self.current_bubble
            bubble.shoot(self.angle)
            self.current_bubble = self.next_bubble
            self.next_bubble = None
            if self.current_bubble:
                self.current_bubble.x = self.x
                self.current_bubble.y = self.y
            return bubble
        return None
    
    def update_angle(self, mouse_pos):
        mouse_x, mouse_y = mouse_pos
        dx = mouse_x - self.x
        dy_flipped = self.y - mouse_y
        
        angle = math.degrees(math.atan2(dy_flipped, dx))
        
        if angle < 0:
            angle += 360
        
        if angle >= 180 and angle <= 360:
            if angle > 270:
                angle = MIN_ANGLE
            else:
                angle = MAX_ANGLE
        
        self.angle = max(MIN_ANGLE, min(MAX_ANGLE, angle))
    
    def draw(self, surface):
        rotated_image = pygame.transform.rotate(self.image, self.angle - 90)
        rect = rotated_image.get_rect(center=(self.x, self.y))
        surface.blit(rotated_image, rect.topleft)
        
        if self.current_bubble:
            self.current_bubble.draw(surface)
    
    def draw_next_bubble(self, surface, x, y):
        if self.next_bubble:
            temp_x = self.next_bubble.x
            temp_y = self.next_bubble.y
            self.next_bubble.x = x
            self.next_bubble.y = y
            self.next_bubble.draw(surface)
            self.next_bubble.x = temp_x
            self.next_bubble.y = temp_y
    
    def get_available_colors(self, grid):
        colors = set()
        for row in grid:
            for bubble in row:
                if bubble:
                    if bubble.color_idx is not None:
                        colors.add(bubble.color_idx)
        
        if not colors:
            return list(range(len(BUBBLE_COLORS)))
        
        return list(colors)
