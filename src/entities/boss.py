"""Boss - 铁钩船长"""
import pygame
import random
from entities.entity import Entity
from engine.physics import Physics
from engine.particles import DeathEffect
from settings import *

class Boss(Entity):
    def __init__(self, game, x, y):
        super().__init__(game, x, y, 80, 140)
        
        self.health = 300
        self.max_health = 300
        self.speed = 2.5
        self.attack_damage = 15
        self.point_value = 5000
        self.anim_speed = 10
        
        self.phase = 1          # 阶段1/2/3
        self.attack_pattern = 0
        self.pattern_timer = 0
        self.attack_cooldown = 0
        self.charge_dir = 0
        self.is_charging = False
        self.summon_timer = 0
        self.name = "铁钩船长"
        
    def update(self, dt):
        super().update(dt)
        if self.dead:
            if self.death_timer > 0:
                if self.death_timer % 4 == 0:
                    self.game._spawn_hit_effect(
                        self.x + random.randint(0, self.width),
                        self.y + random.randint(0, self.height)
                    )
            return
        
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        
        # 阶段转换
        hp_ratio = self.health / self.max_health
        if hp_ratio < 0.3:
            self.phase = 3
        elif hp_ratio < 0.6:
            self.phase = 2
        
        Physics.apply_gravity(self)
        Physics.move(self, ground_y=530)
        
        # AI
        self._update_boss_ai()
        
        # 动画
        if self.attacking:
            self.set_anim("attack1")
        elif abs(self.vx) > 1:
            self.set_anim("walk")
        else:
            self.set_anim("idle")
    
    def _update_boss_ai(self):
        target = None
        min_dist = float('inf')
        for p in self.game.players:
            if not p.dead:
                d = abs(self.x - p.x)
                if d < min_dist:
                    min_dist = d
                    target = p
        
        if not target:
            return
        
        self.facing_right = target.x > self.x
        self.pattern_timer -= 1
        
        if self.pattern_timer <= 0:
            self.attack_pattern = random.randint(0, min(2 + self.phase, 4))
            self.pattern_timer = random.randint(60, 120)
        
        if self.is_charging:
            # 冲锋中
            self.vx = self.charge_dir * 8
            self.attacking = True
            self.attack_timer = 5
            self.can_hit = True
            self.is_charging = False  # 持续冲锋靠pattern_timer控制
            return
        
        if self.attack_pattern == 0:
            # 接近玩家
            if min_dist > 80:
                self.vx = self.speed * (1 if self.facing_right else -1)
            else:
                self.vx = 0
                if self.attack_cooldown <= 0:
                    self._hook_attack()
        
        elif self.attack_pattern == 1:
            # 冲锋攻击
            self.charge_dir = 1 if self.facing_right else -1
            self.vx = self.charge_dir * 12
            self.attacking = True
            self.attack_timer = 10
            self.can_hit = True
            self.attack_cooldown = 30
        
        elif self.attack_pattern == 2 and self.phase >= 2:
            # 铁钩挥击（大范围）
            self.vx = 0
            if self.attack_cooldown <= 0:
                self.attack_range = 150
                self.attacking = True
                self.attack_timer = 25
                self.can_hit = True
                self.attack_damage = 20
                self.attack_cooldown = 60
        
        elif self.attack_pattern == 3 and self.phase >= 3:
            # 召唤小兵
            if self.summon_timer <= 0:
                self._summon_enemies()
                self.summon_timer = 180
            self.vx = 0
        
        elif self.attack_pattern == 4 and self.phase >= 3:
            # 旋风攻击
            self.vx = 0
            self.attack_range = 180
            self.attacking = True
            self.attack_timer = 30
            self.can_hit = True
            self.attack_damage = 18
    
    def _hook_attack(self):
        self.attacking = True
        self.attack_timer = 15
        self.can_hit = True
        self.attack_damage = 15
        self.attack_range = 100
        self.attack_cooldown = 40
    
    def _summon_enemies(self):
        from entities.enemy import Enemy
        for _ in range(3):
            ex = self.x + random.randint(-200, 200)
            ex = max(0, min(ex, 3000))
            enemy = Enemy(self.game, ex, 300, random.choice(["pirate", "swordsman"]))
            self.game.enemies.append(enemy)
    
    def render(self, screen, camera):
        if self.dead and self.death_timer <= 0:
            return
        
        sx, sy = camera.apply(self.x, self.y)
        
        # Boss 铁钩船长 - 程序绘制高清版
        s = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        # 身体（暗红外套）
        pygame.draw.ellipse(s, (120, 20, 20), (5, 25, self.width-10, 70))
        # 头
        pygame.draw.circle(s, (255, 200, 150), (self.width//2, 18), 22)
        # 假发（白色卷发）
        pygame.draw.ellipse(s, (220, 220, 220), (15, 0, self.width-30, 15))
        # 三角帽
        pygame.draw.polygon(s, (30, 30, 30), [(5, 5), (self.width//2, -10), (self.width-5, 5)])
        # 眼睛（凶狠）
        pygame.draw.circle(s, (255, 255, 255), (self.width//2 - 8, 18), 5)
        pygame.draw.circle(s, (255, 255, 255), (self.width//2 + 8, 18), 5)
        pygame.draw.circle(s, (0, 0, 0), (self.width//2 - 8, 18), 3)
        pygame.draw.circle(s, (0, 0, 0), (self.width//2 + 8, 18), 3)
        # 胡子
        pygame.draw.arc(s, (80, 80, 80), (10, 22, self.width-20, 15), 0, 3.14, 3)
        # 铁钩手
        if self.attacking:
            if self.facing_right:
                pygame.draw.line(s, (180, 180, 180), (self.width-5, 40), (self.width+40, 25), 5)
                pygame.draw.circle(s, (150, 150, 150), (self.width+40, 25), 6)
            else:
                pygame.draw.line(s, (180, 180, 180), (5, 40), (-40, 25), 5)
                pygame.draw.circle(s, (150, 150, 150), (-40, 25), 6)
        else:
            # 铁钩（钩子形状）
            if self.facing_right:
                pygame.draw.line(s, (180, 180, 180), (self.width-5, 40), (self.width+15, 40), 4)
                pygame.draw.arc(s, (180, 180, 180), (self.width+15-10, 30, 20, 20), 0, 3.14, 4)
            else:
                pygame.draw.line(s, (180, 180, 180), (5, 40), (-15, 40), 4)
                pygame.draw.arc(s, (180, 180, 180), (-15-10, 30, 20, 20), 0, 3.14, 4)
        # 腿
        pygame.draw.rect(s, (40, 20, 10), (15, 85, 15, 55))
        pygame.draw.rect(s, (40, 20, 10), (self.width-30, 85, 15, 55))
        # 靴子
        pygame.draw.rect(s, (60, 30, 10), (10, 125, 22, 15))
        pygame.draw.rect(s, (60, 30, 10), (self.width-32, 125, 22, 15))
        
        # 闪烁（受伤）
        alpha = 255
        if self.invincible > 0 and (self.invincible // 3) % 2 == 0:
            alpha = 160
            tint = pygame.Surface(s.get_size(), pygame.SRCALPHA)
            tint.fill((255, 50, 50, 80))
            s.blit(tint, (0, 0))
        
        screen.blit(s, (sx, sy))
        
        # Boss 大血条（屏幕上方）
        bar_w = 400
        bar_h = 20
        bx = (SCREEN_WIDTH - bar_w) // 2
        by = 15
        pygame.draw.rect(screen, (40, 40, 40), (bx, by, bar_w, bar_h))
        pygame.draw.rect(screen, (40, 40, 40), (bx, by, bar_w, bar_h), 2)
        hp_pct = self.health / self.max_health
        hc = (255, 0, 0) if hp_pct < 0.3 else (255, 200, 0) if hp_pct < 0.6 else (0, 200, 0)
        pygame.draw.rect(screen, hc, (bx + 2, by + 2, int((bar_w - 4) * hp_pct), bar_h - 4))
        # Boss 名字
        font = pygame.font.Font(None, 28)
        name_surf = font.render(f"铁钩船长", True, (255, 255, 255))
        screen.blit(name_surf, (bx + bar_w//2 - name_surf.get_width()//2, by - 25))
