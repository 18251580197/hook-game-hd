"""角色选择画面"""
import pygame
from settings import SCREEN_WIDTH, SCREEN_HEIGHT
from entities.player import CHARACTER_DATA

class CharacterSelect:
    def __init__(self, game):
        self.game = game
        self.selected = 0
        self.cursor_blink = 0
        self.confirmed = False
        
        # 角色显示位置
        self.char_positions = []
        for i in range(5):
            cx = 130 + i * 240
            cy = 350
            self.char_positions.append((cx, cy))
        
        # 角色描述
        self.descriptions = [
            "均衡型战士，攻守兼备",
            "双刀快攻，高连击频率",
            "杂耍远程，特殊飞镖攻击",
            "身法灵活，五段超长连击",
            "重装力量，一击必杀的霸气"
        ]
        
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                self.selected = (self.selected - 1) % 5
            elif event.key == pygame.K_RIGHT:
                self.selected = (self.selected + 1) % 5
            elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                self.confirmed = True
                self.game.start_game(self.selected)
    
    def update(self, dt):
        self.cursor_blink += 1
    
    def render(self, screen):
        # 背景
        for i in range(SCREEN_HEIGHT):
            r = int(15 + i / SCREEN_HEIGHT * 10)
            g = int(15 + i / SCREEN_HEIGHT * 20)
            b = int(40 + i / SCREEN_HEIGHT * 30)
            pygame.draw.line(screen, (r, g, b), (0, i), (SCREEN_WIDTH, i))
        
        font_large = pygame.font.Font(None, 60)
        font_medium = pygame.font.Font(None, 36)
        font_small = pygame.font.Font(None, 24)
        
        # 标题
        title = font_large.render("选择角色", True, (255, 215, 0))
        tx = SCREEN_WIDTH // 2 - title.get_width() // 2
        screen.blit(title, (tx, 50))
        
        # 角色列表
        char_names = ["彼得潘", "双刀 Ace", "小丑 Rufio", "娃娃 Pockets", "胖子 Thudbutt"]
        colors = [(50, 180, 50), (200, 50, 50), (200, 200, 50), (255, 150, 200), (100, 100, 200)]
        
        for i, (cx, cy) in enumerate(self.char_positions):
            is_selected = i == self.selected
            
            # 角色卡片背景
            card_w, card_h = 180, 250
            card_x = cx - card_w // 2
            card_y = cy - 30
            
            if is_selected:
                # 选中状态 - 金色边框
                pygame.draw.rect(screen, (255, 215, 0), (card_x - 4, card_y - 4, card_w + 8, card_h + 8), 4)
                pygame.draw.rect(screen, (50, 50, 80), (card_x, card_y, card_w, card_h))
            else:
                pygame.draw.rect(screen, (30, 30, 50), (card_x, card_y, card_w, card_h))
                pygame.draw.rect(screen, (80, 80, 100), (card_x, card_y, card_w, card_h), 2)
            
            # 角色名
            name_color = (255, 215, 0) if is_selected else (200, 200, 200)
            name_surf = font_medium.render(char_names[i], True, name_color)
            nx = card_x + card_w // 2 - name_surf.get_width() // 2
            screen.blit(name_surf, (nx, card_y + 10))
            
            # 角色像素头像（简单绘制）
            avatar_y = card_y + 55
            self._draw_avatar(screen, card_x + card_w // 2, avatar_y, i, colors[i], is_selected)
            
            # 角色属性（在卡片底部）
            data = CHARACTER_DATA[i]
            stats = [
                f"速度: {'★' * int(data['speed'] * 2 // 3)}",
                f"血量: {data['health']}",
                f"攻击: {data['attack_damage']}",
            ]
            for si, stat in enumerate(stats):
                stat_surf = font_small.render(stat, True, (180, 180, 180))
                sx = card_x + 10
                sy = card_y + 200 + si * 20
                screen.blit(stat_surf, (sx, sy))
        
        # 选中角色详情
        cx, cy = self.char_positions[self.selected]
        desc = font_small.render(self.descriptions[self.selected], True, (200, 200, 200))
        dx = SCREEN_WIDTH // 2 - desc.get_width() // 2
        screen.blit(desc, (dx, 550))
        
        # 操作提示
        tips = font_small.render("← → 选择角色    Enter 确认    Z 攻击    X 必杀    ↑ 跳跃", True, (150, 150, 150))
        screen.blit(tips, (SCREEN_WIDTH // 2 - tips.get_width() // 2, SCREEN_HEIGHT - 40))
    
    def _draw_avatar(self, screen, cx, cy, char_idx, color, selected):
        """绘制角色头像"""
        size = 30 if selected else 25
        
        # 身体
        body_rect = pygame.Rect(cx - size//2, cy + size//2 - 5, size, int(size * 1.5))
        pygame.draw.ellipse(screen, color, body_rect)
        
        # 头
        pygame.draw.circle(screen, (255, 220, 180), (cx, cy), size // 2)
        
        # 装饰（武器）
        if char_idx == 0:  # 彼得潘 - 剑
            pygame.draw.line(screen, (200, 200, 200), (cx + size//2, cy + size//2), (cx + size, cy - size//2), 3)
        elif char_idx == 1:  # Ace - 双刀
            pygame.draw.line(screen, (200, 200, 200), (cx - size//2, cy + size//2), (cx - size, cy - size//4), 2)
            pygame.draw.line(screen, (200, 200, 200), (cx + size//2, cy + size//2), (cx + size, cy - size//4), 2)
        elif char_idx == 2:  # Rufio - 帽子
            pygame.draw.ellipse(screen, (200, 0, 0), (cx - size//2, cy - size//2 - 3, size, size//2))
        elif char_idx == 3:  # Pockets - 蝴蝶结
            pygame.draw.circle(screen, (255, 100, 200), (cx, cy - size//2 - 2), 4)
        elif char_idx == 4:  # Thudbutt - 大肚子
            pygame.draw.ellipse(screen, color, (cx - size//2 - 5, cy + size//2, size + 10, int(size * 0.8)))
