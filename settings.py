class Settings:
    """存储游戏《外星人入侵》中所有设置类"""
    def __init__(self):
        """初始化游戏的静态设置"""
        #屏幕设置
        self.screen_width = 1200
        self.screen_height = 800
        self.bg_color = (230, 230, 230)

       
        #子弹设置
        self.bullet_width = 4
        self.bullet_height  = 15
        self.bullet_color = (60, 60, 60)
        self.bullets_allowed = 5
        # 在 __init__ 方法中添加：
        self.alien_bullets_allowed = 6  # 屏幕上最多允许同时存在 3 颗外星人子弹
        #外星人设置
        self.alien_bullet_speed = 1.0
        self.alien_shoot_probability = 0.01  # 每次更新时每个外星人射击的机率
       
        self.fleet_drop_speed = 10

        self.ship_limit = 3
        #以什么速度加快游戏的节奏
        self.speedup_scale = 1.5
        #外星人分数的提高速度
        self.score_scale = 1.5



        self.initialize_dynamic_settings()
    
    def initialize_dynamic_settings(self):
        """初始化随游戏进行而变化的设置"""
        self.bullet_speed = 4.0
        self.alien_speed = 1.0
         #飞船的设置
        self.ship_speed = 6

        #fleet_direction 为1表示向右移动，为-1表示向左移动
        self.fleet_direction = 1
        #记分设置
        self.alien_points = 50
    
    def easy_speed(self):
        """提高速度设置的值"""
        self.speedup_scale = 1.5
        self.ship_speed *= self.speedup_scale
        self.bullet_speed *= self.speedup_scale
        self.alien_speed *= self.speedup_scale

        self.aliens_points = int(self.alien_points * self.score_scale)
        
    def middle_speed(self):
        """中级难度设置的值"""
        self.speedup_scale1 = 2
        self.ship_speed *= self.speedup_scale1
        self.bullet_speed *= self.speedup_scale1
        self.alien_speed *= self.speedup_scale1

    def hole_speed(self):
        """中级难度设置的值"""
        self.speedup_scale2 = 3
        self.ship_speed *= self.speedup_scale2
        self.bullet_speed *= self.speedup_scale2
        self.alien_speed *= self.speedup_scale2

