"""投射物"""
import pygame
from settings import SCREEN_WIDTH, SCREEN_HEIGHT

class Projectile:
    def __init__(self, game, x, y, vx, vy, damage, color=(255, 255, 0)):
        self.game = game
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.damage = damage
        self.color = color
        self.size = 8
        self.dead = False
        self.life = 120  # 大约2秒
        
    def update(self, dt):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        if self.life <= 0:
            self.dead = True
        if self.x < -50 or self.x > SCREEN_WIDTH + 50 or self.y < -50 or self.y > SCREEN_HEIGHT + 50:
            self.dead = True
    
    def render(self, screen, camera):
        sx, sy = self.game.camera.apply(self.x, self.y)
        pygame.draw.circle(screen, self.color, (int(sx), int(sy)), self.size)
        pygame.draw.circle(screen, (255, 255, 255), (int(sx), int(sy)), self.size // 2)
