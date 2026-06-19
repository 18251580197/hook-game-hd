"""HUD - 游戏内界面"""
import pygame
from settings import SCREEN_WIDTH, SCREEN_HEIGHT

class HUD:
    def __init__(self, game):
        self.game = game
        
    def render(self, screen):
        for i, player in enumerate(self.game.players):
            if player.dead and player.death_timer <= 0:
                continue
            
            # 血条
            bar_w = 300
            bar_h = 20
            bx = 20
            by = 20
            
            # 背景
            pygame.draw.rect(screen, (40, 40, 40), (bx, by, bar_w, bar_h))
            pygame.draw.rect(screen, (80, 80, 80), (bx, by, bar_w, bar_h), 2)
            
            # 血量
            hp_pct = player.health / player.max_health
            if hp_pct > 0.5:
                hp_color = (50, 200, 50)
            elif hp_pct > 0.25:
                hp_color = (200, 200, 50)
            else:
                hp_color = (200, 50, 50)
            
            pygame.draw.rect(screen, hp_color, (bx + 2, by + 2, int((bar_w - 4) * hp_pct), bar_h - 4))
            
            # 角色名和血量数值
            font = pygame.font.Font(None, 24)
            
            name_colors = [(50, 180, 50), (200, 50, 50), (200, 200, 50), (255, 150, 200), (100, 100, 200)]
            char_name = player.char_data["name"]
            
            name_surf = font.render(char_name, True, name_colors[min(player.char_index, 4)])
            screen.blit(name_surf, (bx, by - 20))
            
            hp_text = font.render(f"{max(0, player.health)}/{player.max_health}", True, (255, 255, 255))
            screen.blit(hp_text, (bx + bar_w + 10, by + 2))
        
        # 连击显示
        if self.game.combo > 0:
            font_large = pygame.font.Font(None, 48)
            combo_text = font_large.render(f"{self.game.combo} COMBO!", True, (255, 215, 0))
            cx = SCREEN_WIDTH // 2 - combo_text.get_width() // 2
            cy = 100
            screen.blit(combo_text, (cx, cy))
        
        # 分数
        font_medium = pygame.font.Font(None, 32)
        score_text = font_medium.render(f"SCORE: {self.game.score}", True, (255, 255, 255))
        screen.blit(score_text, (SCREEN_WIDTH - score_text.get_width() - 20, 15))
        
        # 命数
        lives_text = font_medium.render(f"LIVES: {self.game.lives}", True, (255, 100, 100))
        screen.blit(lives_text, (SCREEN_WIDTH - lives_text.get_width() - 20, 45))
        
        # 关卡进度条
        if self.game.stage_manager:
            sm = self.game.stage_manager
            stage = sm.stages[sm.current_stage]
            progress = min(1.0, self.game.camera.x / stage["level_len"])
            prog_w = 200
            prog_h = 6
            px = SCREEN_WIDTH // 2 - prog_w // 2
            py = 55
            pygame.draw.rect(screen, (40, 40, 40), (px, py, prog_w, prog_h))
            pygame.draw.rect(screen, (100, 200, 255), (px, py, int(prog_w * progress), prog_h))
