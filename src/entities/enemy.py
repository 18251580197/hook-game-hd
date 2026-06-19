"""敌人"""
import pygame
import random
from entities.entity import Entity
from engine.physics import Physics
from settings import *

ENEMY_TYPES = {
    "pirate": {       # 海盗喽啰
        "name": "海盗喽啰",
        "health": 30,
        "speed": 1.5,
        "damage": 5,
        "color": (180, 50, 50),
        "width": 50,
        "height": 100,
        "point_value": 100,
    },
    "swordsman": {    # 海盗剑客
        "name": "海盗剑客",
        "health": 50,
        "speed": 2.0,
        "damage": 8,
        "color": (150, 50, 150),
        "width": 55,
        "height": 105,
        "point_value": 200,
    },
    "fatpirate": {    # 海盗胖子
        "name": "海盗胖子",
        "health": 80,
        "speed": 1.0,
        "damage": 12,
        "color": (100, 70, 50),
        "width": 65,
        "height": 100,
        "point_value": 300,
    },
}

class Enemy(Entity):
    def __init__(self, game, x, y, enemy_type="pirate"):
        data = ENEMY_TYPES[enemy_type]
        super().__init__(game, x, y, data["width"], data["height"])
        
        self.enemy_type = enemy_type
        self.data = data
        self.health = data["health"]
        self.max_health = data["health"]
        self.speed = data["speed"]
        self.attack_damage = data["damage"]
        self.color = data["color"]
        self.point_value = data["point_value"]
        self.anim_speed = 10
        
        self.attack_cooldown = 0
        self.aggro_range = 400
        self.attack_range = 70
        self.patrol_dir = random.choice([-1, 1])
        self.state_timer = random.randint(30, 90)
        self.state = "idle"
        
    def update(self, dt):
        super().update(dt)
        if self.dead:
            if self.death_timer > 0 and self.death_timer % 5 == 0:
                self.game._spawn_hit_effect(
                    self.x + random.randint(0, self.width),
                    self.y + random.randint(0, self.height)
                )
            return
        
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        
        Physics.apply_gravity(self)
        Physics.move(self, ground_y=540)
        
        # AI
        self._update_ai()
        
        # 动画状态
        anim = self._get_anim()
        self.set_anim(anim)
    
    def _update_ai(self):
        # 找最近的玩家
        target = None
        min_dist = float('inf')
        for p in self.game.players:
            if not p.dead:
                d = abs(self.x - p.x)
                if d < min_dist:
                    min_dist = d
                    target = p
        
        self.state_timer -= 1
        
        if target and min_dist < self.aggro_range:
            # 追击模式
            self.facing_right = target.x > self.x
            
            if min_dist > self.attack_range:
                self.state = "chase"
                self.vx = self.speed * (1 if self.facing_right else -1)
            else:
                # 攻击模式
                self.state = "attack"
                self.vx = 0
                if self.attack_cooldown <= 0 and not self.attacking:
                    self._do_attack()
        else:
            # 巡逻模式
            self.state = "patrol"
            self.vx = self.speed * 0.5 * self.patrol_dir
            if self.state_timer <= 0:
                self.patrol_dir *= -1
                self.state_timer = random.randint(60, 120)
            self.facing_right = self.vx > 0
    
    def _do_attack(self):
        self.attacking = True
        self.attack_timer = 20
        self.can_hit = True
        self.attack_cooldown = random.randint(30, 60)
    
    def _get_anim(self):
        if self.attacking:
            return "attack1"
        elif abs(self.vx) > 0.5:
            return "walk"
        else:
            return "idle"
    
    def render(self, screen, camera):
        if self.dead and self.death_timer <= 0:
            return
        
        sx, sy = camera.apply(self.x, self.y)
        c = self.color
        
        # 闪烁（受伤时）
        alpha = 255
        if self.invincible > 0:
            if (self.invincible // 3) % 2 == 0:
                alpha = 150
        
        s = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        if self.enemy_type == "pirate":
            # 海盗喽啰 - 简单人物形状
            pygame.draw.ellipse(s, (*c, alpha), (5, 20, self.width-10, 50))
            pygame.draw.circle(s, (255, 200, 150, alpha), (self.width//2, 15), 15)
            # 海盗头巾
            pygame.draw.rect(s, (200, 0, 0, alpha), (5, 0, self.width-10, 12))
            # 腿
            pygame.draw.rect(s, (60, 30, 20, alpha), (12, 65, 10, 35))
            pygame.draw.rect(s, (60, 30, 20, alpha), (self.width-22, 65, 10, 35))
            
        elif self.enemy_type == "swordsman":
            pygame.draw.ellipse(s, (*c, alpha), (5, 20, self.width-10, 55))
            pygame.draw.circle(s, (255, 200, 150, alpha), (self.width//2, 15), 15)
            # 盔甲
            pygame.draw.rect(s, (100, 100, 100, alpha), (5, 25, self.width-10, 30), 3)
            # 剑
            if self.attacking:
                if self.facing_right:
                    pygame.draw.line(s, (180, 180, 200, alpha), (self.width-5, 30), (self.width+30, 10), 3)
                else:
                    pygame.draw.line(s, (180, 180, 200, alpha), (5, 30), (-30, 10), 3)
            # 腿
            pygame.draw.rect(s, (60, 30, 20, alpha), (12, 70, 10, 30))
            pygame.draw.rect(s, (60, 30, 20, alpha), (self.width-22, 70, 10, 30))
            
        elif self.enemy_type == "fatpirate":
            # 胖海盗 - 宽大身体
            pygame.draw.ellipse(s, (*c, alpha), (2, 15, self.width-4, 60))
            pygame.draw.circle(s, (255, 200, 150, alpha), (self.width//2, 12), 18)
            # 胡子
            pygame.draw.ellipse(s, (50, 30, 20, alpha), (5, 20, self.width-10, 12))
            # 腿（短粗）
            pygame.draw.rect(s, (60, 30, 20, alpha), (10, 70, 15, 30))
            pygame.draw.rect(s, (60, 30, 20, alpha), (self.width-25, 70, 15, 30))
        
        screen.blit(s, (sx, sy))
        
        # 血条
        if self.health < self.max_health:
            bar_w = self.width
            bar_h = 6
            bx = sx
            by = sy - 12
            pygame.draw.rect(screen, (60, 60, 60), (bx, by, bar_w, bar_h))
            health_pct = self.health / self.max_health
            health_color = (0, 255, 0) if health_pct > 0.5 else (255, 255, 0) if health_pct > 0.25 else (255, 0, 0)
            pygame.draw.rect(screen, health_color, (bx, by, int(bar_w * health_pct), bar_h))
