# -*- coding: utf-8 -*-
import pygame
import math
import random
from constants import (
    BUBBLE_RADIUS, BUBBLE_COLORS, SPECIAL_BOMB, SPECIAL_RAINBOW, SPECIAL_CHAIN,
    WHITE, BLACK, GRAY, DARK_GRAY, LIGHT_GRAY, RED, YELLOW, PURPLE,
    SCREEN_WIDTH, SCREEN_HEIGHT, BACKGROUND_COLOR
)

def draw_gradient_circle(surface, center, radius, color, special=None):
    x, y = center
    if special == SPECIAL_BOMB:
        for i in range(radius, 0, -1):
            ratio = i / radius
            if ratio > 0.7:
                c = (int(32 + ratio * 200), int(32 + ratio * 50), int(32 + ratio * 50))
            elif ratio > 0.4:
                c = (int(128), int(32 + ratio * 64), int(32))
            else:
                c = (int(64 + ratio * 64), int(32), int(32))
            pygame.draw.circle(surface, c, center, i)
        
        spark_color = YELLOW
        pygame.draw.circle(surface, spark_color, (x, y - radius + 5), 4)
        pygame.draw.line(surface, spark_color, (x, y - radius + 5), (x, y - radius - 3), 2)
        
    elif special == SPECIAL_RAINBOW:
        colors = BUBBLE_COLORS
        num_colors = len(colors)
        for i in range(radius, 0, -1):
            ratio = i / radius
            color_idx = int((1 - ratio) * num_colors) % num_colors
            base_color = colors[color_idx]
            brightness = int(200 + ratio * 55)
            c = (
                min(255, int(base_color[0] * brightness / 200)),
                min(255, int(base_color[1] * brightness / 200)),
                min(255, int(base_color[2] * brightness / 200))
            )
            pygame.draw.circle(surface, c, center, i)
        
        star_points = []
        for angle in range(0, 360, 72):
            rad = math.radians(angle)
            star_points.append((x + math.cos(rad) * 8, y + math.sin(rad) * 8))
            rad_inner = math.radians(angle + 36)
            star_points.append((x + math.cos(rad_inner) * 4, y + math.sin(rad_inner) * 4))
        pygame.draw.polygon(surface, WHITE, star_points)
        
    elif special == SPECIAL_CHAIN:
        for i in range(radius, 0, -1):
            ratio = i / radius
            c = (
                int(100 + ratio * 80),
                int(150 + ratio * 105),
                int(180 + ratio * 75)
            )
            pygame.draw.circle(surface, c, center, i)
        
        for link_y in range(y - 8, y + 12, 8):
            pygame.draw.arc(surface, DARK_GRAY, (x - 6, link_y - 4, 12, 8), 0, math.pi, 3)
            pygame.draw.arc(surface, DARK_GRAY, (x - 6, link_y, 12, 8), math.pi, 2 * math.pi, 3)
            
    else:
        for i in range(radius, 0, -1):
            ratio = i / radius
            brightness = int(180 + ratio * 75)
            c = (
                min(255, int(color[0] * brightness / 200)),
                min(255, int(color[1] * brightness / 200)),
                min(255, int(color[2] * brightness / 200))
            )
            pygame.draw.circle(surface, c, center, i)
        
        highlight_x = x - radius // 3
        highlight_y = y - radius // 3
        highlight_radius = radius // 4
        pygame.draw.circle(surface, WHITE, (highlight_x, highlight_y), highlight_radius)
    
    pygame.draw.circle(surface, (50, 50, 50), center, radius, 2)

def create_bubble_surface(color_idx=None, special=None):
    size = BUBBLE_RADIUS * 2
    surface = pygame.Surface((size, size), pygame.SRCALPHA)
    
    if special:
        draw_gradient_circle(surface, (BUBBLE_RADIUS, BUBBLE_RADIUS), BUBBLE_RADIUS, WHITE, special)
    elif color_idx is not None and 0 <= color_idx < len(BUBBLE_COLORS):
        draw_gradient_circle(surface, (BUBBLE_RADIUS, BUBBLE_RADIUS), BUBBLE_RADIUS, BUBBLE_COLORS[color_idx])
    
    return surface

def create_shooter_surface():
    width = 60
    height = 100
    surface = pygame.Surface((width, height), pygame.SRCALPHA)
    
    center_x = width // 2
    pygame.draw.rect(surface, DARK_GRAY, (center_x - 12, 0, 24, 50), border_radius=5)
    pygame.draw.rect(surface, GRAY, (center_x - 10, 2, 20, 46), border_radius=4)
    
    pygame.draw.circle(surface, DARK_GRAY, (center_x, 60), 35)
    pygame.draw.circle(surface, GRAY, (center_x, 60), 32)
    pygame.draw.circle(surface, LIGHT_GRAY, (center_x, 60), 25)
    
    pygame.draw.circle(surface, WHITE, (center_x - 10, 50), 5)
    
    return surface

def create_aim_line_surface(angle):
    length = 300
    surface = pygame.Surface((length * 2, length * 2), pygame.SRCALPHA)
    
    rad = math.radians(angle - 90)
    end_x = length + math.cos(rad) * length
    end_y = length + math.sin(rad) * length
    
    pygame.draw.line(surface, (255, 255, 255, 128), (length, length), (end_x, end_y), 3)
    
    dot_spacing = 20
    for i in range(dot_spacing, int(length), dot_spacing):
        dot_x = length + math.cos(rad) * i
        dot_y = length + math.sin(rad) * i
        pygame.draw.circle(surface, (255, 255, 255, 180), (int(dot_x), int(dot_y)), 3)
    
    return surface

def create_background_surface():
    surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    surface.fill(BACKGROUND_COLOR)
    
    for i in range(50):
        x = random.randint(0, SCREEN_WIDTH)
        y = random.randint(0, SCREEN_HEIGHT)
        size = random.randint(1, 3)
        brightness = random.randint(50, 150)
        pygame.draw.circle(surface, (brightness, brightness, brightness + 50), (x, y), size)
    
    pygame.draw.line(surface, GRAY, (0, 50), (SCREEN_WIDTH, 50), 2)
    
    return surface

def create_particle_surface(color, size=4):
    surface = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
    pygame.draw.circle(surface, color, (size, size), size)
    return surface

def get_chinese_font(font_size):
    import os
    font_paths = [
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/simsun.ttc",
        "C:/Windows/Fonts/msyhbd.ttc",
    ]
    
    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                return pygame.font.Font(font_path, font_size)
            except:
                continue
    
    return pygame.font.Font(None, font_size)

def draw_text(surface, text, x, y, font_size=36, color=WHITE, center=False):
    font = get_chinese_font(font_size)
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect()
    
    if center:
        text_rect.center = (x, y)
        surface.blit(text_surface, text_rect)
    else:
        surface.blit(text_surface, (x, y))
    
    return text_rect

def draw_button(surface, text, x, y, width, height, color, hover_color, mouse_pos):
    rect = pygame.Rect(x, y, width, height)
    
    if rect.collidepoint(mouse_pos):
        button_color = hover_color
    else:
        button_color = color
    
    pygame.draw.rect(surface, button_color, rect, border_radius=10)
    pygame.draw.rect(surface, WHITE, rect, 3, border_radius=10)
    
    draw_text(surface, text, x + width // 2, y + height // 2, 36, center=True)
    
    return rect

def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
