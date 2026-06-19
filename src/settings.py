"""游戏全局配置"""
import os

# 显示设置
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60
TITLE = "铁钩船长 HD"

# 物理常量
GRAVITY = 0.6
FRICTION = 0.85
MAX_FALL_SPEED = 15

# 战斗常量
ATTACK_DURATION = 12          # 攻击判定持续帧数
HIT_STUN = 15                 # 被击中硬直
KNOCKBACK_X = 6               # 横向击退
KNOCKBACK_Y = -4              # 纵向击退
I_FRAMES = 30                 # 无敌帧
COMBO_TIMEOUT = 45            # 连击超时
MAX_COMBO_DELAY = 20          # 连击输入窗口

# 玩家属性
PLAYER_LIVES = 3
MAX_HEALTH = 100
COMBO_BONUS_MULTIPLIER = 50   # 每段连击加分倍数

# 资源路径
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, 'assets')
SPRITES_HD_DIR = os.path.join(ASSETS_DIR, 'sprites_hd')
SPRITES_RAW_DIR = os.path.join(ASSETS_DIR, 'sprites_raw')

# 确保目录存在
os.makedirs(ASSETS_DIR, exist_ok=True)
os.makedirs(SPRITES_HD_DIR, exist_ok=True)
