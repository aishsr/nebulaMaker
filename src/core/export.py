import pygame
import tkinter as tk

from tkinter import filedialog, messagebox
from PIL import Image


def save_as_jpg(artwork):

    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)

    try:

        filepath = filedialog.asksaveasfilename(
            parent=root,
            title="Save your nebula",
            defaultextension=".jpg",
            filetypes=[("JPEG image", "*.jpg")],
            initialfile="my_nebula.jpg"
        )

        if not filepath:
            return

        pixels = pygame.surfarray.array3d(artwork)

        image = Image.fromarray(
            pixels.transpose(1, 0, 2)
        )

        # Upscale while preserving pixel edges
        image = image.resize(
            (image.width * 4, image.height * 4),
            Image.Resampling.NEAREST
        )

        image.save(
            filepath,
            format="JPEG",
            quality=95,
            subsampling=0
        )

        messagebox.showinfo(
            "Nebula Atelier",
            "Your nebula has been saved!",
            parent=root
        )

    except OSError as error:

        messagebox.showerror(
            "Export failed",
            str(error),
            parent=root
        )

    finally:
        root.destroy()