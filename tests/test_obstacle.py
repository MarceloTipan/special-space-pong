"""Drifting asteroids: they stay in their band, never overlap and keep the serve point clear."""

import random

import pygame

from game.obstacle import Obstacle, separate

BAND = pygame.Rect(40, 300, 1200, 400)
SERVE = pygame.Rect(0, 0, 120, 120)
SERVE.center = BAND.center


def make_field(count=5, speed=80, seed=3):
    rng = random.Random(seed)
    obstacles = []
    while len(obstacles) < count:
        rect = pygame.Rect(rng.randint(BAND.left, BAND.right - 110),
                           rng.randint(BAND.top, BAND.bottom - 26), 100, 24)
        if rect.colliderect(SERVE) or any(rect.colliderect(o.rect) for o in obstacles):
            continue
        velocity = (rng.choice((-1, 1)) * rng.uniform(0.5, 1) * speed,
                    rng.uniform(-0.6, 0.6) * speed)
        obstacles.append(Obstacle(rect, None, velocity=velocity, bounds=BAND))
    return obstacles


def run(obstacles, seconds=120, dt=1 / 60):
    for _ in range(int(seconds / dt)):
        for obstacle in obstacles:
            obstacle.update(dt)
        separate(obstacles, keep_out=(SERVE,))
        yield


def test_drifting_asteroids_stay_inside_their_band():
    obstacles = make_field()
    for _ in run(obstacles):
        assert all(BAND.contains(o.rect) for o in obstacles)


def test_drifting_asteroids_do_not_pass_through_each_other():
    obstacles = make_field(count=6, speed=120)
    worst = 0
    for _ in run(obstacles):
        for i, a in enumerate(obstacles):
            for b in obstacles[i + 1:]:
                clip = a.rect.clip(b.rect)
                worst = max(worst, min(clip.width, clip.height))
    assert worst <= 2   # at most a pixel or two of rounding, never crossing


def test_drifting_asteroids_keep_out_of_the_serve_area():
    obstacles = make_field()
    for _ in run(obstacles):
        assert not any(o.rect.colliderect(SERVE) for o in obstacles)


def test_still_asteroids_never_move():
    still = Obstacle(pygame.Rect(100, 400, 100, 24), None)
    drifting = Obstacle(pygame.Rect(260, 400, 100, 24), None, velocity=(-90, 0), bounds=BAND)
    for _ in run([still, drifting], seconds=10):
        pass
    assert still.rect.topleft == (100, 400)
    assert drifting.moving
