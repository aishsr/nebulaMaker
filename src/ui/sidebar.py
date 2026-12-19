
import pygame

from config import (
    SIDEBAR_WIDTH,
    WINDOW_HEIGHT,
    SIDEBAR_COLOR,
    COLOR_PALETTE,
    MIN_BRUSH_RADIUS,
    MAX_BRUSH_RADIUS,
    TEXT_COLOR,
    MUTED_TEXT_COLOR,
    ACCENT_COLOR
)
from config import MAX_STARS


class Sidebar:

    def __init__(self, brush, starfield, temperature, background):
        self.brush = brush
        self.starfield = starfield

        self.background = background

        self.background_swatches = [
            pygame.Rect(100 + i * 30, 700, 24, 24)
            for i in range(len(self.background.presets))
        ]

        self.title_font = pygame.font.Font(None, 28)
        self.font = pygame.font.Font(None, 22)
        self.small_font = pygame.font.Font(None, 18)

        self.active_slider = None

        # Colour swatches
        self.swatches = [
            pygame.Rect(
                20 + (i % 4) * 52,
                110 + (i // 4) * 52,
                42,
                42
            )
            for i in range(len(COLOR_PALETTE))
        ]

        # Slider tracks
        self.radius_slider = pygame.Rect(20, 280, 200, 6)
        self.opacity_slider = pygame.Rect(20, 360, 200, 6)

        # Blending mode buttons
        self.normal_button = pygame.Rect(20, 426, 96, 36)
        self.glow_button = pygame.Rect(124, 426, 96, 36)

        self.undo_button = pygame.Rect(
            20, WINDOW_HEIGHT - 65, 76, 40
        )

        self.clear_button = pygame.Rect(
            104, WINDOW_HEIGHT - 65, 116, 40
        )

        self.star_slider = pygame.Rect(
            20, 550, 200, 6
        )

        self.randomize_button = pygame.Rect(
            20, 575, 200, 36
        )

        self.star_slider = pygame.Rect(20, 550, 200, 6)
        self.randomize_button = pygame.Rect(20, 575, 200, 36)

        self.temperature = temperature

        self.temperature_slider = pygame.Rect(
            20, 680, 200, 6
        )

        self.active_tool = "cloud"

        self.cloud_tool_button = pygame.Rect(
            20, 50, 96, 26
        )

        self.star_tool_button = pygame.Rect(
            124, 50, 96, 26
        )

    def draw_text(
        self, screen, text, x, y,
        color=TEXT_COLOR, font=None
    ):

        font = font or self.font

        surface = font.render(str(text), True, color)

        screen.blit(surface, (x, y))

    def draw_slider(
        self, screen, rect, value, minimum, maximum
    ):

        fraction = (value - minimum) / (maximum - minimum)
        fraction = max(0, min(1, fraction))

        # Track
        pygame.draw.rect(
            screen,
            (55, 52, 64),
            rect,
            border_radius=3
        )

        # Filled portion
        filled = pygame.Rect(
            rect.x,
            rect.y,
            int(rect.width * fraction),
            rect.height
        )

        pygame.draw.rect(
            screen,
            ACCENT_COLOR,
            filled,
            border_radius=3
        )

        # Slider handle
        handle_x = rect.x + round(rect.width * fraction)

        pygame.draw.circle(
            screen,
            ACCENT_COLOR,
            (handle_x, rect.centery),
            8
        )

    def draw_button(
        self, screen, rect, label, selected=False
    ):

        background = (
            (83, 67, 108)
            if selected
            else (36, 34, 44)
        )

        pygame.draw.rect(
            screen,
            background,
            rect,
            border_radius=6
        )

        pygame.draw.rect(
            screen,
            ACCENT_COLOR if selected else (65, 61, 76),
            rect,
            width=1,
            border_radius=6
        )

        text = self.font.render(
            label,
            True,
            TEXT_COLOR
        )

        screen.blit(
            text,
            text.get_rect(center=rect.center)
        )

    def update_slider(self, mouse_x):

        if self.active_slider == "radius":

            rect = self.radius_slider

            fraction = (mouse_x - rect.x) / rect.width
            fraction = max(0, min(1, fraction))

            radius = round(
                MIN_BRUSH_RADIUS +
                fraction * (MAX_BRUSH_RADIUS - MIN_BRUSH_RADIUS)
            )

            self.brush.set_radius(radius)

        elif self.active_slider == "opacity":

            rect = self.opacity_slider

            fraction = (mouse_x - rect.x) / rect.width
            fraction = max(0, min(1, fraction))

            self.brush.opacity = round(
                0.05 + fraction * 0.95,
                2
            )

        elif self.active_slider == "stars":

            fraction = (
                               mouse_x - self.star_slider.x
                       ) / self.star_slider.width

            fraction = max(0, min(1, fraction))

            self.starfield.set_count(
                round(fraction * MAX_STARS)
            )

        elif self.active_slider == "temperature":

            fraction = (
                               mouse_x - self.temperature_slider.x
                       ) / self.temperature_slider.width

            fraction = max(0, min(1, fraction))

            self.temperature.set_value(
                round(-100 + fraction * 200)
            )

    def handle_event(self, event):

        if event.type == pygame.WINDOWFOCUSLOST:
            self.active_slider = None

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

            if event.pos[0] < SIDEBAR_WIDTH:

                # Colour palette
                for i, rect in enumerate(self.swatches):
                    if rect.collidepoint(event.pos):
                        self.brush.color = COLOR_PALETTE[i][1]
                        return "handled"

                # Brush radius slider
                if self.radius_slider.inflate(16, 24).collidepoint(event.pos):
                    self.active_slider = "radius"
                    self.update_slider(event.pos[0])
                    return "handled"

                # Opacity slider
                if self.opacity_slider.inflate(16, 24).collidepoint(event.pos):
                    self.active_slider = "opacity"
                    self.update_slider(event.pos[0])
                    return "handled"

                # Normal blend mode
                if self.normal_button.collidepoint(event.pos):
                    self.brush.blend_mode = "normal"
                    return "handled"

                # Glow blend mode
                if self.glow_button.collidepoint(event.pos):
                    self.brush.blend_mode = "glow"
                    return "handled"

                # NEW: Star density slider
                if self.star_slider.inflate(16, 24).collidepoint(event.pos):
                    self.active_slider = "stars"
                    self.update_slider(event.pos[0])
                    return "handled"

                # NEW: Randomize stars button
                if self.randomize_button.collidepoint(event.pos):
                    self.starfield.randomize()
                    return "handled"

                if self.temperature_slider.inflate(16, 24).collidepoint(event.pos):
                    self.active_slider = "temperature"
                    self.update_slider(event.pos[0])
                    return "handled"

                for i, rect in enumerate(self.background_swatches):

                    if rect.collidepoint(event.pos):
                        self.background.select(i)
                        return "handled"

                if self.undo_button.collidepoint(event.pos):
                    return "undo"

                if self.cloud_tool_button.collidepoint(event.pos):
                    self.active_tool = "cloud"
                    return "handled"

                if self.star_tool_button.collidepoint(event.pos):
                    self.active_tool = "stars"
                    return "handled"

                # Clear canvas button
                if self.clear_button.collidepoint(event.pos):
                    return "clear"

                return "handled"

        # Drag active slider
        if event.type == pygame.MOUSEMOTION:
            if self.active_slider:
                self.update_slider(event.pos[0])
                return "handled"

        # Release active slider
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.active_slider:
                self.active_slider = None
                return "handled"

        return None

    def render(self, screen):

        # Sidebar background
        pygame.draw.rect(
            screen,
            SIDEBAR_COLOR,
            (0, 0, SIDEBAR_WIDTH, WINDOW_HEIGHT)
        )

        self.draw_text(
            screen,
            "NEBULA ATELIER",
            20,
            25,
            font=self.title_font
        )

        self.draw_button(
            screen,
            self.cloud_tool_button,
            "Cloud",
            self.active_tool == "cloud"
        )

        self.draw_button(
            screen,
            self.star_tool_button,
            "Stars",
            self.active_tool == "stars"
        )

        self.draw_text(
            screen,
            "COLOUR PALETTE",
            20,
            80,
            MUTED_TEXT_COLOR,
            self.small_font
        )

        # Render colour swatches
        for i, rect in enumerate(self.swatches):

            name, color = COLOR_PALETTE[i]

            pygame.draw.rect(
                screen,
                color,
                rect,
                border_radius=8
            )

            if color == self.brush.color:

                pygame.draw.rect(
                    screen,
                    (255, 255, 255),
                    rect.inflate(4, 4),
                    width=2,
                    border_radius=10
                )

        selected_name = next(
            (
                name for name, color in COLOR_PALETTE
                if color == self.brush.color
            ),
            "Custom colour"
        )

        self.draw_text(
            screen,
            selected_name,
            20,
            215,
            MUTED_TEXT_COLOR
        )

        # Radius slider
        self.draw_text(
            screen,
            f"Brush radius: {self.brush.radius} px",
            20,
            255
        )

        self.draw_slider(
            screen,
            self.radius_slider,
            self.brush.radius,
            MIN_BRUSH_RADIUS,
            MAX_BRUSH_RADIUS
        )

        # Opacity slider
        self.draw_text(
            screen,
            f"Opacity: {round(self.brush.opacity * 100)}%",
            20,
            335
        )

        self.draw_slider(
            screen,
            self.opacity_slider,
            self.brush.opacity,
            0.05,
            1.0
        )

        # Blending mode buttons
        self.draw_text(
            screen,
            "BLEND MODE",
            20,
            400,
            MUTED_TEXT_COLOR,
            self.small_font
        )

        self.draw_button(
            screen,
            self.normal_button,
            "Normal",
            self.brush.blend_mode == "normal"
        )

        self.draw_button(
            screen,
            self.glow_button,
            "Glow",
            self.brush.blend_mode == "glow"
        )

        self.draw_button(
            screen,
            self.clear_button,
            "Clear canvas"
        )

        self.draw_text(
            screen,
            "STARFIELD",
            20, 496,
            MUTED_TEXT_COLOR,
            self.small_font
        )

        self.draw_text(
            screen,
            f"Star count: {self.starfield.count}",
            20, 525
        )

        self.draw_slider(
            screen,
            self.star_slider,
            self.starfield.count,
            0,
            MAX_STARS
        )

        self.draw_button(
            screen,
            self.randomize_button,
            "Randomize stars"
        )

        self.draw_text(
            screen,
            "COLOUR TEMPERATURE",
            20, 630,
            MUTED_TEXT_COLOR,
            self.small_font
        )

        self.draw_button(
            screen,
            self.undo_button,
            "Undo"
        )

        if self.temperature.value == 0:
            label = "Neutral"
        elif self.temperature.value < 0:
            label = f"Cool: {abs(self.temperature.value)}%"
        else:
            label = f"Warm: {self.temperature.value}%"

        self.draw_text(
            screen,
            label,
            20, 655
        )

        self.draw_slider(
            screen,
            self.temperature_slider,
            self.temperature.value,
            -100,
            100
        )

        self.draw_text(
            screen,
            "Background",
            20, 705,
            MUTED_TEXT_COLOR,
            self.small_font
        )

        for i, rect in enumerate(self.background_swatches):
            name, color = self.background.presets[i]

            pygame.draw.rect(
                screen,
                color,
                rect,
                border_radius=4
            )

            pygame.draw.rect(
                screen,
                (255, 255, 255) if i == self.background.index
                else (65, 61, 76),
                rect,
                width=2,
                border_radius=4
            )