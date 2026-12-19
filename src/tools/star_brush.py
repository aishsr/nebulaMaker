import math
import random
import pygame


class StarBrush:

    def __init__(self, brush):
        self.brush = brush
        self.spacing = 8
        self.remaining = self.spacing
        self.last_position = None

    def draw_star(self, canvas, x, y, sparkle=False):

        x = round(x)
        y = round(y)

        if not canvas.get_rect().collidepoint(x, y):
            return

        color = (255, 255, 255)
        opacity = 255

        if sparkle:

            glow = (*color, round(opacity * 0.4))

            pygame.draw.line(
                canvas, glow,
                (x - 2, y),
                (x + 2, y)
            )

            pygame.draw.line(
                canvas, glow,
                (x, y - 2),
                (x, y + 2)
            )

            canvas.set_at((x, y), (*color, opacity))

        else:
            alpha = round(
                opacity * random.uniform(0.4, 1.0)
            )

            canvas.set_at((x, y), (*color, alpha))

    def sprinkle(self, canvas, position, sparkle=False):

        x, y = position

        # Occasionally place a radiant star
        if sparkle or random.random() < 0.18:
            self.draw_star(canvas, x, y, sparkle=True)

        # Scatter tiny stars around the brush
        for _ in range(4):

            angle = random.uniform(0, math.tau)

            distance = (
                math.sqrt(random.random())
                * self.brush.radius
            )

            star_x = x + math.cos(angle) * distance
            star_y = y + math.sin(angle) * distance

            self.draw_star(canvas, star_x, star_y)

    def begin_stroke(self, canvas, position):

        self.last_position = pygame.Vector2(position)
        self.remaining = self.spacing

        self.sprinkle(canvas, position, sparkle=True)

    def continue_stroke(self, canvas, position):

        if self.last_position is None:
            self.begin_stroke(canvas, position)
            return

        start = self.last_position
        end = pygame.Vector2(position)

        distance = start.distance_to(end)

        if distance == 0:
            return

        direction = (end - start).normalize()

        travelled = self.remaining

        while travelled <= distance:

            point = start + direction * travelled

            self.sprinkle(canvas, point)

            travelled += self.spacing

        self.remaining = travelled - distance
        self.last_position = end

    def end_stroke(self):
        self.last_position = None
        self.remaining = self.spacing