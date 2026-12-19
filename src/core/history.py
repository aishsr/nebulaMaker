from collections import deque


class CanvasHistory:

    def __init__(self, max_steps=50):
        self.snapshots = deque(maxlen=max_steps)

    def save(self, canvas, star_canvas):

        self.snapshots.append(
            (canvas.copy(), star_canvas.copy())
        )

    def undo(self):

        if not self.snapshots:
            return None

        return self.snapshots.pop()