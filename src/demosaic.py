"""1D bilinear (linear) demosaicing for the classic RGB-IR CFA.

Each channel is sampled on its own period-2-in-both-axes sub-lattice (see cfa.py),
so a channel's known samples never sit on a single unbroken row or column of the
image -- half the rows (or columns) contain no samples of a given channel at all.

To stay faithful to "1D" interpolation (per Blair & Gruev 2022) while still
filling every pixel, this implements it as two sequential 1D linear-interpolation
passes, each strictly 1D:

  1. Row pass: within each row that *does* contain known samples of a channel,
     linearly interpolate across columns using only that row's known values.
  2. Column pass: for the remaining rows (which had zero samples of that channel),
     linearly interpolate vertically between the two nearest rows already filled
     by the row pass.

This is deliberately not the same computation as 2D bilinear/Malvar-style
demosaicing (which averages a 2D neighborhood in one step) -- it's two 1D passes
composed, matching the paper's description of interpolating "along the rows or
the columns." Treat this as the working interpretation pending the exact formulas
in the paper's Supplement 1 (see papers/blair_gruev_2022_notes.md).
"""
import numpy as np


def _interp_known_row(row, known_cols, known_vals):
    all_cols = np.arange(row.shape[0])
    return np.interp(all_cols, known_cols, known_vals)


def demosaic_channel_1d_bilinear(channel, mask):
    """Reconstruct one full (H, W) channel from its sparse samples."""
    h, w = channel.shape
    out = channel.astype(float).copy()

    populated_rows = np.where(mask.any(axis=1))[0]
    row_period = populated_rows[1] - populated_rows[0] if len(populated_rows) > 1 else 1

    # Pass 1: fill populated rows across columns.
    for r in populated_rows:
        known_cols = np.where(mask[r])[0]
        known_vals = channel[r, known_cols].astype(float)
        out[r] = _interp_known_row(out[r], known_cols, known_vals)

    # Pass 2: fill the rows in between, vertically, from the now-complete rows.
    empty_rows = np.where(~mask.any(axis=1))[0]
    for r in empty_rows:
        above = populated_rows[populated_rows < r]
        below = populated_rows[populated_rows > r]
        if len(above) and len(below):
            r0, r1 = above[-1], below[0]
            t = (r - r0) / (r1 - r0)
            out[r] = (1 - t) * out[r0] + t * out[r1]
        elif len(above):
            out[r] = out[above[-1]]
        else:
            out[r] = out[below[0]]

    return out


def demosaic_1d_bilinear(sparse, masks, channel_order=("R", "G", "B", "N")):
    """Demosaic all channels of a (H, W, 4) sparse CFA array independently."""
    h, w, c = sparse.shape
    out = np.zeros((h, w, c), dtype=float)
    for i, ch in enumerate(channel_order):
        out[..., i] = demosaic_channel_1d_bilinear(sparse[..., i], masks[ch])
    return out
