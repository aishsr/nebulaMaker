# Nebula Atelier

A pixel-art space painting studio built with Python.

Create your own nebula by layering colourful cosmic clouds, scattering stars, and experimenting with light and colour. Each painting is generated interactively using procedural textures, giving every little universe its own character.

<p align="center">
  <img src="my_nebula.jpg" 
       alt="A purple and pink nebula created in Nebula Atelier"
       width="50%">
</p>

## Getting started

### Prerequisites

- Python 3
- Tkinter (included with most desktop Python installations)

From the project root, create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows (PowerShell):

```powershell
.venv\Scripts\Activate.ps1
```

Or on macOS/Linux:

```bash
source .venv/bin/activate
```

Install the dependencies and launch the editor:

```bash
python -m pip install -r requirements.txt
python main.py
```

## Built with

- **Python** — application logic and tools
- **Pygame CE** — interactive rendering, event handling and custom UI
- **NumPy** — procedural noise and pixel manipulation
- **Pillow** — noise interpolation and image export
- **Tkinter** — native save dialog