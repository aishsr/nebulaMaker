
import pygame
import numpy as np

from src.graphics.noise import generate_fractal_noise


class Brush:

    def __init__(self, color, radius, opacity, spacing):

        self.color = color
        self.radius = radius
        self.opacity = opacity
        self.spacing = spacing

        self.mask = self.create_mask()

        # Generate the cloud texture when we first paint
        self.noise = None
        self.noise_dimensions = None

        self.last_position = None
        self.remaining = self.spacing

        self.blend_mode = "normal"
        self.noise_seed = 42

    def create_mask(self):

        size = self.radius * 2

        y, x = np.ogrid[:size, :size]

        center = (size - 1) / 2

        distance = np.sqrt(
            (x - center) ** 2 +
            (y - center) ** 2
        )

        mask = np.clip(
            1 - distance / self.radius,
            0,
            1
        )

        return (mask ** 1.5).astype(np.float32)

    def prepare_noise(self, canvas):

        width, height = canvas.get_size()

        if self.noise_dimensions == (width, height):

            return

        texture = generate_fractal_noise(
            width,
            height,
            octaves=6,
            base_frequency=12,
            persistence=0.65,
            seed=self.noise_seed
        )

        # Pad the texture so brushes can reach canvas edges
        self.noise = np.pad(
            texture,
            self.radius,
            mode="edge"
        )

        self.noise_dimensions = (width, height)

    def create_stamp(self, x, y):

        size = self.radius * 2

        # Sample the noise underneath the brush
        texture = self.noise[
            y:y + size,
            x:x + size
        ]

        # Increase contrast in the cloud texture
        density = 0.08 + 0.92 * texture ** 1.5

        alpha = (
                self.mask * density * self.opacity * 255
        ).astype(np.uint8)

        color = np.array(self.color, dtype=np.float32)

        brightness = 0.80 + 0.20 * density
        rgb = color[None, None, :] * brightness[:, :, None]

        highlights = (density ** 3) * 0.12
        rgb = rgb + (255 - rgb) * highlights[:, :, None]

        rgb = np.clip(rgb, 0, 255).astype(np.uint8)

        # Add subtle highlights to denser gas
        highlights = (density ** 3) * 0.25

        rgb = rgb + (
            (255 - rgb) * highlights[:, :, None]
        )

        rgb = np.clip(rgb, 0, 255).astype(np.uint8)

        stamp = pygame.Surface(
            (size, size),
            pygame.SRCALPHA
        )

        # Pygame uses (x, y); NumPy uses (y, x)
        rgb_pixels = pygame.surfarray.pixels3d(stamp)
        rgb_pixels[:, :] = rgb.transpose(1, 0, 2)

        del rgb_pixels

        alpha_pixels = pygame.surfarray.pixels_alpha(stamp)
        alpha_pixels[:, :] = alpha.T

        del alpha_pixels

        return stamp

    def paint(self, canvas, position):

        self.prepare_noise(canvas)

        width, height = canvas.get_size()

        x = max(0, min(width - 1, round(position[0])))
        y = max(0, min(height - 1, round(position[1])))

        stamp = self.create_stamp(x, y)

        destination = (
            x - self.radius,
            y - self.radius
        )

        if self.blend_mode == "glow":

            canvas.blit(
                stamp.premul_alpha(),
                destination,
                special_flags=pygame.BLEND_RGB_ADD
            )

        else:

            canvas.blit(
                stamp,
                destination
            )

    def begin_stroke(self, canvas, position):
        self.noise_seed += 1
        self.noise_dimensions = None

        self.last_position = pygame.Vector2(position)
        self.remaining = self.spacing
        self.paint(canvas, position)

    def continue_stroke(self, canvas, position):

        if self.last_position is None:
            return

        start = self.last_position

        end = pygame.Vector2(position)

        distance = start.distance_to(end)

        if distance == 0:
            return

        direction = (end - start).normalize()

        traveled = self.remaining

        while traveled <= distance:

            point = start + direction * traveled

            self.paint(canvas, point)

            traveled += self.spacing

        self.remaining = traveled - distance

        self.last_position = end

    def end_stroke(self):

        self.last_position = None

        self.remaining = self.spacing

    def set_radius(self, radius):

        radius = max(1, int(radius))

        if self.radius == radius:
            return

        self.radius = radius

        # Recreate the radial mask at the new size
        self.mask = self.create_mask()

        # Regenerate the padded noise field when needed
        self.noise = None
        self.noise_dimensions = None