"""粒子效果"""
import pygame
import random
from settings import *

class Particle:
    def __init__(self, x, y, vx, vy, color, life, size=4):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.life = life
        self.max_life = life
        self.size = size
        self.dead = False
        
    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += GRAVITY * 0.3
        self.life -= 1
        if self.life <= 0:
            self.dead = True
            
    def render(self, screen, camera):
        sx, sy = camera.apply(self.x, self.y)
        alpha = int(255 * (self.life / self.max_life))
        size = int(self.size * (self.life / self.max_life))
        if size > 0:
            c = (*self.color[:3], alpha)
            s = pygame.Surface((size*2, size*2), pygame.SRCALPHA)
            pygame.draw.circle(s, c, (size, size), size)
            screen.blit(s, (sx - size, sy - size))


class HitEffect(Particle):
    def __init__(self, x, y):
        super().__init__(
            x + random.randint(-10, 10),
            y + random.randint(-10, 10),
            random.uniform(-3, 3),
            random.uniform(-5, 0),
            (255, 255, 200),
            random.randint(8, 20),
            random.randint(2, 6)
        )


class DeathEffect:
    """敌人死亡爆炸效果"""
    def __init__(self, x, y):
        self.particles = []
        for _ in range(12):
            self.particles.append(Particle(
                x, y,
                random.uniform(-5, 5),
                random.uniform(-6, 2),
                (255, random.randint(100, 200), 0),
                random.randint(15, 30),
                random.randint(3, 8)
            ))
        self.dead = False
        
    def update(self, dt):
        self.particles = [p for p in self.particles if not p.dead]
        for p in self.particles:
            p.update(dt)
        if not self.particles:
            self.dead = True
            
    def render(self, screen, camera):
        for p in self.particles:
            p.render(screen, camera)
