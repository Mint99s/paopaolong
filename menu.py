# -*- coding: utf-8 -*-
import pygame
import math
import random
from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, GRAY, DARK_GRAY, LIGHT_GRAY,
    BUBBLE_COLORS, BUBBLE_RADIUS, YELLOW, RED, GREEN, BACKGROUND_COLOR
)
from utils import draw_button, draw_text, create_background_surface
from bubble import Bubble

class Menu:
    def __init__(self):
        self.background = create_background_surface()
        self.title = "泡泡龙"
        self.buttons = []
        self.animation_bubbles = []
        self.animation_timer = 0
        
        self._create_animation_bubbles()
    
    def _create_animation_bubbles(self):
        for _ in range(15):
            x = random.randint(BUBBLE_RADIUS, SCREEN_WIDTH - BUBBLE_RADIUS)
            y = random.randint(BUBBLE_RADIUS, SCREEN_HEIGHT - BUBBLE_RADIUS)
            color_idx = random.choice(range(len(BUBBLE_COLORS)))
            
            bubble = Bubble(color_idx=color_idx)
            bubble.x = x
            bubble.y = y
            bubble.vx = random.uniform(-1, 1)
            bubble.vy = random.uniform(-1, 1)
            
            self.animation_bubbles.append(bubble)
    
    def update_animation(self):
        self.animation_timer += 0.02
        
        for bubble in self.animation_bubbles:
            bubble.x += bubble.vx
            bubble.y += bubble.vy
            bubble.rotation += 1
            
            if bubble.x - BUBBLE_RADIUS <= 0 or bubble.x + BUBBLE_RADIUS >= SCREEN_WIDTH:
                bubble.vx *= -1
            if bubble.y - BUBBLE_RADIUS <= 0 or bubble.y + BUBBLE_RADIUS >= SCREEN_HEIGHT:
                bubble.vy *= -1
    
    def draw(self, surface, mouse_pos):
        surface.blit(self.background, (0, 0))
        
        for bubble in self.animation_bubbles:
            bubble.draw(surface)
        
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 120))
        surface.blit(overlay, (0, 0))
        
        title_size = 80
        title_y = 120 + int(math.sin(self.animation_timer * 2) * 10)
        
        draw_text(surface, self.title, SCREEN_WIDTH // 2, title_y, title_size, YELLOW, center=True)
        
        subtitle = "经典消除游戏"
        draw_text(surface, subtitle, SCREEN_WIDTH // 2, title_y + 80, 28, LIGHT_GRAY, center=True)
        
        button_width = 200
        button_height = 60
        button_x = (SCREEN_WIDTH - button_width) // 2
        
        start_y = 280
        start_rect = draw_button(
            surface, "开始游戏", button_x, start_y,
            button_width, button_height,
            (50, 150, 50), (80, 180, 80),
            mouse_pos
        )
        
        help_y = start_y + button_height + 30
        help_rect = draw_button(
            surface, "游戏说明", button_x, help_y,
            button_width, button_height,
            (50, 100, 180), (80, 130, 210),
            mouse_pos
        )
        
        quit_y = help_y + button_height + 30
        quit_rect = draw_button(
            surface, "退出游戏", button_x, quit_y,
            button_width, button_height,
            (180, 50, 50), (210, 80, 80),
            mouse_pos
        )
        
        self.buttons = [
            ("start", start_rect),
            ("help", help_rect),
            ("quit", quit_rect)
        ]
        
        draw_text(surface, "版本 1.0", SCREEN_WIDTH - 100, SCREEN_HEIGHT - 30, 20, GRAY)
        
        return self.buttons
    
    def handle_click(self, mouse_pos):
        for action, rect in self.buttons:
            if rect.collidepoint(mouse_pos):
                return action
        return None


class HelpScreen:
    def __init__(self):
        self.background = create_background_surface()
    
    def draw(self, surface, mouse_pos):
        surface.blit(self.background, (0, 0))
        
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        surface.blit(overlay, (0, 0))
        
        draw_text(surface, "游戏说明", SCREEN_WIDTH // 2, 60, 48, YELLOW, center=True)
        
        instructions = [
            ("基本操作:", WHITE),
            ("  鼠标移动 - 调整发射角度", LIGHT_GRAY),
            ("  鼠标左键 - 发射泡泡", LIGHT_GRAY),
            ("  空格键 - 交换当前/下一个泡泡", LIGHT_GRAY),
            ("", WHITE),
            ("游戏规则:", WHITE),
            ("  三个或以上同色泡泡相连即可消除", LIGHT_GRAY),
            ("  消除后悬空的泡泡会自动掉落", LIGHT_GRAY),
            ("  泡泡堆到屏幕底部则游戏结束", LIGHT_GRAY),
            ("", WHITE),
            ("特殊泡泡:", WHITE),
        ]
        
        y_start = 140
        line_spacing = 35
        
        for i, (text, color) in enumerate(instructions):
            draw_text(surface, text, 60, y_start + i * line_spacing, 24, color)
        
        special_y = y_start + len(instructions) * line_spacing + 20
        
        special_info = [
            ("炸弹泡泡", "消除周围大片区域", RED),
            ("彩虹泡泡", "匹配任意颜色的泡泡", YELLOW),
            ("锁链泡泡", "需要两个同色相邻才能解锁", LIGHT_GRAY),
        ]
        
        for i, (name, desc, color) in enumerate(special_info):
            pygame.draw.circle(surface, color, (90, special_y + i * 40 + 15), 12)
            pygame.draw.circle(surface, DARK_GRAY, (90, special_y + i * 40 + 15), 12, 2)
            
            draw_text(surface, f"{name} - {desc}", 120, special_y + i * 40, 24, LIGHT_GRAY)
        
        button_width = 200
        button_height = 60
        button_x = (SCREEN_WIDTH - button_width) // 2
        button_y = SCREEN_HEIGHT - 120
        
        back_rect = draw_button(
            surface, "返回菜单", button_x, button_y,
            button_width, button_height,
            (100, 100, 100), (130, 130, 130),
            mouse_pos
        )
        
        return back_rect
    
    def handle_click(self, mouse_pos, back_rect):
        if back_rect.collidepoint(mouse_pos):
            return "back"
        return None
