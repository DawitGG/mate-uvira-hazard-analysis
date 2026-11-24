"""Functions for classifying the natural hazard map."""

import numpy as np

# make_binary_map and ask_threshold drafted with Claude (Anthropic); tested on
# tiny arrays and on the hazard map (dtype, unique values, pixel counts).


def make_binary_map(hazard, threshold=0.5):
    """Return a uint8 map: 1 = affected (hazard >= threshold), 0 = not affected.

    NaN (nodata) pixels are treated as not affected.

    Parameters
    ----------
    hazard : np.ndarray
        Hazard likelihood map with values from 0 to 1 (NaN for nodata).
    threshold : float, default 0.5
        Pixels with a value at or above this are marked as affected.
    """
    if not 0 <= threshold <= 1:
        raise ValueError(f"threshold must be between 0 and 1, got {threshold}")

    mask = hazard >= threshold
    return mask.astype("uint8")


def ask_threshold(default=0.5):
    """Ask the user for a threshold between 0 and 1; Enter keeps the default."""
    while True:
        text = input(f"Threshold between 0 and 1 [{default}]: ").strip()
        if text == "":
            return default
        try:
            value = float(text)
        except ValueError:
            print("Please type a number, for example 0.7")
            continue
        if 0 <= value <= 1:
            return value
        print("The number must be between 0 and 1.")

def ask_number(prompt, default, low, high, cast=float):
    """Ask for a number between `low` and `high`; Enter keeps the default."""
    while True:
        text = input(f"{prompt} [{default}]: ").strip()
        if text == "":
            return default
        try:
            value = cast(text)
        except ValueError:
            print(f"Please type a number, for example {default}")
            continue
        if low <= value <= high:
            return value
        print(f"The number must be between {low} and {high}.")
    
def classify_hazard(binary, slope, stream, slope_threshold=15, stream_threshold=4):
    """Split affected pixels into landslide and flash flood.

    Returns a uint8 map: 0 = not affected, 1 = landslide, 2 = flash flood.

    A pixel is a flash flood if it is affected AND its slope is below
    `slope_threshold` AND its stream value is at least `stream_threshold`.
    Every other affected pixel is a landslide.
    """
    if not (binary.shape == slope.shape == stream.shape):
        raise ValueError("binary, slope and stream maps must have the same shape")

    affected = binary == 1
    flash_flood = (slope < slope_threshold) & (stream >= stream_threshold) & affected

    result = np.where(affected, 1, 0)          # affected pixels start as landslide
    result = np.where(flash_flood, 2, result)  # flash flood overrides landslide
    return result.astype("uint8")