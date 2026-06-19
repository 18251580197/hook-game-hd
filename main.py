# 铁钩船长 HD - 游戏主入口
# 双击运行，或者 python main.py

import pygame
import sys
import os

# 确保 src 目录在路径中
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from engine.game import GameEngine

def main():
    pygame.init()
    pygame.mixer.init()
    
    game = GameEngine()
    game.run()
    
    pygame.quit()
    sys.exit()

if __name__ == '__main__':
    main()
