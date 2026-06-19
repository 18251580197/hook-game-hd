"""玩家角色"""
import pygame
from entities.entity import Entity
from engine.physics import Physics
from settings import *

CHARACTER_DATA = {
    0: {  # 彼得潘 — 均衡型
        "name": "彼得潘",
        "speed": 4.5,
        "health": 100,
        "attack_damage": 12,
        "attack_range": 65,
        "combo_damage": [12, 15, 20],
        "anim_speed": 7,
    },
    1: {  # 双刀 Ace — 快速型
        "name": "双刀 Ace",
        "speed": 5.5,
        "health": 80,
        "attack_damage": 8,
        "attack_range": 70,
        "combo_damage": [8, 10, 14, 18],
        "anim_speed": 5,
    },
    2: {  # 小丑 Rufio — 远程型
        "name": "小丑 Rufio",
        "speed": 4.0,
        "health": 90,
        "attack_damage": 10,
        "attack_range": 120,
        "combo_damage": [10, 12, 16],
        "anim_speed": 6,
    },
    3: {  # 娃娃 Pockets — 轻巧型
        "name": "娃娃 Pockets",
        "speed": 5.0,
        "health": 70,
        "attack_damage": 6,
        "attack_range": 50,
        "combo_damage": [6, 8, 10, 12, 15],
        "anim_speed": 5,
    },
    4: {  # 胖子 Thudbutt — 力量型
        "name": "胖子 Thudbutt",
        "speed": 3.0,
        "health": 150,
        "attack_damage": 18,
        "attack_range": 75,
        "combo_damage": [18, 22, 28],
        "anim_speed": 10,
    },
}

class Player(Entity):
    def __init__(self, game, char_index):
        data = CHARACTER_DATA.get(char_index, CHARACTER_DATA[0])
        self.char_index = char_index
        self.char_data = data
        
        super().__init__(game, 200, 400, 60, 120)
        
        self.health = data["health"]
        self.max_health = data["health"]
        self.attack_damage = data["attack_damage"]
        self.attack_range = data["attack_range"]
        self.anim_speed = data["anim_speed"]
        self.speed = data["speed"]
        self.combo_step = 0
        self.combo_damages = data["combo_damage"]
        self.special_cooldown = 0
        
        # 颜色（程序绘制备用）
        self.body_color = [(50,180,50), (200,50,50), (200,200,50), (255,150,200), (100,100,200)][min(char_index, 4)]
        
    def update(self, dt):
        super().update(dt)
        if self.dead:
            return
            
        self._handle_input()
        Physics.apply_gravity(self)
        Physics.move(self, ground_y=540)
        Physics.screen_bounds(self)
        
        # 更新动画
        anim = self._get_anim_state()
        self.set_anim(anim)
        
        # 特殊技能冷却
        if self.special_cooldown > 0:
            self.special_cooldown -= 1
    
    def _handle_input(self):
        inp = self.game.input
        
        # 移动
        if not self.attacking:
            if inp.is_pressed(pygame.K_LEFT):
                self.vx = -self.speed
                self.facing_right = False
            elif inp.is_pressed(pygame.K_RIGHT):
                self.vx = self.speed
                self.facing_right = True
            else:
                self.vx *= 0.8
                if abs(self.vx) < 0.3:
                    self.vx = 0
        
        # 跳跃
        if inp.just_pressed(pygame.K_UP) and self.on_ground:
            self.vy = -10
            self.on_ground = False
        
        # 攻击
        if inp.just_pressed(pygame.K_z) and not self.attacking:
            self._attack()
        
        # 特殊攻击
        if inp.just_pressed(pygame.K_x) and self.special_cooldown <= 0:
            self._special_attack()
    
    def _attack(self):
        self.attacking = True
        self.attack_timer = 15
        self.can_hit = True
        
        # 连击
        self.combo_step = (self.combo_step + 1) % len(self.combo_damages)
        self.attack_damage = self.combo_damages[self.combo_step]
    
    def _special_attack(self):
        """特殊技能"""
        self.attacking = True
        self.attack_timer = 25
        self.can_hit = True
        self.attack_damage = self.attack_damage * 2
        self.attack_range = int(self.attack_range * 1.5)
        self.special_cooldown = 60
        
        # 特殊视觉效果：如果是Rufio（小丑），发射投射物
        if self.char_index == 2:
            from entities.projectile import Projectile
            proj = Projectile(
                self.game, self.x, self.y + self.height // 2,
                8 if self.facing_right else -8, 0,
                self.attack_damage, (200, 200, 50)
            )
            self.game.projectiles.append(proj)
    
    def _get_anim_state(self):
        if self.attacking:
            return "attack1" if self.combo_step % 2 == 0 else "attack2"
        elif not self.on_ground:
            return "jump"
        elif abs(self.vx) > 1:
            return "walk"
        else:
            return "idle"
    
    def render(self, screen, camera):
        if self.dead and self.death_timer <= 0:
            return
        
        sx, sy = camera.apply(self.x, self.y)
        
        # 闪烁效果（无敌时）
        if self.invincible > 0 and (self.invincible // 3) % 2 == 0:
            alpha = 128
        else:
            alpha = 255
        
        # 尝试从 sprite sheet 渲染
        frames = self.game.assets.get_frames(self.char_index, self.current_anim)
        if frames:
            frame = frames[min(self.anim_frame % len(frames), len(frames) - 1)]
            frame = frame.copy()
            if alpha < 255:
                frame.set_alpha(alpha)
            if not self.facing_right:
                frame = pygame.transform.flip(frame, True, False)
            screen.blit(frame, (sx - 6, sy - 4))
        else:
            # 程序绘制备用
            self._draw_fallback(screen, sx, sy, alpha)
        
        # 调试：显示攻击框
        # if self.attacking:
        #     ar = self.attack_rect()
        #     asx, asy = camera.apply(ar[0], ar[1])
        #     pygame.draw.rect(screen, (255,0,0,128), (asx, asy, ar[2], ar[3]), 2)
    
    def _draw_fallback(self, screen, sx, sy, alpha=255):
        """程序化绘制角色（无 sprite sheet 时的备用方案）"""
        c = self.body_color
        s = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        if self.current_anim == "idle":
            # 身体
            pygame.draw.ellipse(s, (*c, alpha), (10, 30, 40, 60))
            # 头
            pygame.draw.circle(s, (255, 220, 180, alpha), (30, 20), 18)
            # 腿
            pygame.draw.rect(s, (80, 40, 20, alpha), (15, 85, 12, 35))
            pygame.draw.rect(s, (80, 40, 20, alpha), (33, 85, 12, 35))
            # 武器
            if self.attacking:
                if self.facing_right:
                    pygame.draw.line(s, (200, 200, 200, alpha), (45, 35), (70, 25), 4)
                else:
                    pygame.draw.line(s, (200, 200, 200, alpha), (15, 35), (-10, 25), 4)
        elif self.current_anim == "walk":
            offset = int(self.anim_frame % 4) - 2
            pygame.draw.ellipse(s, (*c, alpha), (10, 30, 40, 60))
            pygame.draw.circle(s, (255, 220, 180, alpha), (30, 20), 18)
            pygame.draw.rect(s, (80, 40, 20, alpha), (15 + offset, 85, 12, 35))
            pygame.draw.rect(s, (80, 40, 20, alpha), (33 - offset, 85, 12, 35))
        elif self.current_anim == "jump":
            pygame.draw.ellipse(s, (*c, alpha), (10, 30, 40, 60))
            pygame.draw.circle(s, (255, 220, 180, alpha), (30, 20), 18)
            pygame.draw.rect(s, (80, 40, 20, alpha), (18, 70, 12, 25))
            pygame.draw.rect(s, (80, 40, 20, alpha), (30, 70, 12, 25))
        
        screen.blit(s, (sx, sy))
    
    def take_damage(self, damage, attacker=None):
        super().take_damage(damage, attacker)
        self.set_anim("hurt")
