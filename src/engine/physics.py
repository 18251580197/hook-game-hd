"""物理引擎"""
from settings import GRAVITY, FRICTION, MAX_FALL_SPEED

class Physics:
    @staticmethod
    def apply_gravity(entity, dt=1.0):
        entity.vy += GRAVITY * dt
        if entity.vy > MAX_FALL_SPEED:
            entity.vy = MAX_FALL_SPEED
    
    @staticmethod
    def apply_friction(entity, dt=1.0):
        entity.vx *= FRICTION
        if abs(entity.vx) < 0.1:
            entity.vx = 0
    
    @staticmethod
    def move(entity, dt=1.0, ground_y=600):
        entity.x += entity.vx * dt
        entity.y += entity.vy * dt
        
        # 地面碰撞
        if entity.y + entity.height >= ground_y:
            entity.y = ground_y - entity.height
            entity.vy = 0
            entity.on_ground = True
        else:
            entity.on_ground = False
    
    @staticmethod
    def screen_bounds(entity, left=0, right=3000):
        """限制在关卡边界内"""
        if entity.x < left:
            entity.x = left
            entity.vx = 0
        if entity.x + entity.width > right:
            entity.x = right - entity.width
            entity.vx = 0
