import pyxel
import random

import settings
import shop


STATE_SELECT_UPDATE = 'STATE_SELECT_UPDATE'
UPDATES = ['INCREASE\nWALK\nSPEED',
           'INCREASE\nHP',
           'INCREASE\nORB\nSIZE',
           'INCREASE\nORB\nDISTANCE',
           'INCREASE\nORB\nSPEED',
           'FREEZE\nALL\nENEMIES',
           'RESTORE\nFULL\nHP',
           'TELEPORT\nALL\nENEMIES'
           ]

class State:
    def __init__(self, player, enemies):

        self.screen = settings.SCREEN_START

        # Запоминаем переданные данные
        self.player = player
        self.enemies = enemies

        self.state = None
        self.level = 1
        self.score_for_level = 2 ** self.level
        self.score = 0
        self.score_total = 0
        self.hp = 3
        self.hp_max = self.hp
        self.coins = 0
        self.shop_open = False
        self.shop_bought = {name: 0 for name, _ in shop.ITEMS}
        self.shop_offers = []
        shop.roll(self)
        self.shop_msg = ''
        self.shop_msg_t = 0
        self.coin_pops = []

        # Параметры прогресс-бара
        self.w = 0
        self.h = 9
        self.update_progress_bar()
        self.updates = random.sample(UPDATES, 3)
        self.block = 50

        # Доска достижений
        self.board = None

        # Параметр для апдейта "заморозка"
        self.freeze_started = -1000

    def draw(self):

        # Заполняем прогресс-бар
        pyxel.rect(x=0, y=pyxel.height-self.h, w=pyxel.width, h=self.h, col=pyxel.COLOR_GRAY)
        pyxel.rect(x=0, y=pyxel.height-self.h, w=self.w, h=self.h, col=pyxel.COLOR_RED)

        # Рисуем рамку прогресс-бара
        pyxel.rectb(x=0, y=pyxel.height-self.h, w=pyxel.width, h=self.h, col=pyxel.COLOR_RED)
        pyxel.text(x=pyxel.width/2-20, y=pyxel.height-7, s=f'LEVEL: {self.level}', col=pyxel.COLOR_BLACK)

        self.draw_coins()

        # Выбор апдейтов
        if self.state == STATE_SELECT_UPDATE:
            for i in range(3):
                x = pyxel.width/2-self.block*1.5+i*self.block
                y = pyxel.height/2-self.block/2
                pyxel.rect(x=x, y=y, w=self.block, h=self.block, col=pyxel.COLOR_RED)
                pyxel.rectb(x=x, y=y, w=self.block, h=self.block, col=pyxel.COLOR_PURPLE)
                pyxel.text(x=x+2, y=y+2, s=f'[{i+1}]', col=pyxel.COLOR_PURPLE)
                pyxel.text(x=x+2, y=y+12, s=self.updates[i], col=pyxel.COLOR_PURPLE)

            if any([pyxel.btnp(pyxel.KEY_1), pyxel.btnp(pyxel.KEY_2), pyxel.btnp(pyxel.KEY_3)]):
                self.score = 0
                self.level += 1
                self.score_for_level = 2 ** self.level
                one_block = pyxel.width / self.score_for_level
                self.w = one_block * self.score
                self.state = None
                update = {}

                if pyxel.btnp(pyxel.KEY_1):
                    update = self.updates[0]
                elif pyxel.btnp(pyxel.KEY_2):
                    update = self.updates[1]
                elif pyxel.btnp(pyxel.KEY_3):
                    update = self.updates[2]

                update_index = UPDATES.index(update)
                if update_index == 0:
                    self.player.speed += 0.25
                elif update_index == 1:
                    self.hp += 1
                    self.hp_max += 1
                elif update_index == 2:
                    self.player.orb_size += 1
                    self.player.refresh_orb()
                elif update_index == 3:
                    self.player.orb_distance += 8
                    self.player.refresh_orb()
                elif update_index == 4:
                    self.player.orb_speed -= 1
                elif update_index == 5:
                    self.freeze_started = pyxel.frame_count
                elif update_index == 6:
                    self.hp = self.hp_max
                elif update_index == 7:
                    for enemy in self.enemies.list:
                        enemy.generate_location()

                self.updates = random.sample(UPDATES, 3)
                shop.roll(self)

        if self.shop_open and self.state != STATE_SELECT_UPDATE:
            shop.draw(self)

    def add_coins(self, amount, x, y):
        """ Монеты за убийство: сразу на счёт и всплывающая цифра """
        self.coins += amount
        self.coin_pops.append({'x': x, 'y': y, 'n': amount, 't': 40})

    def tick_coins(self):
        alive = []
        for pop in self.coin_pops:
            pop['y'] -= 0.4
            pop['t'] -= 1
            if pop['t'] > 0:
                alive.append(pop)
        self.coin_pops = alive

    def draw_coins(self):
        x = pyxel.width - 46
        pyxel.circ(x=x, y=9, r=5, col=pyxel.COLOR_YELLOW)
        pyxel.circb(x=x, y=9, r=5, col=pyxel.COLOR_ORANGE)
        pyxel.text(x=x + 8, y=6, s=str(self.coins), col=pyxel.COLOR_BLACK)
        pyxel.text(x=x - 36, y=6, s='B shop', col=pyxel.COLOR_DARK_BLUE)

        for pop in self.coin_pops:
            pyxel.circ(x=pop['x'], y=pop['y'], r=3, col=pyxel.COLOR_YELLOW)
            pyxel.text(x=pop['x'] + 6, y=pop['y'] - 2, s=f'+{pop["n"]}', col=pyxel.COLOR_BLACK)

    def update_progress_bar(self):
        """ Увеличиваем счёт """

        # Просчитываем ширину прогресс бара
        one_block = pyxel.width / self.score_for_level
        self.w = one_block * self.score

        # Рисуем обновления, когда достигли уровня
        if self.score == self.score_for_level:
            self.state = STATE_SELECT_UPDATE
            self.shop_open = False
