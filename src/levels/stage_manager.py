"""关卡管理器"""
import pygame
import random
from settings import SCREEN_WIDTH, SCREEN_HEIGHT

class StageManager:
    def __init__(self, game):
        self.game = game
        self.stages = [
            {"name": "海滩", "bg_color": (135, 206, 235), "ground_color": (194, 178, 128), "level_len": 3000},
            {"name": "城镇", "bg_color": (100, 120, 180), "ground_color": (120, 110, 100), "level_len": 3500},
            {"name": "海盗船", "bg_color": (40, 40, 60), "ground_color": (80, 60, 40), "level_len": 2500},
            {"name": "最终决战", "bg_color": (20, 20, 40), "ground_color": (60, 50, 40), "level_len": 2000},
        ]
        self.current_stage = 0
        self.stage_progress = 0
        self.boss_defeated = False
        self.transition_timer = 0
        
        self.wave_idx = 0
        self.wave_data = []
        self.enemies_spawned = 0
        self.wave_complete = False
        
        # 背景元素
        self.bg_elements = []
        
        self._init_stage()
        
    def _init_stage(self):
        stage = self.stages[self.current_stage]
        self.game.bg_color = stage["bg_color"]
        self.game.camera.x = 0
        self.boss_defeated = False
        self.wave_idx = 0
        self.enemies_spawned = 0
        self.wave_complete = False
        self.game.enemies.clear()
        self.game.particles.clear()
        
        # 初始化波次数据
        self.wave_data = self._generate_waves()
        
        # 背景装饰
        self._generate_bg()
        
    def _generate_waves(self):
        """生成每个关卡的敌人波次"""
        waves = []
        
        if self.current_stage == 0:
            # 海滩 - 简单教学关
            waves = [
                {"enemies": [("pirate", 3)], "trigger": 0},
                {"enemies": [("pirate", 4), ("swordsman", 1)], "trigger": 600},
                {"enemies": [("swordsman", 2), ("pirate", 3)], "trigger": 1200},
                {"enemies": [("pirate", 5), ("fatpirate", 1)], "trigger": 1800},
                {"boss": True, "trigger": 2400},
            ]
        elif self.current_stage == 1:
            # 城镇 - 中级
            waves = [
                {"enemies": [("swordsman", 2), ("pirate", 3)], "trigger": 0},
                {"enemies": [("fatpirate", 2), ("pirate", 4)], "trigger": 700},
                {"enemies": [("swordsman", 3), ("fatpirate", 1)], "trigger": 1400},
                {"enemies": [("pirate", 6), ("swordsman", 2), ("fatpirate", 1)], "trigger": 2100},
                {"boss": True, "trigger": 2800},
            ]
        elif self.current_stage == 2:
            # 海盗船 - 困难
            waves = [
                {"enemies": [("swordsman", 3), ("fatpirate", 1)], "trigger": 0},
                {"enemies": [("fatpirate", 2), ("swordsman", 2)], "trigger": 500},
                {"enemies": [("swordsman", 4), ("pirate", 3), ("fatpirate", 2)], "trigger": 1000},
                {"enemies": [("fatpirate", 3), ("swordsman", 3)], "trigger": 1500},
                {"boss": True, "trigger": 2000},
            ]
        elif self.current_stage == 3:
            # 最终决战 - Boss Rush
            waves = [
                {"enemies": [("swordsman", 3), ("fatpirate", 2), ("pirate", 4)], "trigger": 0},
                {"enemies": [("fatpirate", 3), ("swordsman", 4)], "trigger": 600},
                {"boss": True, "trigger": 1200},
            ]
        
        return waves
    
    def _generate_bg(self):
        self.bg_elements = []
        stage = self.stages[self.current_stage]
        
        for i in range(20):
            x = random.randint(0, 4000)
            y = random.randint(200, 400)
            self.bg_elements.append({
                "type": random.choice(["tree", "rock", "house", "cloud"]),
                "x": x, "y": y, "layer": random.randint(1, 3),
                "size": random.uniform(0.8, 1.5)
            })
    
    def update(self, dt):
        if self.transition_timer > 0:
            self.transition_timer -= 1
            if self.transition_timer <= 0:
                self._next_stage()
            return
        
        # 检测摄像机位置触发波次
        cam_x = self.game.camera.x
        for wave in self.wave_data:
            if not wave.get("spawned", False) and cam_x >= wave["trigger"]:
                wave["spawned"] = True
                self._spawn_wave(wave)
        
        # 检查本关是否完成
        if not self.boss_defeated:
            boss_alive = any(e for e in self.game.enemies if hasattr(e, 'name') and e.name == "铁钩船长" and not e.dead)
            if not boss_alive and any(w.get("boss", False) and w.get("spawned", False) for w in self.wave_data):
                self.boss_defeated = True
                # 检查是否有下一关
                if self.current_stage >= len(self.stages) - 1:
                    self.game.change_state(self.game.STATE_VICTORY)
                else:
                    self.transition_timer = 90  # 1.5秒过渡
    
    def _spawn_wave(self, wave):
        from entities.enemy import Enemy
        from entities.boss import Boss
        
        if wave.get("boss"):
            # 生成 Boss
            boss = Boss(self.game, 2400, 300)
            self.game.enemies.append(boss)
            return
        
        for enemy_type, count in wave.get("enemies", []):
            for _ in range(count):
                ex = int(self.game.camera.x + SCREEN_WIDTH + random.randint(50, 300))
                ey = 300 + random.randint(0, 100)
                enemy = Enemy(self.game, ex, ey, enemy_type)
                self.game.enemies.append(enemy)
    
    def _next_stage(self):
        self.current_stage += 1
        self._init_stage()
    
    def render_background(self, screen, camera):
        stage = self.stages[self.current_stage]
        ground_y = 540
        
        # 天空/背景色
        screen.fill(stage["bg_color"])
        
        # 地面
        pygame.draw.rect(screen, stage["ground_color"], (0, ground_y, SCREEN_WIDTH, SCREEN_HEIGHT - ground_y))
        pygame.draw.line(screen, (100, 100, 100), (0, ground_y), (SCREEN_WIDTH, ground_y), 2)
        
        # 背景装饰（视差）
        bg_offset = camera.get_bg_offset(0)
        for elem in self.bg_elements:
            ex = elem["x"] - bg_offset * elem["layer"] * 0.2
            if -200 < ex < SCREEN_WIDTH + 200:
                self._draw_bg_element(screen, ex, elem["y"], elem["type"], elem["size"])
        
        # 关卡名称
        font = pygame.font.Font(None, 36)
        name_surf = font.render(f"第{self.current_stage + 1}关 - {stage['name']}", True, (255, 255, 255))
        name_surf.set_alpha(180)
        screen.blit(name_surf, (20, 60))
    
    def _draw_bg_element(self, screen, x, y, etype, size):
        if etype == "tree":
            # 树
            pygame.draw.rect(screen, (100, 60, 30), (x, y, 15 * size, 60 * size))
            pygame.draw.circle(screen, (40, 140, 40), (int(x + 7 * size), int(y)), int(30 * size))
        elif etype == "rock":
            pygame.draw.ellipse(screen, (100, 100, 100), (x, y, 30 * size, 20 * size))
        elif etype == "house":
            pygame.draw.rect(screen, (150, 120, 90), (x, y, 50 * size, 40 * size))
            pygame.draw.polygon(screen, (180, 50, 50), [(x, y), (x + 25 * size, y - 20 * size), (x + 50 * size, y)])
        elif etype == "cloud":
            pygame.draw.ellipse(screen, (220, 220, 240, 150), (x, y, 60 * size, 25 * size))
            pygame.draw.ellipse(screen, (220, 220, 240, 150), (x + 15 * size, y - 10 * size, 40 * size, 20 * size))
