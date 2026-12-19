
import numpy as np
from PIL import Image


def generate_value_noise(width, height, frequency, rng):

    # Generate a small grid of random values
    grid = rng.random(
        (frequency, frequency)
    ).astype(np.float32)

    # Interpolate the grid to the requested dimensions
    image = Image.fromarray(grid)

    image = image.resize(
        (width, height),
        resample=Image.Resampling.BICUBIC
    )

    return np.clip(
        np.asarray(image, dtype=np.float32),
        0,
        1
    )


def generate_fractal_noise(
    width,
    height,
    octaves=5,
    base_frequency=8,
    persistence=0.55,
    lacunarity=2.0,
    seed=42
):

    rng = np.random.default_rng(seed)

    noise = np.zeros(
        (height, width),
        dtype=np.float32
    )

    amplitude = 1.0
    frequency = base_frequency
    total_amplitude = 0.0

    for _ in range(octaves):

        layer = generate_value_noise(
            width,
            height,
            max(2, int(frequency)),
            rng
        )

        noise += layer * amplitude

        total_amplitude += amplitude

        amplitude *= persistence
        frequency *= lacunarity

    # Normalize the combined noise
    noise /= total_amplitude

    # Increase contrast between dense and sparse regions
    low, high = np.percentile(noise, [2, 98])

    noise = (noise - low) / max(high - low, 0.00001)

    return np.clip(noise, 0, 1)
