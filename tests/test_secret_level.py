"""The secret level is played on the clock: no hearts, the score decides, a tie
goes to a golden goal."""

import pygame
import pytest

from config import GAME
from game import levels


class _Audio:
    def __getattr__(self, name):
        return lambda *args, **kwargs: None


class _Director:
    audio = _Audio()
    dt = 1 / 60
    status = None


class _NoCamera:
    available = False
    hand_x = None

    def release(self):
        pass


@pytest.fixture
def game():
    # No pygame.quit() afterwards: fonts and images are cached for the whole run
    pygame.init()
    if pygame.display.get_surface() is None:
        pygame.display.set_mode(GAME.SCREEN_SIZE)
    from game.pong import Pong
    scene = Pong(_Director(), detector=_NoCamera())
    scene._start_level(levels.SECRET_LEVEL)
    scene.paused = False
    return scene


def time_up(game, player, enemy):
    game.goals_player, game.goals_enemy = player, enemy
    game.time_left = 0.01
    game._update_clock(0.1)


def test_the_secret_level_runs_on_a_clock_without_hearts(game):
    assert game.timed
    assert game.time_left == levels.SECRET.time_limit
    lives = game.lives
    game._lose_life(game.balls[0])          # the player misses
    assert game.lives == lives               # no heart lost...
    assert game.goals_enemy == 1             # ...just a goal for the enemy
    assert game.match_state == game.PLAYING


def test_ahead_when_time_runs_out_wins(game):
    time_up(game, player=3, enemy=1)
    assert game.match_state == game.VICTORY


def test_behind_when_time_runs_out_loses(game):
    time_up(game, player=1, enemy=2)
    assert game.match_state == game.LEVEL_LOST


def test_a_tie_goes_to_a_golden_goal(game):
    time_up(game, player=2, enemy=2)
    assert game.golden_goal
    assert game.match_state == game.PLAYING
    game._player_scores(game.balls[0])
    assert game.match_state == game.VICTORY


def test_conceding_the_golden_goal_loses(game):
    time_up(game, player=0, enemy=0)
    game._lose_life(game.balls[0])
    assert game.match_state == game.LEVEL_LOST


def test_goals_do_not_end_the_level_before_time(game):
    for _ in range(20):
        game._player_scores(game.balls[0])
    assert game.match_state == game.PLAYING


def test_campaign_levels_are_not_timed(game):
    game._start_level(1)
    assert not game.timed
