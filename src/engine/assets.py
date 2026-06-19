"""资源管理 - 加载 sprite sheet 并切片为单帧"""
import os
import pygame
from settings import SPRITES_HD_DIR

# 角色帧配置 [char_index] = {anim_name: frame_count}
# 根据原版铁钩船长精灵布局设定
CHAR_FRAME_LAYOUT = {
    0: {  # Peter Pan - 每行帧数手动设定
        "frame_w": 72, "frame_h": 128,
        "anims": [
            ("idle", 6), ("walk", 8), ("attack1", 6), 
            ("attack2", 6), ("jump", 4), ("hurt", 2), ("dead", 4)
        ]
    },
    1: {  # Ace
        "frame_w": 72, "frame_h": 128,
        "anims": [
            ("idle", 6), ("walk", 8), ("attack1", 8),
            ("attack2", 6), ("jump", 4), ("hurt", 2), ("dead", 4)
        ]
    },
    2: {  # Rufio
        "frame_w": 72, "frame_h": 128,
        "anims": [
            ("idle", 6), ("walk", 8), ("attack1", 6),
            ("attack2", 6), ("jump", 4), ("hurt", 2), ("dead", 4)
        ]
    },
}

ASSET_NAMES = {
    0: "PeterPan.png",
    1: "Ace.png",
    2: "Rufio.png",
}

class AssetManager:
    def __init__(self):
        self.sprite_sheets = {}
        self.frames = {}
        self.load_sheets()
        
    def load_sheets(self):
        for idx, fname in ASSET_NAMES.items():
            path = os.path.join(SPRITES_HD_DIR, fname)
            if os.path.exists(path):
                sheet = pygame.image.load(path).convert_alpha()
                self.sprite_sheets[idx] = sheet
                print(f"  Loaded: {fname} ({sheet.get_width()}x{sheet.get_height()})")
        
        self._slice_frames()
    
    def _slice_frames(self):
        for char_idx, sheet in self.sprite_sheets.items():
            layout = CHAR_FRAME_LAYOUT.get(char_idx)
            if not layout:
                continue
            
            self.frames[char_idx] = {}
            fw, fh = layout["frame_w"], layout["frame_h"]
            
            for anim_idx, (anim_name, frame_count) in enumerate(layout["anims"]):
                row_y = anim_idx * fh
                
                # 确保不超出 sprite sheet 边界
                if row_y + fh > sheet.get_height():
                    print(f"  WARN: Char {char_idx} {anim_name} out of bounds")
                    continue
                
                frames = []
                for col in range(frame_count):
                    fx = col * fw
                    if fx + fw <= sheet.get_width():
                        frame = sheet.subsurface((fx, row_y, fw, fh))
                        # 裁剪空白边缘
                        frame = self._trim_frame(frame)
                        if frame.get_width() > 0 and frame.get_height() > 0:
                            frames.append(frame)
                
                if frames:
                    self.frames[char_idx][anim_name] = frames
                    print(f"  Char {char_idx} ({list(ASSET_NAMES.keys())[list(ASSET_NAMES.values()).index(list(ASSET_NAMES.values())[char_idx])] if char_idx in ASSET_NAMES else char_idx}): {anim_name} -> {len(frames)} frames")
        
        # 给没有 sprite sheet 的角色生成程序化帧
        for ci in range(3, 5):
            self.frames[ci] = self._generate_procedural_frames(ci)
    
    def _trim_frame(self, frame):
        """裁剪掉帧周围的透明像素"""
        w, h = frame.get_size()
        if w <= 4 or h <= 4:
            return frame
        
        # 找出不透明区域边界
        min_x, min_y = w, h
        max_x, max_y = 0, 0
        
        for x in range(0, w, 2):
            for y in range(0, h, 2):
                try:
                    c = frame.get_at((x, y))
                    if c[3] > 10:
                        min_x = min(min_x, x)
                        min_y = min(min_y, y)
                        max_x = max(max_x, x)
                        max_y = max(max_y, y)
                except:
                    pass
        
        if min_x >= max_x or min_y >= max_y:
            return frame
        
        # 加2像素边距
        min_x = max(0, min_x - 2)
        min_y = max(0, min_y - 2)
        max_x = min(w, max_x + 2)
        max_y = min(h, max_y + 2)
        
        return frame.subsurface((min_x, min_y, max_x - min_x, max_y - min_y))
    
    def _generate_procedural_frames(self, char_idx):
        """为没有 sprite sheet 的角色生成程序化帧"""
        colors = [(255, 150, 200), (100, 100, 200)]  # Pockets, Thudbutt
        names = ["Pockets", "Thudbutt"]
        sizes = [(50, 110), (70, 120)]  # 不同体型
        
        color = colors[char_idx - 3]
        w, h = sizes[char_idx - 3]
        name = names[char_idx - 3]
        
        frames = {}
        
        for anim_name in ["idle", "walk", "attack1", "attack2", "jump", "hurt", "dead"]:
            anim_frames = []
            frame_count = {"idle": 4, "walk": 6, "attack1": 4, "attack2": 4, "jump": 3, "hurt": 2, "dead": 3}.get(anim_name, 2)
            
            for fi in range(frame_count):
                surf = pygame.Surface((w, h), pygame.SRCALPHA)
                
                if anim_name == "dead":
                    # 倒下状态
                    pygame.draw.ellipse(surf, color, (5, 20, w-10, h-40))
                    pygame.draw.circle(surf, (255, 200, 150), (w//2, 12), 14)
                elif anim_name == "jump":
                    off = -5 * (fi % 2)
                    pygame.draw.ellipse(surf, color, (5, 20+off, w-10, h-40+off//2))
                    pygame.draw.circle(surf, (255, 200, 150), (w//2, 12+off), 14)
                    # 跳跃时腿收起
                    pygame.draw.rect(surf, (60, 30, 20), (10+off, h-25, 10, 15))
                    pygame.draw.rect(surf, (60, 30, 20), (w-20+off, h-25, 10, 15))
                elif anim_name == "walk":
                    step = fi % 2
                    leg_off = 3 if step == 0 else -3
                    pygame.draw.ellipse(surf, color, (5, 20, w-10, h-40))
                    pygame.draw.circle(surf, (255, 200, 150), (w//2, 12), 14)
                    pygame.draw.rect(surf, (60, 30, 20), (10+leg_off, h-30, 10, 30))
                    pygame.draw.rect(surf, (60, 30, 20), (w-20-leg_off, h-30, 10, 30))
                elif "attack" in anim_name:
                    pygame.draw.ellipse(surf, color, (5, 20, w-10, h-40))
                    pygame.draw.circle(surf, (255, 200, 150), (w//2, 12), 14)
                    pygame.draw.rect(surf, (60, 30, 20), (10, h-30, 10, 30))
                    pygame.draw.rect(surf, (60, 30, 20), (w-20, h-30, 10, 30))
                    # 攻击特效
                    pygame.draw.line(surf, (255, 255, 200), (w, 30), (w+25, 10), 4)
                else:
                    # idle
                    pygame.draw.ellipse(surf, color, (5, 20, w-10, h-40))
                    pygame.draw.circle(surf, (255, 200, 150), (w//2, 12), 14)
                    pygame.draw.rect(surf, (60, 30, 20), (10, h-30, 10, 30))
                    pygame.draw.rect(surf, (60, 30, 20), (w-20, h-30, 10, 30))
                
                # 角色特有装饰
                if char_idx == 3:  # Pockets - 帽子
                    pygame.draw.ellipse(surf, (200, 50, 200), (w//2-12, 0, 24, 10))
                    pygame.draw.circle(surf, (255, 100, 200), (w//2, 4), 4)
                elif char_idx == 4:  # Thudbutt - 头巾
                    pygame.draw.rect(surf, (200, 0, 0), (w//2-16, 0, 32, 8))
                
                anim_frames.append(surf)
            
            frames[anim_name] = anim_frames
            print(f"  Char {char_idx} ({name}): {anim_name} -> {len(anim_frames)} frames (程序化)")
        
        return frames
    
    def get_frames(self, char_index, anim_name):
        frames = self.frames.get(char_index, {}).get(anim_name, [])
        if not frames:
            frames = self.frames.get(char_index, {}).get("idle", [])
        if not frames:
            surf = pygame.Surface((60, 110), pygame.SRCALPHA)
            surf.fill((255, 0, 255, 128))
            return [surf]
        return frames
    
    def get_frame(self, char_index, anim_name, frame_idx=0):
        frames = self.get_frames(char_index, anim_name)
        return frames[frame_idx % len(frames)]
