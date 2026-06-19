"""摄像机"""
from settings import SCREEN_WIDTH, SCREEN_HEIGHT

class Camera:
    def __init__(self, width, height):
        self.x = 0
        self.y = 0
        self.width = width
        self.height = height
        self.target_x = 0
        self.bg_x = 0
        
    def follow(self, target_x, target_y, dt):
        """平滑跟随目标"""
        # 横向跟随
        screen_center = self.x + self.width // 2
        offset = target_x - screen_center
        
        if abs(offset) > 80:
            self.x += offset * 0.1
        elif abs(offset) > 20:
            self.x += offset * 0.05
        
        self.x = max(0, self.x)
        
    def apply(self, x, y):
        """世界坐标转屏幕坐标"""
        return (x - self.x, y - self.y)
    
    def get_bg_offset(self, layer=0):
        """背景视差滚动偏移"""
        speeds = [0.3, 0.5, 0.8, 1.0]
        speed = speeds[min(layer, len(speeds)-1)]
        return int(self.x * speed)
