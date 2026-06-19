"""实体基类"""
import pygame
from settings import SCREEN_WIDTH

class Entity:
    def __init__(self, game, x, y, width, height):
        self.game = game
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.vx = 0
        self.vy = 0
        self.on_ground = False
        self.health = 100
        self.max_health = 100
        self.dead = False
        self.death_timer = 0
        self.attacking = False
        self.attack_timer = 0
        self.can_hit = False
        self.attack_damage = 10
        self.attack_range = 60
        self.invincible = 0
        self.facing_right = True
        self.anim_frame = 0
        self.anim_timer = 0
        self.anim_speed = 8
        self.current_anim = "idle"
        self.point_value = 100
        
    def rect(self):
        return (self.x, self.y, self.width, self.height)
    
    def attack_rect(self):
        if self.facing_right:
            return (self.x + self.width, self.y + 10, self.attack_range, self.height - 20)
        else:
            return (self.x - self.attack_range, self.y + 10, self.attack_range, self.height - 20)
    
    def take_damage(self, damage, attacker=None):
        if self.invincible > 0:
            return
        self.health -= damage
        self.invincible = 30
        
        # 击退
        if attacker:
            self.vx = (6 if self.x > attacker.x else -6)
            self.vy = -4
        
        if self.health <= 0:
            self.die()
    
    def die(self):
        self.dead = True
        self.death_timer = 30
        self.current_anim = "dead"
    
    def update(self, dt):
        if self.dead:
            self.death_timer -= 1
            return
        
        if self.invincible > 0:
            self.invincible -= 1
            
        if self.attack_timer > 0:
            self.attack_timer -= 1
            if self.attack_timer <= 0:
                self.attacking = False
        
        # 动画计时
        self.anim_timer += 1
        if self.anim_timer >= self.anim_speed:
            self.anim_timer = 0
            self.anim_frame += 1
    
    def render(self, screen, camera):
        if self.dead and self.death_timer <= 0:
            return
        pass  # 子类实现
    
    def set_anim(self, anim_name):
        if self.current_anim != anim_name:
            self.current_anim = anim_name
            self.anim_frame = 0
            self.anim_timer = 0
