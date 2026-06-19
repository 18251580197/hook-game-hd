"""游戏引擎 - 核心主循环"""
import pygame
from settings import *
from engine.input import InputManager
from engine.camera import Camera
from engine.assets import AssetManager
from ui.title_screen import TitleScreen
from ui.char_select import CharacterSelect
from ui.hud import HUD
from levels.stage_manager import StageManager

class GameEngine:
    STATE_TITLE = 0
    STATE_SELECT = 1
    STATE_PLAYING = 2
    STATE_GAMEOVER = 3
    STATE_VICTORY = 4
    STATE_STAGECLEAR = 5
    
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.DOUBLEBUF)
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        
        # 组件
        self.input = InputManager()
        self.camera = Camera(SCREEN_WIDTH, SCREEN_HEIGHT)
        self.assets = AssetManager()
        
        # 状态
        self.state = self.STATE_TITLE
        self.prev_state = None
        
        # UI
        self.title_screen = TitleScreen(self)
        self.char_select = CharacterSelect(self)
        self.hud = None
        
        # 游戏数据
        self.stage_manager = None
        self.player = None
        self.players = []
        self.enemies = []
        self.particles = []
        self.items = []
        self.projectiles = []
        
        # 分数
        self.score = 0
        self.lives = PLAYER_LIVES
        self.combo = 0
        self.combo_timer = 0
        self.current_stage = 0
        self.selected_character = 0
        
        # 背景
        self.bg_color = (20, 20, 40)
        
    def change_state(self, new_state):
        self.prev_state = self.state
        self.state = new_state
        
    def run(self):
        """主循环"""
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            
            # 处理输入
            self.input.update()
            
            # 处理退出
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                self.input.handle_event(event)
                
                # 转发到当前状态
                if self.state == self.STATE_TITLE:
                    self.title_screen.handle_event(event)
                elif self.state == self.STATE_SELECT:
                    self.char_select.handle_event(event)
                    
            # 更新
            self.update(dt)
            
            # 渲染
            self.render()
            
            pygame.display.flip()
    
    def update(self, dt):
        if self.state == self.STATE_TITLE:
            self.title_screen.update(dt)
        elif self.state == self.STATE_SELECT:
            self.char_select.update(dt)
        elif self.state == self.STATE_PLAYING:
            self._update_gameplay(dt)
        elif self.state == self.STATE_STAGECLEAR:
            self._update_stage_clear(dt)
    
    def _update_gameplay(self, dt):
        if self.stage_manager:
            self.stage_manager.update(dt)
        
        # 更新玩家
        for p in self.players:
            p.update(dt)
        
        # 更新敌人
        for e in self.enemies[:]:
            e.update(dt)
            if e.dead and e.death_timer <= 0:
                self.enemies.remove(e)
                self.score += e.point_value
        
        # 更新粒子
        for p in self.particles[:]:
            p.update(dt)
            if p.dead:
                self.particles.remove(p)
        
        # 更新投射物
        for p in self.projectiles[:]:
            p.update(dt)
            if p.dead:
                self.projectiles.remove(p)
        
        # 更新连击计时
        if self.combo_timer > 0:
            self.combo_timer -= 1
            if self.combo_timer <= 0:
                self.combo = 0
        
        # 更新摄像机
        if self.players:
            px = sum(p.x for p in self.players) / len(self.players)
            self.camera.follow(px, 0, dt)
        
        # 碰撞检测
        self._check_collisions()
        
        # 检查玩家死亡
        for p in self.players:
            if p.health <= 0 and not p.dead:
                p.die()
                self.lives -= 1
                if self.lives <= 0:
                    self.change_state(self.STATE_GAMEOVER)
    
    def _update_stage_clear(self, dt):
        # 简单延迟过渡
        pass
    
    def _check_collisions(self):
        # 玩家攻击 vs 敌人
        for p in self.players:
            if p.attacking and p.can_hit:
                for e in self.enemies:
                    if not e.dead and self._rect_collide(p.attack_rect(), e.rect()):
                        damage = p.attack_damage
                        e.take_damage(damage, p)
                        p.can_hit = False
                        self._on_hit(e, damage)
        
        # 敌人攻击 vs 玩家
        for e in self.enemies:
            if e.attacking and not e.dead:
                for p in self.players:
                    if not p.dead and p.invincible <= 0 and self._rect_collide(e.attack_rect(), p.rect()):
                        p.take_damage(e.attack_damage)
                        self._spawn_hit_effect(e.x, e.y)
        
        # 投射物 vs 玩家/敌人
        for proj in self.projectiles:
            for p in self.players:
                if not p.dead and p.invincible <= 0 and self._point_in_rect(proj.x, proj.y, p.rect()):
                    p.take_damage(proj.damage)
                    proj.dead = True
    
    def _on_hit(self, enemy, damage):
        self.combo += 1
        self.combo_timer = COMBO_TIMEOUT
        self.score += damage * 10 + (self.combo * COMBO_BONUS_MULTIPLIER)
        self._spawn_hit_effect(enemy.x, enemy.y)
    
    def _spawn_hit_effect(self, x, y):
        from engine.particles import HitEffect
        for _ in range(5):
            self.particles.append(HitEffect(x, y))
    
    def _rect_collide(self, r1, r2):
        return (r1[0] < r2[0] + r2[2] and r1[0] + r1[2] > r2[0] and
                r1[1] < r2[1] + r2[3] and r1[1] + r1[3] > r2[1])
    
    def _point_in_rect(self, px, py, rect):
        return rect[0] <= px <= rect[0] + rect[2] and rect[1] <= py <= rect[1] + rect[3]
    
    def start_game(self, char_index):
        self.selected_character = char_index
        self.lives = PLAYER_LIVES
        self.score = 0
        self.enemies.clear()
        self.particles.clear()
        self.items.clear()
        self.projectiles.clear()
        
        # 创建玩家
        from entities.player import Player
        self.players = [Player(self, char_index)]
        
        # 创建关卡
        self.stage_manager = StageManager(self)
        self.current_stage = 0
        
        self.hud = HUD(self)
        self.change_state(self.STATE_PLAYING)
    
    def render(self):
        self.screen.fill(self.bg_color)
        
        if self.state == self.STATE_TITLE:
            self.title_screen.render(self.screen)
        elif self.state == self.STATE_SELECT:
            self.char_select.render(self.screen)
        elif self.state == self.STATE_PLAYING:
            self._render_gameplay()
        elif self.state == self.STATE_STAGECLEAR:
            self._render_gameplay()
        elif self.state == self.STATE_GAMEOVER:
            self._render_gameplay()
    
    def _render_gameplay(self):
        # 背景
        if self.stage_manager:
            self.stage_manager.render_background(self.screen, self.camera)
        
        # 排序实体（按 y 轴）
        all_entities = []
        for p in self.players:
            if not p.dead:
                all_entities.append(p)
        for e in self.enemies:
            if not e.dead:
                all_entities.append(e)
        for i in self.items:
            all_entities.append(i)
        all_entities.sort(key=lambda e: e.y + e.height)
        
        # 渲染实体
        for entity in all_entities:
            entity.render(self.screen, self.camera)
        
        # 粒子
        for p in self.particles:
            p.render(self.screen, self.camera)
        
        # 投射物
        for p in self.projectiles:
            p.render(self.screen, self.camera)
        
        # HUD
        if self.hud:
            self.hud.render(self.screen)
