import random

import pyxel

import settings


# Название и цена. Эффекты те же, что у прокачки за уровень.
ITEMS = [
    ('HEAL', 20),
    ('WALK SPEED', 6),
    ('ORB SPEED', 6),
    ('ORB RANGE', 8),
    ('ORB SIZE', 10),
    ('MAX HP', 12),
    ('FREEZE', 15),
]

PRICES = dict(ITEMS)
OFFER_COUNT = 3

KEYS = [
    pyxel.KEY_1,
    pyxel.KEY_2,
    pyxel.KEY_3,
]


def roll(state):
    """ Три силы на этот уровень. На следующем уровне набор другой. """
    fresh = [name for name, _ in ITEMS if state.shop_bought[name] < settings.SHOP_MAX_BUYS]
    sold = [name for name, _ in ITEMS if name not in fresh]
    if len(fresh) >= OFFER_COUNT:
        state.shop_offers = random.sample(fresh, OFFER_COUNT)
        return
    picked = list(fresh)
    need = OFFER_COUNT - len(picked)
    if sold and need:
        picked.extend(random.sample(sold, min(need, len(sold))))
    state.shop_offers = picked


def handle_input(state):
    """ Покупка по клавишам 1–3. Магазин ставит игру на паузу. """
    if state.shop_msg_t > 0:
        state.shop_msg_t -= 1

    for i, key in enumerate(KEYS):
        if pyxel.btnp(key) and i < len(state.shop_offers):
            try_buy(state, i)


def try_buy(state, index):
    name = state.shop_offers[index]
    price = PRICES[name]
    if state.shop_bought[name] >= settings.SHOP_MAX_BUYS:
        say(state, 'MAX 5')
        return
    if state.coins < price:
        say(state, 'NEED COINS')
        return
    if name == 'HEAL' and state.hp >= state.hp_max:
        say(state, 'HP IS FULL')
        return
    if name == 'ORB SPEED' and state.player.orb_speed <= 1:
        say(state, 'ALREADY MAX')
        return

    state.coins -= price
    state.shop_bought[name] += 1
    apply(state, name)
    say(state, 'BOUGHT')


def apply(state, name):
    player = state.player
    if name == 'HEAL':
        state.hp = state.hp_max
    elif name == 'WALK SPEED':
        player.speed += 0.25
    elif name == 'ORB SPEED':
        player.orb_speed = max(1, player.orb_speed - 1)
    elif name == 'ORB RANGE':
        player.orb_distance += 8
        player.refresh_orb()
    elif name == 'ORB SIZE':
        player.orb_size += 1
        player.refresh_orb()
    elif name == 'MAX HP':
        state.hp += 1
        state.hp_max += 1
    elif name == 'FREEZE':
        state.freeze_started = pyxel.frame_count


def say(state, text):
    state.shop_msg = text
    state.shop_msg_t = 40


def draw(state):
    x, y, w, h = 70, 78, 260, 148
    pyxel.rect(x=x, y=y, w=w, h=h, col=pyxel.COLOR_BLACK)
    pyxel.rectb(x=x, y=y, w=w, h=h, col=pyxel.COLOR_YELLOW)
    pyxel.text(x=x + 8, y=y + 8, s=f'SHOP  LV {state.level}', col=pyxel.COLOR_YELLOW)
    pyxel.text(x=x + 150, y=y + 8, s=f'COINS: {state.coins}', col=pyxel.COLOR_YELLOW)

    for i, name in enumerate(state.shop_offers):
        price = PRICES[name]
        row_y = y + 28 + i * 26
        bought = state.shop_bought[name]
        maxed = bought >= settings.SHOP_MAX_BUYS
        affordable = state.coins >= price and not maxed
        col = pyxel.COLOR_WHITE if affordable else pyxel.COLOR_GRAY
        pyxel.text(x=x + 8, y=row_y, s=f'[{i + 1}]  {name}  {bought}/{settings.SHOP_MAX_BUYS}', col=col)
        pyxel.text(x=x + 200, y=row_y, s=str(price), col=pyxel.COLOR_YELLOW)

    if state.shop_msg_t > 0:
        pyxel.text(x=x + 8, y=y + h - 28, s=state.shop_msg, col=pyxel.COLOR_ORANGE)

    pyxel.text(x=x + 8, y=y + h - 14, s='[ B ] close', col=pyxel.COLOR_LIGHT_BLUE)
