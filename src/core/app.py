
import pygame

from src.tools.brush import Brush
from src.ui.sidebar import Sidebar
from src.graphics.stars import StarField
from src.graphics.temperature import TemperatureFilter
from src.graphics.background import SpaceBackground
from src.graphics.quantization import ColourQuantizer
from src.core.history import CanvasHistory

from config import (
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    SIDEBAR_WIDTH,
    CANVAS_WIDTH,
    CANVAS_HEIGHT,
    SCALE,
    FPS,
    BLACK,
    BACKGROUND_COLOR,
    SIDEBAR_COLOR,
    BRUSH_COLOR,
    BRUSH_RADIUS,
    BRUSH_OPACITY,
    BRUSH_SPACING
)
from src.tools.star_brush import StarBrush
from src.core.export import save_as_jpg

class App:

    def __init__(self):
        pygame.init()

        self.screen = pygame.display.set_mode(
            (WINDOW_WIDTH, WINDOW_HEIGHT)
        )

        pygame.display.set_caption("Nebula Atelier")

        self.clock = pygame.time.Clock()
        self.running = True

        # Artwork surface
        self.canvas = pygame.Surface(
            (CANVAS_WIDTH, CANVAS_HEIGHT)
        )
        self.canvas.fill(BLACK)
        self.canvas_rect = pygame.Rect(
            SIDEBAR_WIDTH + 16,
            16,
            CANVAS_WIDTH * SCALE,
            CANVAS_HEIGHT * SCALE
        )
        self.save_button = pygame.Rect(
            self.canvas_rect.right - 132,
            self.canvas_rect.top + 12,
            120,
            32
        )

        # Painting tool
        self.brush = Brush(
            BRUSH_COLOR,
            BRUSH_RADIUS,
            BRUSH_OPACITY,
            BRUSH_SPACING
        )
        self.painting = False
        self.starfield = StarField(
            CANVAS_WIDTH,
            CANVAS_HEIGHT
        )

        self.temperature = TemperatureFilter()
        self.background = SpaceBackground()
        self.sidebar = Sidebar(
            self.brush,
            self.starfield,
            self.temperature,
            self.background
        )

        self.quantizer = ColourQuantizer(levels=8)

        self.history = CanvasHistory(max_steps=50)

        self.star_brush = StarBrush(self.brush)

        self.star_canvas = pygame.Surface(
            (CANVAS_WIDTH, CANVAS_HEIGHT),
            pygame.SRCALPHA
        )

        self.star_canvas.fill((0, 0, 0, 0))

        self.stroke_brush = None
        self.stroke_canvas = None

    def get_canvas_position(self, mouse_position):

        x, y = mouse_position

        canvas_x = (x - self.canvas_rect.x) / SCALE
        canvas_y = (y - self.canvas_rect.y) / SCALE

        return canvas_x, canvas_y

    def handle_events(self):

        for event in pygame.event.get():

            if (
                    event.type == pygame.MOUSEBUTTONDOWN
                    and event.button == 1
                    and self.save_button.collidepoint(event.pos)
            ):
                self.stop_painting()
                save_as_jpg(self.compose_artwork())
                continue

            action = self.sidebar.handle_event(event)

            if action == "undo":
                self.undo()
                continue

            if action == "clear":
                self.clear_canvas()
                continue

            if action == "handled":
                continue

            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:

                if event.button == 1:
                    if self.canvas_rect.collidepoint(event.pos):

                        self.history.save(
                            self.canvas,
                            self.star_canvas
                        )

                        self.painting = True

                        # Select the active tool
                        if self.sidebar.active_tool == "stars":

                            self.stroke_brush = self.star_brush
                            self.stroke_canvas = self.star_canvas

                        else:

                            self.stroke_brush = self.brush
                            self.stroke_canvas = self.canvas

                        position = self.get_canvas_position(
                            event.pos
                        )

                        self.stroke_brush.begin_stroke(
                            self.stroke_canvas,
                            position
                        )

            elif event.type == pygame.MOUSEMOTION:

                if self.painting:

                    if self.canvas_rect.collidepoint(event.pos):

                        position = self.get_canvas_position(
                            event.pos
                        )

                        if self.stroke_brush.last_position is None:

                            self.stroke_brush.begin_stroke(
                                self.stroke_canvas,
                                position
                            )

                        else:

                            self.stroke_brush.continue_stroke(
                                self.stroke_canvas,
                                position
                            )

                    else:
                        self.stroke_brush.end_stroke()

            elif event.type == pygame.MOUSEBUTTONUP:

                if event.button == 1:
                    self.stop_painting()

            elif event.type == pygame.WINDOWFOCUSLOST:

                self.stop_painting()

            elif event.type == pygame.KEYDOWN:

                if event.key == pygame.K_z and event.mod & pygame.KMOD_CTRL:
                    self.undo()

                elif event.key == pygame.K_c:
                    self.clear_canvas()

    def compose_artwork(self):

        nebula = self.temperature.apply(self.canvas)
        nebula = self.quantizer.apply(nebula)
        artwork = self.background.compose(nebula)

        # Procedural stars
        artwork.blit(self.starfield.surface, (0, 0))

        # Manually painted stars
        artwork.blit(self.star_canvas, (0, 0))

        return artwork

    def stop_painting(self):

        self.painting = False

        self.brush.end_stroke()
        self.star_brush.end_stroke()

        self.stroke_brush = None
        self.stroke_canvas = None

    def undo(self):

        self.stop_painting()

        snapshot = self.history.undo()

        if snapshot is not None:
            self.canvas, self.star_canvas = snapshot

    def clear_canvas(self):

        self.history.save(
            self.canvas,
            self.star_canvas
        )

        self.canvas.fill(BLACK)
        self.star_canvas.fill((0, 0, 0, 0))

        self.stop_painting()

    def render(self):

        self.screen.fill(BACKGROUND_COLOR)

        self.sidebar.render(self.screen)

        artwork = self.compose_artwork()

        scaled_canvas = pygame.transform.scale(
            artwork,
            self.canvas_rect.size
        )

        self.screen.blit(
            scaled_canvas,
            self.canvas_rect.topleft
        )

        # Draw Save button on top
        self.sidebar.draw_button(
            self.screen,
            self.save_button,
            "Save JPG"
        )

        pygame.display.flip()

    def run(self):

        while self.running:

            self.handle_events()
            self.render()
            self.clock.tick(FPS)

        pygame.quit()
