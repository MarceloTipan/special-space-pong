"""Pause/resume button: an image per state, or a drawn icon if there are none."""

import pygame

from config import UI


class PauseButton:
    """Square button whose icon reflects the pause state.

    Same update/draw interface as the other ui components, so it can live in
    the same button list.
    """

    HOVER_ZOOM = 1.08   #: the icon grows a little under the mouse

    def __init__(self, pos, size, action, is_paused, audio=None,
                 pause_image_path=None, play_image_path=None, touch_padding=0):
        """Create a pause button.

        Args:
            pos: Center (x, y) of the button.
            size: Side of the square, in pixels.
            action: Callback run on click.
            is_paused: Callable returning whether the game is paused; picks
                the icon (play while paused, pause bars otherwise).
            pause_image_path: Image shown while playing (optional).
            play_image_path: Image shown while paused (optional). Without both
                images the icon is drawn.
            touch_padding: Extra invisible margin around the button that also
                counts as a click, so it is easy to hit with a finger.
        """
        self.size = size
        self.rect = pygame.Rect(0, 0, size, size)
        self.rect.center = pos
        self.hit_rect = self.rect.inflate(touch_padding * 2, touch_padding * 2)
        self.action = action
        self.is_paused = is_paused
        self.audio = audio
        self.hovered = False

        self.images = None
        if pause_image_path and play_image_path:
            try:
                self.images = {
                    paused: self._load(path, size)
                    for paused, path in ((False, pause_image_path), (True, play_image_path))
                }
            except (pygame.error, FileNotFoundError):
                print("[PauseButton] Could not load the icons, drawing them instead")

    @staticmethod
    def _load(path, size):
        image = pygame.image.load(str(path)).convert_alpha()
        return pygame.transform.smoothscale(image, (size, size))

    def update(self, mouse_pos, clicked):
        was_hovered = self.hovered
        self.hovered = self.hit_rect.collidepoint(mouse_pos)
        if self.hovered and not was_hovered and self.audio:
            self.audio.play_hover()
        if self.hovered and clicked:
            if self.audio:
                self.audio.play_click()
            self.action()

    def draw(self, screen):
        if self.images:
            image = self.images[bool(self.is_paused())]
            if self.hovered:
                grow = int(self.size * self.HOVER_ZOOM)
                image = pygame.transform.smoothscale(image, (grow, grow))
            screen.blit(image, image.get_rect(center=self.rect.center))
            return

        color = UI.COLORS["WHITE"] if self.hovered else UI.COLORS["YELLOW"]
        pygame.draw.rect(screen, color, self.rect, width=3, border_radius=4)
        cx, cy = self.rect.center
        s = self.rect.width // 4
        if self.is_paused():
            pygame.draw.polygon(screen, color, [
                (cx - s + 2, cy - s), (cx - s + 2, cy + s), (cx + s, cy)])
        else:
            pygame.draw.rect(screen, color, (cx - s, cy - s, s - 2, 2 * s))
            pygame.draw.rect(screen, color, (cx + 2, cy - s, s - 2, 2 * s))
