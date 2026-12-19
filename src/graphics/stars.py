import random
import pygame

from config import DEFAULT_STAR_COUNT, MAX_STARS, STAR_COLORS


class StarField:

    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.count = DEFAULT_STAR_COUNT
        self.seed = 42

        self.surface = pygame.Surface(
            (width, height),
            pygame.SRCALPHA
        )

        self.generate()

    def generate(self):
        self.surface.fill((0, 0, 0, 0))

        rng = random.Random(self.seed)

        for _ in range(self.count):

            x = rng.randrange(self.width)
            y = rng.randrange(self.height)

            color = rng.choice(STAR_COLORS)
            brightness = rng.randint(70, 230)

            # Occasionally generate a larger star
            if rng.random() < 0.05:

                glow = (*color, 70)

                pygame.draw.line(
                    self.surface,
                    glow,
                    (x - 1, y),
                    (x + 1, y)
                )

                pygame.draw.line(
                    self.surface,
                    glow,
                    (x, y - 1),
                    (x, y + 1)
                )

                self.surface.set_at(
                    (x, y), (*color, 255)
                )

            else:
                self.surface.set_at(
                    (x, y), (*color, brightness)
                )

    def set_count(self, count):
        count = max(0, min(MAX_STARS, int(count)))

        if count != self.count:
            self.count = count
            self.generate()

    def randomize(self):
        self.seed = random.randrange(2**32)
        self.generate()