"""Background images, loaded and scaled once for the whole game.

Every screen used to load its background from disk when it opened. That
is quick on desktop, but in the browser (WebAssembly) decoding a large
image takes long enough to stall the frame, and while a frame stalls the
browser runs out of audio: the music stutters right when a button is
pressed. Here each background is decoded the first time and then reused,
and preload() decodes them all at startup, before any music plays.

Usage:
    from utils import images

    self.background = images.background(PATHS.IMAGE_PATH_MENU)

The surfaces are shared between screens: draw them onto the screen, never
draw onto them.
"""

import pygame

from config import GAME, PATHS

_cache = {}


def background(path, size=None):
    """A background scaled to the screen (or to `size`), decoded only once."""
    size = tuple(size or GAME.SCREEN_SIZE)
    key = (str(path), size)
    surface = _cache.get(key)
    if surface is None:
        surface = pygame.transform.scale(pygame.image.load(str(path)).convert(), size)
        _cache[key] = surface
    return surface


def preload():
    """Decode every background now, so opening a screen never has to.

    Call it once, after the window exists (convert() needs a display) and
    before the first music starts.
    """
    for name in dir(PATHS):
        if name.startswith("IMAGE_PATH_") and _is_background(name):
            try:
                background(getattr(PATHS, name))
            except (pygame.error, FileNotFoundError):
                pass   # a missing image fails later, where it is used, with a clear error


#: Paths in config/paths.py that are full-screen backgrounds (the rest are
#: sprites and icons, loaded with their own size and transparency).
BACKGROUND_NAMES = ("MENU", "LOADING", "GAME", "CREDITS", "INSTRUCTIONS",
                    "HIGHSCORES", "SETTINGS")


def _is_background(name):
    return name.removeprefix("IMAGE_PATH_") in BACKGROUND_NAMES
