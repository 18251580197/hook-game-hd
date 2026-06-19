"""标题画面"""
import pygame
from settings import SCREEN_WIDTH, SCREEN_HEIGHT

class TitleScreen:
    def __init__(self, game):
        self.game = game
        self.timer = 0
        self.title_flash = 0
        
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            self.game.change_state(self.game.STATE_SELECT)
    
    def update(self, dt):
        self.timer += 1
        self.title_flash = (self.timer // 30) % 2
    
    def render(self, screen):
        # 背景渐变
        for i in range(SCREEN_HEIGHT):
            r = int(10 + i / SCREEN_HEIGHT * 20)
            g = int(10 + i / SCREEN_HEIGHT * 30)
            b = int(30 + i / SCREEN_HEIGHT * 40)
            pygame.draw.line(screen, (r, g, b), (0, i), (SCREEN_WIDTH, i))
        
        # 标题
        font_large = pygame.font.Font(None, 80)
        font_medium = pygame.font.Font(None, 40)
        font_small = pygame.font.Font(None, 24)
        
        # 主标题
        title = font_large.render("铁钩船长", True, (255, 215, 0))
        title_shadow = font_large.render("铁钩船长", True, (100, 80, 0))
        tx = SCREEN_WIDTH // 2 - title.get_width() // 2
        screen.blit(title_shadow, (tx + 3, 163))
        screen.blit(title, (tx, 160))
        
        # 副标题
        subtitle = font_medium.render("HOOK  HD", True, (200, 200, 200))
        stx = SCREEN_WIDTH // 2 - subtitle.get_width() // 2
        screen.blit(subtitle, (stx, 240))
        
        # 闪烁提示
        if self.title_flash:
            start_text = font_small.render("按任意键开始游戏", True, (255, 255, 255))
            stx2 = SCREEN_WIDTH // 2 - start_text.get_width() // 2
            screen.blit(start_text, (stx2, 400))
        
        # 版本信息
        ver_text = font_small.render("HD Remaster v1.0", True, (100, 100, 100))
        screen.blit(ver_text, (SCREEN_WIDTH - ver_text.get_width() - 20, SCREEN_HEIGHT - 30))
        
        # 装饰
        self._draw_decoration(screen)
    
    def _draw_decoration(self, screen):
        # 简单的装饰元素
        for i in range(5):
            x = 100 + i * 280
            y = 500 + pygame.math.Vector2(0, 1).rotate(self.timer * 2 + i * 72).y * 20
            # 海盗船装饰
            pygame.draw.circle(screen, (80 + i * 30, 50, 50), (x, int(y)), 10)
