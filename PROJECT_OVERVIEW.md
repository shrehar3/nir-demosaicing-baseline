# NIR/RGB Demosaicing — Classical Baseline (1D Bilinear Interpolation)

## What this project is

This is the **starting point** of a larger research effort on Visible-NIR sensor
demosaicing. The end goal (a Residual CNN model, tracked separately in
[Residual-CNN](https://github.com/yifeij7/Residual-CNN)) is more complex and comes
later. This project is scoped to just the **classical baseline**: establishing how
much error a simple, non-learned interpolation method produces, so the future CNN
has something concrete to beat.

## The pipeline (from prof's notes)

1. **True resolution image** — a full-resolution ground-truth image (no mosaic).
2. **Emulate** — synthetically apply a Bayer-style color filter array (CFA) mosaic
   pattern to that image, simulating what a real single-sensor camera would capture
   (only one color value per pixel).
3. **1D bilinear interpolation** — reconstruct ("demosaic") the missing color values
   at each pixel using **linear interpolation along one axis** (row-wise or
   column-wise), as opposed to full 2D bilinear interpolation which averages a 2D
   neighborhood. This is the specific classical algorithm to emulate.
4. **Subtract to find error** — compare the reconstructed image against the original
   true-resolution image (e.g. `error = original - reconstructed`) and summarize it
   with a metric like MSE / PSNR / SSIM, per channel (R, G, B, NIR).

This produces a baseline error number. Later, the CNN's output gets compared against
this same true-resolution ground truth, and the comparison is: *how much better is
the learned model than plain 1D bilinear interpolation?*

Note: 1D bilinear interpolation specifically (row-only or column-only) is a
deliberate simplification versus the full 2D bilinear demosaicing already used in
[Residual-CNN/H5toPNG.py](https://github.com/yifeij7/Residual-CNN/blob/main/H5toPNG.py)
(`demosaicing_CFA_Bayer_bilinear`, which convolves with a full 2D kernel). Worth
confirming with your prof whether "1D" means interpolate only along rows, only along
columns, or alternate axis per color channel depending on the CFA layout.

## Dataset

**RGB-NIR Scene Dataset** (Brown & Süsstrunk, CVPR Workshops 2011) — already
downloaded locally at `~/Downloads/nirscene0/`:
- `jpg1/` and `jpg2/` — paired RGB and NIR full-resolution photos
- Categories: country, field, forest, indoor, mountain, oldbuilding, street, urban,
  water, etc. (filenames like `country_0000.jpg`)

These act as the "true resolution" images for step 1. Since this dataset ships as
already-demosaiced RGB and NIR JPEGs (not raw sensor mosaic data), the mosaic in
step 2 is *synthetic* — you pick one channel (or a combined RGB+NIR pattern) and
throw away samples to imitate what a single-sensor CFA would have captured, then try
to reconstruct them.

This is a different (and simpler) dataset than the `.h5` raw sensor captures used in
the Residual-CNN project's README — good for a fast classical-methods pass before
touching the more complex raw pipeline.

## Software needed

```
python3 -m venv venv && source venv/bin/activate
pip install numpy scipy opencv-python scikit-image matplotlib colour-demosaicing jupyter
```

- `numpy` / `scipy` — array math, convolution/interpolation primitives
- `opencv-python` or `scikit-image` — image I/O
- `colour-demosaicing` — reference implementations of classical demosaicing
  algorithms (bilinear, Malvar-He-Cutler, etc.) to sanity-check your own 1D version
  against
- `matplotlib` — visualizing images and error maps
- `jupyter` — for exploratory notebook work, matching the style of
  `residual_CNN.ipynb` in the CNN repo

## GitHub

This is a **new, separate local repo** (`nir-demosaicing-baseline`), intentionally
not inside `Residual-CNN` (whose `origin` remote points to `yifeij7`, not your
account). Once there's working code, push this to a new repo under your own GitHub
account (`shrehar3`).

## Classical demosaicing methods (background)

- **Nearest-neighbor** — copy the nearest known sample of each color; fast, blocky,
  high error.
- **Bilinear interpolation (2D)** — average the 2–4 nearest same-color neighbors in
  both dimensions; what `H5toPNG.py` already does.
- **1D bilinear interpolation** — the variant this project emulates: linear
  interpolation along a single axis only.
- **Smooth Hue Transition** — interpolates hue ratios instead of raw color values,
  reduces color fringing vs. plain bilinear.
- **Edge-directed / gradient-corrected (Malvar-He-Cutler)** — bilinear interpolation
  plus a gradient-based correction term; standard modern classical baseline, notably
  better than plain bilinear.

## Papers folder

`papers/` is currently empty — drop CVPR/journal PDFs here as your prof provides them
or as you find them, and I can read and summarize them. Some concrete starting points
found while researching this:

- Zhang, Susstrunk et al., ["Convolutional Sparse Coding for RGB+NIR Imaging"](https://www.cs.princeton.edu/~fheide/papers/ConvolutionalRGBNIR.pdf)
- Monno et al., ["Single-Sensor RGB and NIR Image Acquisition: Toward Optimal Performance by Taking Account of CFA Pattern, Demosaicking, and Color Correction"](https://www.researchgate.net/publication/312966248_Single-Sensor_RGB_and_NIR_Image_Acquisition_Toward_Optimal_Performance_by_Taking_Account_of_CFA_Pattern_Demosaicking_and_Color_Correction)
- Wang et al., CVPR 2025, ["Complementary Advantages: Exploiting Cross-Field Frequency Correlation for NIR-Assisted Image Denoising"](https://openaccess.thecvf.com/content/CVPR2025/html/Wang_Complementary_Advantages_Exploiting_Cross-Field_Frequency_Correlation_for_NIR-Assisted_Image_Denoising_CVPR_2025_paper.html) (denoising, not demosaicing, but relevant venue/topic)

## Tutorials / reference implementations

- [Demosaicing — Wikipedia](https://en.wikipedia.org/wiki/Demosaicing) — general overview of the CFA problem and classical algorithms
- [Colour - Demosaicing documentation](https://colour-demosaicing.readthedocs.io/en/latest/colour_demosaicing.bayer.html) — Python library, reference implementation of Bayer demosaicing algorithms including bilinear
- [`colour_demosaicing.demosaicing_CFA_Bayer_bilinear` API docs](https://colour-demosaicing.readthedocs.io/en/latest/generated/colour_demosaicing.demosaicing_CFA_Bayer_bilinear.html)
- [Image Demosaicing: Bilinear Interpolation vs. High-Quality Linear Interpolation (Medium)](https://medium.com/swlh/image-demosaicing-bilinear-interpolation-vs-high-quality-linear-interpolation-5fd2268c4c7a) — accessible walkthrough of the bilinear method with code

## Next steps

- [ ] Confirm with prof exactly what "1D bilinear interpolation" means for this CFA (row-only vs. column-only vs. per-channel)
- [ ] Decide the CFA/mosaic pattern to emulate (standard Bayer RGGB, or an RGB-NIR pattern like the one in `H5toPNG.py`)
- [ ] Write the mosaic + 1D bilinear reconstruction + error script in `src/`
- [ ] Run it over a sample of `nirscene0` categories, report per-channel MSE/PSNR
- [ ] Drop CVPR papers into `papers/` as they come in
- [ ] Push to a new GitHub repo under your account once there's working code
