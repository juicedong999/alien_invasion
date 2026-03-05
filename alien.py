import pygame
from pygame.sprite import Sprite
import random
from alien_bullet import AlienBullet

class Alien(Sprite):
    """表示单个外星人的类"""

    def __init__(self, ai_game):
        """初始化外星人并设置其起始位置"""
        super().__init__()
        self.screen = ai_game.screen
        self.settings = ai_game.settings

        #加载外星人图像并设置其rect属性
        self.image = pygame.image.load('images/alien.bmp')
        self.rect = self.image.get_rect()

        #每个外星人最初都在屏幕的左上角附近
        self.rect.x = self.rect.width
        self.rect.y = self.rect.height

        #存储外星人的精确水平位置
        self.x = float(self.rect.x)
    
    def update(self):
        """向右或向左移动外星人"""
        self.x += self.settings.alien_speed * self.settings.fleet_direction
        self.rect.x = self.x
    
    def shoot(self, ai_game):
        """让外星人尝试射击"""
        # 设置射击的机率
        if len(ai_game.alien_bullets) < ai_game.settings.alien_bullets_allowed:
            if random.random() < self.settings.alien_shoot_probability:
                # 创建一颗新子弹并将其加入到 alien_bullets 编组中
                new_bullet = AlienBullet(ai_game, self)
                ai_game.alien_bullets.add(new_bullet)

    def check_edges(self):
        """如果外星人位于屏幕边缘,就返回True"""
        screen_rect = self.screen.get_rect()
        return(self.rect.right >= screen_rect.right) or (self.rect.left <= 0)
    