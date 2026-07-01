"""Run the classic RGB-IR 1D-bilinear demosaicing baseline on one test image.

NOTE: We do not yet have the real paired RGB/NIR dataset locally (nirscene1.zip,
~908MB from https://ivrlwww.epfl.ch/supplementary_material/cvpr11/nirscene1.zip
-- see PROJECT_OVERVIEW.md). The image in ~/Downloads/nirscene0 is only a small
RGB preview from the dataset's website, with no real NIR channel.

So for now this script uses a *placeholder* 4th channel (grayscale luminance of
the same photo) standing in for NIR, purely to exercise the mosaic -> demosaic ->
error pipeline end to end. Swap in a real (R,G,B,NIR) image once the real dataset
is downloaded -- do not treat these numbers as a real result.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from cfa import mosaic, CHANNELS
from demosaic import demosaic_1d_bilinear
from metrics import (
    sum_absolute_error,
    mean_absolute_error_unknown,
    psnr,
    dssim_p99,
    color_diff_p99_rgb,
)

TEST_IMAGE = Path.home() / "Downloads/nirscene0/jpg1/country_0000.jpg"


def load_placeholder_true_image(path):
    rgb = np.array(Image.open(path).convert("RGB"), dtype=np.uint8)
    # Even height/width so the 2x2 CFA tiles evenly.
    h, w = (rgb.shape[0] // 2) * 2, (rgb.shape[1] // 2) * 2
    rgb = rgb[:h, :w]
    nir_placeholder = np.array(Image.open(path).convert("L"), dtype=np.uint8)[:h, :w]
    true_img = np.dstack([rgb, nir_placeholder])
    return true_img


def main():
    true_img = load_placeholder_true_image(TEST_IMAGE)
    print(f"True image shape (H, W, R/G/B/N): {true_img.shape}")

    raw, sparse, masks = mosaic(true_img)
    demosaiced = demosaic_1d_bilinear(sparse, masks, channel_order=CHANNELS)

    sae = sum_absolute_error(true_img, demosaiced)
    mae_unknown = mean_absolute_error_unknown(true_img, demosaiced, masks, CHANNELS)
    p = psnr(true_img.astype(float), demosaiced)

    print("\n--- Actual error (per channel) ---")
    for i, ch in enumerate(CHANNELS):
        print(f"{ch}: SAE={sae[i]:.1f}  MAE(unknown px)={mae_unknown[ch]:.3f}")
    print(f"Overall PSNR: {p:.2f} dB")

    print("\n--- Perceived error ---")
    for i, ch in enumerate(CHANNELS):
        d = dssim_p99(true_img[..., i], demosaiced[..., i])
        print(f"{ch}: 99th percentile DSSIM = {d:.4f}")

    de99 = color_diff_p99_rgb(true_img[..., :3], demosaiced[..., :3])
    print(f"RGB: 99th percentile CIEDE2000 dE = {de99:.2f}")

    out_dir = Path(__file__).parent.parent / "data" / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.clip(demosaiced[..., :3], 0, 255).astype(np.uint8)).save(
        out_dir / "demosaiced_rgb_preview.png"
    )
    error_map = np.abs(true_img[..., :3].astype(float) - demosaiced[..., :3]).mean(axis=2)
    error_img = (error_map / error_map.max() * 255).astype(np.uint8)
    Image.fromarray(error_img).save(out_dir / "error_map_rgb.png")
    print(f"\nSaved preview + error map to {out_dir}")


if __name__ == "__main__":
    main()
