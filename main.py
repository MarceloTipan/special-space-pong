"""Entry point: python main.py (desktop) or pygbag . (browser)."""

import asyncio

import pygame

from core import director
from scenes import menu
from utils import images, settings
from utils.i18n import set_language
from utils.runtime import WEB

#: Audio samples the mixer prepares at a time. A bigger buffer adds a little
#: delay to sounds but survives longer frames without running dry. In the
#: browser the game and the audio share one thread: a slow frame there means
#: an audible gap, so it gets the bigger one.
AUDIO_BUFFER = 2048 if WEB else 1024


async def main():
    """Load the settings, open the window and run the game from the menu."""
    settings.load()
    set_language(settings.get("language"))

    # Before pygame.init(): 44.1 kHz, 16-bit stereo, like the audio files
    pygame.mixer.pre_init(44100, -16, 2, AUDIO_BUFFER)
    pygame.init()
    app = director.Director()
    images.preload()   # decode every background now, before the music starts
    app.change_scene(menu.Menu(app))
    await app.loop()
    pygame.quit()

# pygbag needs this exact call at the end of main.py, with nothing after it
asyncio.run(main())
