"""Classic 4-channel RGB-IR color filter array (CFA).

Per Blair & Gruev (2022), the "RGB-IR" sensor uses a single photodiode layer with
a 2x2 filter pattern: one filter per channel (R, G, B, NIR) per 2x2 block, so each
channel is sampled at exactly 1/4 of pixels. This is different from a standard
Bayer CFA (which samples G at 1/2 and R/B at 1/4 each) and different from the
50%-sampled 3-VIS/3-NIR "bioinspired" sensor also described in that paper.

Layout used here (paper doesn't specify exact corner assignment in the main text):

    R G
    B N
"""
import numpy as np

CHANNELS = ("R", "G", "B", "N")

# (row_offset, col_offset) within each 2x2 tile
PATTERN = {
    "R": (0, 0),
    "G": (0, 1),
    "B": (1, 0),
    "N": (1, 1),
}


def channel_masks(shape):
    """Boolean mask per channel marking which pixels that channel is sampled at."""
    rows, cols = shape
    masks = {}
    for ch, (ro, co) in PATTERN.items():
        mask = np.zeros((rows, cols), dtype=bool)
        mask[ro::2, co::2] = True
        masks[ch] = mask
    return masks


def mosaic(true_image):
    """Apply the CFA to a true (H, W, 4) image in R,G,B,N channel order.

    Returns:
        raw: (H, W) single-value-per-pixel mosaiced sensor reading.
        sparse: (H, W, 4) array, each channel zeroed out except at its sampled
            pixels (the format the demosaicing routine consumes).
        masks: dict of per-channel boolean sampling masks.
    """
    h, w, c = true_image.shape
    assert c == 4, "expected a 4-channel (R,G,B,N) true image"
    masks = channel_masks((h, w))

    raw = np.zeros((h, w), dtype=true_image.dtype)
    sparse = np.zeros_like(true_image)
    for i, ch in enumerate(CHANNELS):
        mask = masks[ch]
        raw[mask] = true_image[..., i][mask]
        sparse[..., i][mask] = true_image[..., i][mask]
    return raw, sparse, masks
