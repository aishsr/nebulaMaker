import pygame

from config import BACKGROUND_PRESETS


class SpaceBackground:

    def __init__(self):
        self.presets = BACKGROUND_PRESETS
        self.index = 0

    @property
    def color(self):
        return self.presets[self.index][1]

    @property
    def name(self):
        return self.presets[self.index][0]

    def select(self, index):
        self.index = index

    def compose(self, nebula):
        surface = pygame.Surface(nebula.get_size())
        surface.fill(self.color)

        surface.blit(
            nebula,
            (0, 0),
            special_flags=pygame.BLEND_RGB_ADD
        )

        return surface