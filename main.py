# -*- coding: utf-8 -*-
import pygame
import sys
from constants import SCREEN_WIDTH, SCREEN_HEIGHT, FPS

pygame.init()

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("泡泡龙 - 经典消除游戏")

clock = pygame.time.Clock()

from menu import Menu, HelpScreen
from game_manager import GameManager

STATE_MENU = "menu"
STATE_PLAYING = "playing"
STATE_HELP = "help"
STATE_PAUSED = "paused"

def main():
    current_state = STATE_MENU
    
    menu = Menu()
    help_screen = HelpScreen()
    game_manager = None
    
    mouse_pos = (0, 0)
    
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            elif event.type == pygame.MOUSEMOTION:
                mouse_pos = event.pos
                
                if current_state == STATE_PLAYING and game_manager:
                    game_manager.handle_event(event)
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if current_state == STATE_MENU:
                    action = menu.handle_click(mouse_pos)
                    if action == "start":
                        game_manager = GameManager()
                        game_manager.start_game()
                        current_state = STATE_PLAYING
                    elif action == "help":
                        current_state = STATE_HELP
                    elif action == "quit":
                        pygame.quit()
                        sys.exit()
                
                elif current_state == STATE_HELP:
                    help_rect = help_screen.draw(screen, mouse_pos)
                    action = help_screen.handle_click(mouse_pos, help_rect)
                    if action == "back":
                        current_state = STATE_MENU
                
                elif current_state == STATE_PLAYING and game_manager:
                    if game_manager.game_over or game_manager.game_won:
                        game_manager = GameManager()
                        if game_manager.game_won:
                            game_manager.level += 1
                        game_manager.start_game()
                    else:
                        game_manager.handle_event(event)
            
            elif event.type == pygame.KEYDOWN:
                if current_state == STATE_PLAYING and game_manager:
                    game_manager.handle_event(event)
                
                if event.key == pygame.K_ESCAPE:
                    if current_state == STATE_PLAYING:
                        current_state = STATE_MENU
                    elif current_state == STATE_HELP:
                        current_state = STATE_MENU
        
        screen.fill((0, 0, 0))
        
        if current_state == STATE_MENU:
            menu.update_animation()
            menu.draw(screen, mouse_pos)
        
        elif current_state == STATE_HELP:
            help_screen.draw(screen, mouse_pos)
        
        elif current_state == STATE_PLAYING and game_manager:
            game_manager.update()
            game_manager.draw(screen)
        
        pygame.display.flip()
        
        clock.tick(FPS)

if __name__ == "__main__":
    main()
