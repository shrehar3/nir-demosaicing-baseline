# Blair & Gruev (2022) — Interpolant-based demosaicing routines for dual-mode VIS/NIR imaging systems

**Citation:** Steven Blair and Viktor Gruev, "Interpolant-based demosaicing routines
for dual-mode visible/near-infrared imaging systems," Optica Publishing Group,
2022. (Full text pasted into chat by user; PDF/Supplement 1 not yet obtained —
Supplement 1 has the exact interpolation formulas and should be tracked down for
precise implementation details.)

## Why this is the key paper for this project

This is the paper the professor pointed to. It directly evaluates **1D bilinear
interpolation as one of four classical demosaicing routines**, run on real
dual-mode VIS/NIR imagery, and reports it against ground truth — i.e. exactly the
pipeline this project implements.

## Two sensor types compared (we only care about one)

1. **Bioinspired 6-channel sensor** (Blair et al., stacked photodiodes, 2×1 filter
   pattern) — 3 VIS + 3 NIR channels, 50% sampling per channel. **Not our target.**
2. **Classic RGB-IR / RGB-NIR sensor** (single photodiode layer, 2×2 filter
   pattern) — 4 distinct channels (R, G, B, NIR), each sampled at **25%** of pixels
   (one pixel per channel per 2×2 block). **This is the user's target sensor.**

## The four demosaicing routine families

For each channel, treated **completely independently** (no cross-channel/no
color-correlation assumptions — a deliberate design choice distinguishing this
family of routines from typical Bayer demosaicing):

- 1D polynomial (linear = "1D bilinear", or cubic)
- 1D spline (linear or cubic)
- 2D polynomial (linear = ~2D bilinear, or cubic)
- 2D spline (linear or cubic)

"1D" = interpolate along a single axis (rows or columns) only. "2D" = interpolate
using a 2D neighborhood. Polynomial fits use only local known values; spline fits
use the whole row/column/image plus derivative continuity.

## Key result relevant to this project

> For the RGB-IR sensor, ... performance was chiefly optimized with a
> **one-dimensional bilinear demosaicing routine**.

This is notable and non-obvious: for the sparser, quarter-sampled classic RGB-IR
sensor, the *simplest* routine (1D bilinear) won, while for the denser bioinspired
sensor the *most complex* routine (2D bicubic polynomial) won. The paper's
explanation: sparse spatial samples only support fitting a simple function without
overfitting; dense samples can support (and benefit from) a more flexible one.

This directly justifies the professor's instruction to implement 1D bilinear
specifically, rather than standard 2D bilinear, as the baseline for a classic
RGB-IR sensor.

## Evaluation metrics used in the paper

1. **Sum of absolute errors (SAE)** — over *all* pixels (rewards sensor designs
   with more known/zero-error pixels, not just the interpolation routine).
2. **Mean absolute error (MAE)** — over *unknown* (interpolated) pixels only
   (isolates the interpolation routine's own performance).
3. **99th percentile DSSIM** (1 − SSIM) — perceived structural error.
4. **99th percentile CIEDE2000 ΔE** — perceived color error (needs conversion to
   CIELAB).

Paper prefers absolute error over squared error (MSE) because it scales
proportionately and is more interpretable as a percentage change — worth
following that convention here, though MSE/PSNR are cheap sanity-check extras.

## Zipper and false-color artifacts (qualitative findings, useful for write-up)

- **Zipper artifacts**: alternating bright/dark pixels along edges that are
  diagonal relative to the interpolation axis. 1D routines produce a *stronger,
  more localized* zipper artifact than 2D routines, especially near edges roughly
  perpendicular to the interpolation direction.
- **False-color artifacts**: color fringing from mismatched interpolation across
  channels sampled at different pixel positions — more pronounced on the RGB-IR
  sensor (quarter sampling) than the bioinspired sensor (half sampling).

## Open items before implementing precisely

- [ ] Get Supplement 1 (has the exact 1D/2D linear/cubic interpolation formulas)
- [ ] Confirm the exact 2×2 CFA layout used for the RGB-IR sensor (which corner is
  R/G/B/NIR) — paper doesn't give exact coordinates in the main text
- [ ] Confirm whether "1D bilinear" here means literally a single fixed axis
  (always rows, or always columns) or an axis chosen per situation
