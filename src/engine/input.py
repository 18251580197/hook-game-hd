"""输入管理"""
import pygame

class InputManager:
    def __init__(self):
        self.pressed = {}
        self.held = {}
        self.released = {}
        
        # 物理按键上次状态
        self._prev_keys = {}
        
    def update(self):
        # 获取当前所有按键状态
        current = pygame.key.get_pressed()
        
        # 计算 pressed / released
        self.pressed = {}
        self.released = {}
        
        for key in range(512):
            is_down = current[key] if key < len(current) else False
            was_down = self._prev_keys.get(key, False)
            
            if is_down and not was_down:
                self.pressed[key] = True
            elif not is_down and was_down:
                self.released[key] = True
        
        self._prev_keys = {k: (current[k] if k < len(current) else False) for k in range(512)}
        
    def handle_event(self, event):
        if event.type in [pygame.KEYDOWN, pygame.KEYUP]:
            self.held[event.key] = (event.type == pygame.KEYDOWN)
        elif event.type == pygame.MOUSEMOTION:
            self.mouse_pos = event.pos
        elif event.type == pygame.MOUSEBUTTONDOWN:
            self.mouse_clicked = True
    
    def is_pressed(self, key):
        """按键当前是否被按住"""
        return self.held.get(key, False)
    
    def is_held(self, key):
        return self.held.get(key, False)
    
    def is_released(self, key):
        return self.released.get(key, False)
    
    def just_pressed(self, key):
        """键刚按下的瞬间"""
        return self.pressed.get(key, False)
