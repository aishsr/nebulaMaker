import pygame
import numpy as np


class TemperatureFilter:

    def __init__(self):
        self.value = 0

    def set_value(self, value):
        self.value = max(-100, min(100, int(value)))

    def apply(self, surface):

        if self.value == 0:
            return surface.copy()

        pixels = pygame.surfarray.array3d(
            surface
        ).astype(np.float32)

        strength = self.value / 100

        if strength > 0:
            # Warm tones
            red = 1 + strength * 0.35
            green = 1 + strength * 0.05
            blue = 1 - strength * 0.35

        else:
            # Cool tones
            strength = abs(strength)

            red = 1 - strength * 0.35
            green = 1 + strength * 0.05
            blue = 1 + strength * 0.35

        pixels[:, :, 0] *= red
        pixels[:, :, 1] *= green
        pixels[:, :, 2] *= blue

        pixels = np.clip(pixels, 0, 255).astype(np.uint8)

        return pygame.surfarray.make_surface(pixels)