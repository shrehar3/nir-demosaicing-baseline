"""Error metrics, following the evaluation used in Blair & Gruev (2022).

All metrics compare a demosaiced image against the true (unmosaiced) image it
came from. `masks` (per channel, True = pixel was actually sampled by the CFA)
lets us separate "known" pixels (zero error by construction) from "unknown"
(interpolated) pixels, which the paper argues is the fairer way to judge the
interpolation routine itself.
"""
import numpy as np
from skimage.metrics import structural_similarity as ssim
from skimage.color import rgb2lab, deltaE_ciede2000


def sum_absolute_error(true_img, demosaiced):
    """SAE over ALL pixels (rewards sensor designs with more known pixels too)."""
    return np.abs(true_img.astype(float) - demosaiced.astype(float)).sum(axis=(0, 1))


def mean_absolute_error_unknown(true_img, demosaiced, masks, channel_order):
    """MAE over only the pixels each channel had to interpolate (unknown pixels)."""
    maes = {}
    for i, ch in enumerate(channel_order):
        unknown = ~masks[ch]
        diff = np.abs(true_img[..., i].astype(float) - demosaiced[..., i].astype(float))
        maes[ch] = diff[unknown].mean() if unknown.any() else 0.0
    return maes


def psnr(true_img, demosaiced, data_range=255.0):
    mse = np.mean((true_img.astype(float) - demosaiced.astype(float)) ** 2)
    if mse == 0:
        return float("inf")
    return 20 * np.log10(data_range) - 10 * np.log10(mse)


def dssim_p99(true_channel, demosaiced_channel, data_range=255.0):
    """99th percentile of (1 - local SSIM) between two single-channel images."""
    _, ssim_map = ssim(true_channel, demosaiced_channel, data_range=data_range, full=True)
    return np.percentile(1 - ssim_map, 99)


def color_diff_p99_rgb(true_rgb, demosaiced_rgb):
    """99th percentile CIEDE2000 delta-E between true and demosaiced RGB (0-255)."""
    lab_true = rgb2lab(true_rgb.astype(float) / 255.0)
    lab_demo = rgb2lab(np.clip(demosaiced_rgb, 0, 255) / 255.0)
    de = deltaE_ciede2000(lab_true, lab_demo)
    return np.percentile(de, 99)
