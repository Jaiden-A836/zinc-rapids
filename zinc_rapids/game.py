"""Rules of Zinc Rapids, a dodging game.

Movement is "Frog Hop" (One hop in any direction), the hazards are
"Falling Rocks" (Rocks that rain down faster over time) and the rules follow
"Distance Ramp" (Survive as long as you can while it speeds up). The longer you last, the faster and
busier it gets.
"""

from .base import (
    DIRECTIONS, DOWN, LEFT, LOST, RIGHT, RUNNING, UP, WAIT, WON,
    BaseGame, Hazard, clamp, roll, sign,
)

WIDTH = 15
HEIGHT = 16
TURN_LIMIT = 682
TICK_MS = 99
LEVEL_NAME = "Level"
REALTIME = True
JUMPING = False
DEFAULT_SEED = 652274067
HAZARD_BASE = 2
COIN_BASE = 3
SAFE, SEEN, STREAK = 0, 1, 2


def snap_x(x):
    """Spawn columns stay on the plain grid."""
    return x


def move_player(game, command):
    """One hop in any of the four directions per tick."""
    dx, dy = DIRECTIONS.get(command, (0, 0))
    game.px = clamp(game.px + dx, 0, WIDTH - 1)
    game.py = clamp(game.py + dy, 0, HEIGHT - 1)



def seed_hazards(game):
    """A few rocks are already on their way down when the game starts."""
    for _ in range(HAZARD_BASE):
        x, y = random_cell(game, 0, HEIGHT // 2)
        game.hazards.append(Hazard(x, y, 0, 1))


def add_hazard(game):
    """Every level adds one more rock."""
    x, y = random_cell(game, 0, 0)
    game.hazards.append(Hazard(x, y, 0, 1))


def advance_hazards(game):
    """Rocks fall every other tick at first and every tick from level three on. New rocks
    appear at the top more and more often and leave the field at the bottom."""
    if game.wave >= 3 or game.every(2):
        for rock in game.hazards:
            rock.y += rock.dy
        game.hazards = [rock for rock in game.hazards if rock.y < HEIGHT]
    if game.every(max(7 - game.wave, 2)):
        x, y = random_cell(game, 0, 0)
        game.hazards.append(Hazard(x, y, 0, 1))



MAX_LIVES = 1
TIMER_LABEL = ""
PUSH_UP = False


def evaluate_rules(game):
    """Every tick survived scores a point and every hundred ticks the game moves up a level.
    Coins are worth twenty-five points."""
    game.score += 1
    take_coins(game, 25)
    top_up_coins(game)
    if game.every(100):
        game.wave += 1
        game.event = "level"



def start_cell():
    return (snap_x(WIDTH // 2), HEIGHT - 1)


def respawn(game):
    game.px, game.py = start_cell()
    game.vx = game.vy = 0
    game.aux[SAFE] = 10


def lose_life(game):
    game.lives = max(game.lives - 1, 0)
    game.event = "hit"
    game.aux[STREAK] = 0
    if game.lives == 0:
        game.status = LOST
    else:
        respawn(game)


def random_cell(game, min_y, max_y):
    """A random cell between rows `min_y` and `max_y` in a column the player can use."""
    return (snap_x(roll(game.rng, 0, WIDTH - 1)), roll(game.rng, min_y, max_y))


def take_coins(game, points):
    game.score += game.collect_targets() * points


def top_up_coins(game):
    """Keep a few coins on the field."""
    while len(game.targets) < COIN_BASE:
        cell = random_cell(game, 1, max(HEIGHT - 3, 1))
        if cell not in game.targets:
            game.targets.append(cell)


def resolve_contacts(game):
    """Lose a life when a hazard shares the player's cell."""
    if game.hazard_hit() and game.aux[SAFE] == 0:
        lose_life(game)


class Game(BaseGame):
    """The complete state of one game."""

    LEVEL_NAME = LEVEL_NAME
    REALTIME = REALTIME
    JUMPING = JUMPING
    TIMER_LABEL = TIMER_LABEL
    TURN_LIMIT = TURN_LIMIT
    TICK_MS = TICK_MS

    def __init__(self, seed=DEFAULT_SEED):
        super().__init__(seed, WIDTH, HEIGHT, MAX_LIVES)
        respawn(self)
        seed_hazards(self)
        top_up_coins(self)
        self.aux[SEEN] = 1

    def step(self, command):
        """Play one tick. Does nothing once the game is over."""
        if self.status != RUNNING:
            return
        before = self.score
        self.event = "move"
        self.turn += 1
        move_player(self, command)
        resolve_contacts(self)
        if self.status == RUNNING:
            advance_hazards(self)
            resolve_contacts(self)
        if self.status == RUNNING:
            evaluate_rules(self)
        if self.aux[SEEN] != self.wave:
            self.aux[SEEN] = self.wave
            add_hazard(self)
        self.aux[SAFE] = max(self.aux[SAFE] - 1, 0)
        if self.status == RUNNING and self.turn >= TURN_LIMIT:
            self.status = WON
        self.settle(before)

    def auto_input(self):
        """A simple computer player: try each move and keep the first one that is safe."""
        order = [UP] if PUSH_UP else []
        if self.targets:
            tx, ty = min(self.targets, key=lambda t: abs(t[0] - self.px) + abs(t[1] - self.py))
            if tx < self.px:
                order.append(LEFT)
            elif tx > self.px:
                order.append(RIGHT)
            if ty < self.py:
                order.append(UP)
            elif ty > self.py:
                order.append(DOWN)
        order += [WAIT, LEFT, RIGHT, UP, DOWN]
        for command in order:
            trial = self.clone()
            trial.step(command)
            if trial.status == RUNNING and trial.lives >= self.lives:
                return command
        return WAIT
