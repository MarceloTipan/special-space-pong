"""Game obstacle: a rectangular hitbox with an asteroid sprite on top.

Collision uses the Rect (predictable physics), but the sprite is drawn
over it, slightly larger and slowly spinning, so it looks organic.
Rotations are pre-computed once (caching beats rotating every frame).

An asteroid can also drift: it moves inside a band of the field (so it
never gets in front of a paddle) and bounces off the band's edges, off
the other asteroids and off "keep-out" areas such as the serve point.
"""

import pygame


class Obstacle:
    """Asteroid: a collision rectangle with a spinning sprite on top."""

    #: Pre-rendered rotation frames (one every 360/N degrees).
    ROTATION_STEPS = 36

    #: The sprite is drawn larger than the hitbox so its jagged edges stick
    #: out and the bounce never looks like it happens early.
    SPRITE_SCALE = 1.35

    #: Cache of pre-rotated sprites, shared by all asteroids using the same
    #: base image: {(image_id, size): (scaled sprite, [frames or None...])}.
    #: Frames are rotated the first time they are drawn, not all up front:
    #: rotating them all at once stalled the game for a moment when a level
    #: started (and in the browser, that stall cut the music).
    _rotation_cache = {}

    def __init__(self, rect, base_image, spin_speed=20, angle_offset=0,
                 velocity=(0.0, 0.0), bounds=None):
        """Create an obstacle.

        Args:
            rect: pygame.Rect used for collision.
            base_image: Asteroid surface (with alpha), or None to draw a block.
            spin_speed: Spin rate in degrees per second.
            angle_offset: Starting angle, so they don't all spin in sync.
            velocity: Drift (vx, vy) in px/s; (0, 0) for a still asteroid.
            bounds: Rect the asteroid must stay inside while drifting.
        """
        self.rect = rect
        self.spin_speed = spin_speed
        self.angle = angle_offset
        self.vx, self.vy = velocity
        self.bounds = bounds
        # Float position: a Rect only holds whole pixels, and slow drifts
        # would round to zero every frame
        self.x, self.y = float(rect.x), float(rect.y)

        # No sprite: skip pre-rotation (the scene draws it as a neon block)
        if base_image is None:
            self.frames = None
            return

        sprite_size = int(max(rect.width, rect.height) * self.SPRITE_SCALE)
        self._scaled, self.frames = self._get_frames(base_image, sprite_size)

    @classmethod
    def _get_frames(cls, base_image, size):
        """Return (and cache) the scaled sprite and its rotation frames at
        'size' (empty slots until each frame is first drawn)."""
        key = (id(base_image), size)
        if key not in cls._rotation_cache:
            scaled = pygame.transform.smoothscale(base_image, (size, size))
            cls._rotation_cache[key] = (scaled, [None] * cls.ROTATION_STEPS)
        return cls._rotation_cache[key]

    @property
    def moving(self):
        return self.vx != 0 or self.vy != 0

    def update(self, dt):
        self.angle = (self.angle + self.spin_speed * dt) % 360
        if not self.moving:
            return
        self.x += self.vx * dt
        self.y += self.vy * dt
        if self.bounds is not None:
            # Bounce off the band's edges (direction set explicitly, never
            # flipped, so it can't get stuck outside)
            b = self.bounds
            if self.x < b.left:
                self.x, self.vx = b.left, abs(self.vx)
            elif self.x + self.rect.width > b.right:
                self.x, self.vx = b.right - self.rect.width, -abs(self.vx)
            if self.y < b.top:
                self.y, self.vy = b.top, abs(self.vy)
            elif self.y + self.rect.height > b.bottom:
                self.y, self.vy = b.bottom - self.rect.height, -abs(self.vy)
        self.rect.topleft = (round(self.x), round(self.y))

    def push_out_of(self, other):
        """Bounce off a still rect (e.g. the serve area): reflect the velocity
        on the side it came in from and step back out."""
        overlap_x = min(self.rect.right, other.right) - max(self.rect.left, other.left)
        overlap_y = min(self.rect.bottom, other.bottom) - max(self.rect.top, other.top)
        if overlap_x <= 0 or overlap_y <= 0:
            return
        if overlap_x < overlap_y:
            side = -1 if self.rect.centerx < other.centerx else 1
            self.x += side * overlap_x
            self.vx = side * abs(self.vx)
        else:
            side = -1 if self.rect.centery < other.centery else 1
            self.y += side * overlap_y
            self.vy = side * abs(self.vy)
        self.rect.topleft = (round(self.x), round(self.y))

    def draw(self, screen):
        if self.frames is None:
            return   # no sprite: the scene's neon fallback draws it
        index = int(self.angle / (360 / self.ROTATION_STEPS)) % self.ROTATION_STEPS
        frame = self.frames[index]
        if frame is None:   # first time at this angle: rotate it and keep it
            frame = pygame.transform.rotozoom(
                self._scaled, index * (360 / self.ROTATION_STEPS), 1.0)
            self.frames[index] = frame
        screen.blit(frame, frame.get_rect(center=self.rect.center))

    # ------------------------------------------------------------------
    # Rect-like interface, so collision code can treat it as its hitbox
    # ------------------------------------------------------------------
    def colliderect(self, other):
        return self.rect.colliderect(other)

    def inflate(self, x, y):
        return self.rect.inflate(x, y)

    @property
    def left(self):
        return self.rect.left

    @property
    def right(self):
        return self.rect.right

    @property
    def top(self):
        return self.rect.top

    @property
    def bottom(self):
        return self.rect.bottom

    @property
    def centerx(self):
        return self.rect.centerx

    @property
    def centery(self):
        return self.rect.centery


def separate(obstacles, keep_out=()):
    """Bounce drifting asteroids off each other and off keep-out rects.

    Two drifting asteroids that touch swap their speeds along the axis
    they met on (like two equal billiard balls); one that hits a still
    asteroid just bounces. Either way they are pushed apart, so they never
    look like they pass through each other.

    Args:
        obstacles: The level's obstacles.
        keep_out: Rects no drifting asteroid may enter (e.g. the serve point).
    """
    for i, a in enumerate(obstacles):
        for b in obstacles[i + 1:]:
            movers = [o for o in (a, b) if o.moving]
            if not movers or not a.rect.colliderect(b.rect):
                continue
            overlap_x = min(a.rect.right, b.rect.right) - max(a.rect.left, b.rect.left)
            overlap_y = min(a.rect.bottom, b.rect.bottom) - max(a.rect.top, b.rect.top)
            axis = "x" if overlap_x < overlap_y else "y"
            overlap = overlap_x if axis == "x" else overlap_y
            # Which way a has to go to leave b (-1: left/up, 1: right/down)
            a_center = a.rect.centerx if axis == "x" else a.rect.centery
            b_center = b.rect.centerx if axis == "x" else b.rect.centery
            away = {a: -1 if a_center < b_center else 1}
            away[b] = -away[a]

            speed = "v" + axis
            if len(movers) == 2:   # equal masses: they trade speeds on that axis
                va, vb = getattr(a, speed), getattr(b, speed)
                setattr(a, speed, vb)
                setattr(b, speed, va)
            for o in movers:
                setattr(o, axis, getattr(o, axis) + away[o] * overlap / len(movers))
                setattr(o, speed, away[o] * abs(getattr(o, speed)))   # always apart
                o.rect.topleft = (round(o.x), round(o.y))

    for obstacle in obstacles:
        if obstacle.moving:
            for area in keep_out:
                obstacle.push_out_of(area)
