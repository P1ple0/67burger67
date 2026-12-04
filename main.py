import pyxel
import random

import settings
from state import State
from player import Player
from enemies import Enemies
import scoreboard
import shop

"""
ЕЛИСЕЮ: Придумать название игры: УБВИЖ
ЕЛИСЕЮ: Нарисовать картинку для обложки
- Добавить Начальный экран
- Добавить дополнительные абилки:
    INCREASE\nHP\nREGENERATION
    ADD\nONE\nORB
    BECOME\nINVINCIBLE
    INCREASE\nATTACK
- Сделать веб-билд, зааплоадить на итч
"""


class App:
    def __init__(self):
        pyxel.init(400, 300, display_scale=3)  # 320x200
        pyxel.load("data.pyxres")

        # Загружаем картинку обложки
        pyxel.images[1].load(0, 0, "image.png")
        self.x = (pyxel.width-256)/2
        self.y = (pyxel.height-256)/2

        self.font = pyxel.Font("notcourier.ttf", 30)
        self.player = Player()
        self.enemies = Enemies(self.player)
        self.state = State(self.player, self.enemies)

        self.flowers = []
        for i in range(100):
            x = random.randint(0, pyxel.width)
            y = random.randint(0, pyxel.height)
            c = random.choice([(48, 16), (56, 16), (48, 24), (56, 24)])
            self.flowers.append([x, y, c[0], c[1]])

        pyxel.run(self.update, self.draw)

    def update(self):

        if self.state.screen == settings.SCREEN_START:
            if pyxel.btn(pyxel.KEY_SPACE):
                self.player = Player()
                self.enemies = Enemies(self.player)
                self.state = State(self.player, self.enemies)
                self.state.screen = settings.SCREEN_GAME

        elif self.state.screen == settings.SCREEN_GAME:
            if pyxel.frame_count % 200 == 0:
                #pyxel.screenshot()
                pass

            if pyxel.btnp(pyxel.KEY_B) and self.state.hp > 0 and not self.state.state:
                self.state.shop_open = not self.state.shop_open

            if self.state.hp > 0:
                self.state.tick_coins()
                if self.state.shop_open:
                    shop.handle_input(self.state)
                elif not self.state.state:
                    self.player.update()
                    self.enemies.update(self.state, self.player.points[self.player.point_index][0], self.player.points[self.player.point_index][1])
            else:
                self.state.shop_open = False
                self.state.screen = settings.SCREEN_SCORE

        elif self.state.screen == settings.SCREEN_SCORE:
            if pyxel.btn(pyxel.KEY_SPACE):
                self.state.screen = settings.SCREEN_START

    def draw(self):

        if self.state.screen == settings.SCREEN_START:
            pyxel.cls(pyxel.COLOR_BLACK)
            pyxel.blt(x=self.x, y=0, img=1, u=0, v=0, w=pyxel.width, h=pyxel.height)

            if pyxel.frame_count % 40 > 20:
                pyxel.text(x=110, y=pyxel.height-30, s='P r e s s   [ S P A C E ]   t o   s t a r t', col=pyxel.COLOR_YELLOW)

        elif self.state.screen == settings.SCREEN_GAME:

            pyxel.cls(pyxel.COLOR_LIME)

            for (x, y, u, v) in self.flowers:
                pyxel.blt(x=x, y=y, img=0, u=u, v=v, w=8, h=8, colkey=11)

            self.enemies.draw()
            self.player.draw()
            self.state.draw()

            # Рисуем жизни
            for i in range(self.state.hp_max):
                if self.state.hp > i:
                    pyxel.blt(x=i*20, y=1, img=0, u=0, v=64, w=16, h=16, colkey=pyxel.COLOR_LIGHT_BLUE)
                else:
                    pyxel.blt(x=i*20, y=1, img=0, u=32, v=64, w=16, h=16, colkey=pyxel.COLOR_LIGHT_BLUE)

        elif self.state.screen == settings.SCREEN_SCORE:

            pyxel.cls(pyxel.COLOR_BLACK)

            # Если игрок умер, сохраняем его статистику
            if not self.state.board:
                self.state.board = scoreboard.save(self.state.level, self.state.score_total)

            # pyxel.text(x=50, y=pyxel.height/2-35, s='G A M E  O V E R', col=pyxel.COLOR_RED, font=self.font)
            pyxel.text(x=50, y=10, s='#     Name            Date                         Level           Score', col=pyxel.COLOR_DARK_BLUE)
            pyxel.text(x=50, y=20, s='-'*75, col=pyxel.COLOR_DARK_BLUE)
            for i, stat in enumerate(self.state.board['results']):

                # Вычисляем отступ для формирования ровных столбиков
                space = (17 - len(stat['name'])) * ' '

                pyxel.text(x=50, y=30+i*10, s=f'{str(i+1).zfill(2)}.   {stat['name']}{space}{stat['date']}          {stat['level']}               {stat['score']}', col=stat['color'])

            if self.state.board['current']['index'] > 10:
                name = self.state.board['current']['name']
                space = (17 - len(name)) * ' '
                pyxel.text(x=50, y=140, s=f'{self.state.board['current']['index']}.   {name}{space}{self.state.board['current']['date']}          {self.state.board['current']['level']}               {self.state.board['current']['score']}', col=self.state.board['current']['color'])

            pyxel.text(x=110, y=pyxel.height-40, s='P r e s s   [ S P A C E ]   t o   s t a r t', col=pyxel.COLOR_GREEN)

App()
