import numpy as np
import pygame


class ColourQuantizer:

    def __init__(self, levels=8):
        self.levels = max(2, int(levels))

        self._last_pixels = None
        self._last_levels = None
        self._cached_surface = None

    def apply(self, surface):

        pixels = pygame.surfarray.array3d(surface)

        # Avoid recalculating unchanged artwork
        if (
            self._cached_surface is not None
            and self._last_levels == self.levels
            and np.array_equal(pixels, self._last_pixels)
        ):
            return self._cached_surface

        # Normalize RGB values
        rgb = pixels.astype(np.float32) / 255.0

        # Extract brightness while preserving hue
        brightness = np.max(
            rgb,
            axis=2,
            keepdims=True
        )

        # Reduce brightness to discrete levels
        quantized = (
            np.round(brightness * (self.levels - 1))
            / (self.levels - 1)
        )

        # Calculate brightness adjustment
        scale = np.divide(
            quantized,
            brightness,
            out=np.zeros_like(brightness),
            where=brightness > 0
        )

        # Preserve original RGB proportions
        result = rgb * scale

        result = np.clip(
            np.round(result * 255),
            0,
            255
        ).astype(np.uint8)

        # Preserve the original surface format
        output = surface.copy()

        rgb_pixels = pygame.surfarray.pixels3d(output)
        rgb_pixels[:, :, :] = result
        del rgb_pixels

        # Cache the result
        self._last_pixels = pixels.copy()
        self._last_levels = self.levels
        self._cached_surface = output

        return output