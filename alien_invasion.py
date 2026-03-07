import sys
from time import sleep
import pygame

import random

from shield import Shield

from pathlib import Path

from settings import Settings
from ship  import Ship
from bullet import Bullet
from alien import Alien
from game_stats import GameStats

from button import Button

from scoreboard import Scoreboard

from alien_bullet import AlienBullet

class AlienInvasion:
    """管理游戏资源和行为的类"""
    def __init__(self):
        """初始化游戏并创建游戏资源"""
        pygame.init()
        # 加载射击音效，并调整音量 (0.0 到 1.0 之间)
        self.shoot_sound = pygame.mixer.Sound('sounds/laser.ogg')
        self.shoot_sound.set_volume(0.5)  # 50%音量，避免太吵
        self.shootdown_sound = pygame.mixer.Sound('sounds/ShootDown.ogg')
        self.shootdown_sound.set_volume(0.5)  # 50%音量，避免太吵
         # 加载游戏结束音效，并调整音量 (0.0 到 1.0 之间)
        self.GameOver_sound = pygame.mixer.Sound('sounds/GameOver.ogg')
        self.GameOver_sound.set_volume(1.2)  # 50%音量，避免太吵
        self.clock = pygame.time.Clock()
        self.settings = Settings()

        self.screen = pygame.display.set_mode((0,0), pygame.FULLSCREEN)
        self.settings.screen_width = self.screen.get_rect().width
        self.settings.screen_height = self.screen.get_rect().height 
        pygame.display.set_caption("Alien Invasion")
        
        self.ship = Ship(self)
        self.shield = Shield(self)
        self.bullets = pygame.sprite.Group()
        self.aliens = pygame.sprite.Group()
        self.alien_bullets = pygame.sprite.Group()

        self._create_fleet()
        #创建一个存储游戏统计统计信息的实例
        self.stats = GameStats(self)
        self.sb = Scoreboard(self)
        

        #游戏启动后处于活动状态
        self.stats.game_active = False
    
        #创建Play 按钮
        self.play_button = Button(self,'"play"')
    
        
        
        
        


    def run_game(self):
        """开始游戏的主循环"""
        while True:
            self._check_events()
            if self.stats.game_active:
                self.ship.update()
                self.shield.update()
                self._update_bullets()
                self._update_aliens()
            self._update_screen()
            self.clock.tick(60)
            

    def _check_events(self):
            # 响应按键和鼠标事件
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    path = Path('high_score.txt')
                    path.write_text(f'{self.stats.high_score}')
                    sys.exit()
                elif event.type == pygame.KEYDOWN:
                    self._check_keydown_events(event)
                elif event.type == pygame.KEYUP:
                    self._check_keyup_events(event)
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    mouse_pos = pygame.mouse.get_pos()
                    self._check_play_button(mouse_pos)

    def _check_play_button(self, mouse_pos):
        """"在玩家单击play按钮时开始新游戏"""
        button_clicked = self.play_button.rect.collidepoint(mouse_pos)
        if button_clicked and not self.stats.game_active:
            #还原游戏设置
            self.settings.initialize_dynamic_settings()
            self._start_game()
             # 加载并播放背景音乐
            pygame.mixer.music.load('sounds/bgm.mp3') # 假设你有一首 bgm.mp3
            pygame.mixer.music.set_volume(0.3)        # 背景音乐声音稍微小一点
            pygame.mixer.music.play(-1)               # 括号里的 -1 表示无限循环播放

               

    def _check_keydown_events(self,event):
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = True
        elif event.key == pygame.K_LEFT:                 
            self.ship.moving_left  = True
        elif event.key == pygame.K_q:
            path = Path('high_score.txt')
            path.write_text(f'{self.stats.high_score}')
            sys.exit()
        elif event.key == pygame.K_SPACE:
            self._fire_bullet()
        elif event.key == pygame.K_p:
            if not self.stats.game_active:
                self.settings.initialize_dynamic_settings()
                self._start_game()
                 # 加载并播放背景音乐
                pygame.mixer.music.load('sounds/bgm.mp3') # 假设你有一首 bgm.mp3
                pygame.mixer.music.set_volume(0.3)        # 背景音乐声音稍微小一点
                pygame.mixer.music.play(-1)               # 括号里的 -1 表示无限循环播放

    def _check_keyup_events(self, event):
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = False
        elif event.key ==pygame.K_LEFT:
            self.ship.moving_left  = False      

    def _fire_bullet(self):
        """创建一颗子弹,并将其加入编组bullets"""      
        if len(self.bullets) < self.settings.bullets_allowed:             
            new_bullet = Bullet(self)
            self.bullets.add(new_bullet)
        # ---> 添加这一行来播放射击音效 <---
            self.shoot_sound.play()
    def _update_bullets(self):
        """更新子弹的位置并删除已经消失的子弹"""
        # 更新子弹的位置
        self.bullets.update()

        #删除已经消失的子弹
        for bullet in self.bullets.copy():
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)
        self._check_bullet_alien_collisions()
    
    def shoot(self):
        """让外星人尝试射击"""
        self.aliens.shoot()
    
    def _start_game(self):
            #重置游戏的统计信息
            self.stats.reset_stats()
            self.sb.prep_images()
            self.stats.game_active = True
            self.shield.reset_shield()
            #清空子弹列表和外星人列表
            self.bullets.empty()
            self.aliens.empty()
            self.alien_bullets.empty()

            #创建一个新的外星舰队，并将飞船放在屏幕底部的中央
            self._create_fleet()
            self.ship.center_ship()

            #隐藏光标
            pygame.mouse.set_visible(False)
        
        

    def _check_bullet_alien_collisions(self):
        #检查是否有子弹击中外星人
        #如果是，就删除相应的子弹和外星人
        collisions = pygame.sprite.groupcollide(
                    self.bullets, self.aliens,  True, True)
        if not self.aliens:
            #删除现有的子弹并创建一个新的外星舰队
            self.bullets.empty()
            self._create_fleet()
            self.settings.easy_speed()
            self.start_new_level()
        if collisions:
            for aliens in collisions.values():
                self.stats.score += self.settings.alien_points *len(aliens)
                self.sb.prep_score()
                self.sb.check_high_score()
                self.shootdown_sound.play()
    
    def start_new_level(self):
            """提高等级"""
            self.stats.level += 1
            self.sb.prep_level()
        
        
    
    def _update_aliens(self):
        """检查是否有外星人位于屏幕边缘，更新外星舰队中所有外星人的位置"""
        self._check_fleet_edges()
        self.aliens.update()

        #检测外星人和飞船之间的碰撞
        if pygame.sprite.spritecollideany(self.ship, self.aliens):
            self._ship_hit()
        
        #检查是否有外星人到达了屏幕的的下边缘
        self._check_aliens_bottom()
        # 让外星人射击
        for alien in self.aliens.sprites():
            alien.shoot(self)
        

        # 更新外星人子弹的位置
        self.alien_bullets.update()

        # 删除消失的外星人子弹
        for bullet in self.alien_bullets.copy():
            if bullet.rect.top >= self.settings.screen_height:
                self.alien_bullets.remove(bullet)

            # 检查外星人子弹是否击中飞船
        if pygame.sprite.spritecollideany(self.ship, self.alien_bullets):
            # 处理飞船被击中的逻辑 (你需要实现 _ship_hit 方法)
            self._ship_hit()
            self.alien_bullets.empty()
# 1. 先检查外星人子弹是否打中了护盾
        if self.shield.active:
            # spritecollide 会返回一个碰到了盾牌的子弹列表，True 表示把碰到的子弹删除
            hits = pygame.sprite.spritecollide(self.shield, self.alien_bullets, True)
            if hits:
                # 每挡住一颗子弹，盾牌血量减 1
                self.shield.health -= len(hits)
                if self.shield.health <= 0:
                    self.shield.active = False # 盾牌碎裂，失效
                    print("盾牌已碎裂！")

        # 2. 然后再检查外星人子弹是否打中了飞船本身 (以前写的逻辑)
        if pygame.sprite.spritecollideany(self.ship, self.alien_bullets):
            # 只有当盾牌失效时，飞船才会挨打
            if not self.shield.active:
                self._ship_hit()
    
    def _create_fleet(self):
        """创建一个外星人舰队"""
        #创建一个外星人,再不断添加，直到没有空间添加外星人为止
        #外星人的间距为外星人的宽度和外星人的高度
        alien = Alien(self)
        alien_width, alien_height = alien.rect.size
        
        current_x, current_y = alien_width, alien_height
        while current_y < (self.settings.screen_height - 3 * alien_height):
            while current_x < (self.settings.screen_width - 2 * alien_width):
                self._create_alien(current_x,current_y)
                current_x += 2 * alien_width

            #添加一行外星人后，重置x值并递增y值
            current_x = alien_width
            current_y += 2 * alien_height

    def _create_alien(self, x_position,y_position):
            """创建一个外星人并将其放在当前行中"""
            new_alien = Alien(self)
            new_alien.x = x_position
            new_alien.rect.x = x_position
            new_alien.rect.y = y_position
            self.aliens.add(new_alien)
    
    def _ship_hit(self):
        """响应飞船和外星人的碰撞"""
        #将ship_left 减1
        if self.stats.ships_left > 1 :
            self.stats.ships_left -=1
            self.sb.prep_ships()
            self.shield.reset_shield()

            #清空外星人列表和子弹列表
            self.bullets.empty()
            self.aliens.empty()


            #创建一个新的外星舰队，并将飞船放在屏幕底部的中央
            self._create_fleet()
            self.ship.center_ship()
            #暂停
            sleep(0.5)
        elif self.stats.ships_left == 0 :
            self.Gameover_sound.play()
        else:
            self.stats.game_active = False
            pygame.mouse.set_visible(True)
        
        

    def _check_aliens_bottom(self):
        """检查是否有外星人达到了屏幕的下边缘"""
        for alien in self.aliens.sprites():
            if alien.rect.bottom >= self.settings.screen_height:
                #像飞船被撞到一样进行处理
                self._ship_hit()
                break
    
    def _check_fleet_edges(self):
        """在有外星人到达边缘时采取相应的措施"""
        for alien in self.aliens.sprites():
            if alien.check_edges():
                self._change_fleet_direction()
                break
    
    def _change_fleet_direction(self):
        """整个外星舰队向下移动，并改变他们的方向"""
        for alien in self.aliens.sprites():
            alien.rect.y += self.settings.fleet_drop_speed
        self.settings.fleet_direction *= -1

    def _update_screen(self):
            """更新屏幕上的图像，并切换到新屏幕"""
            self.screen.fill(self.settings.bg_color)
            for bullet in self.bullets.sprites():
                bullet.draw_bullet()
            for bullet in self.alien_bullets.sprites():
                bullet.draw_alien_bullet()
            self.ship.blitme()
            self.shield.draw_shield()
            self.aliens.draw(self.screen)
            self.sb.show_score()
            #如果游戏处于非活动状态，就绘制Play按钮
            if not self.stats.game_active:
                self.play_button.draw_button()
            
            # 让最近绘制的屏幕可见
            pygame.display.flip()
    

if __name__ == '__main__':
    #创建实例并运行游戏
    ai = AlienInvasion()
    ai.run_game()