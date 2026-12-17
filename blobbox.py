"""The blob box shared by every script.

A tilted polygon south of Greenland, cut off at 47.5 N, with corners given as (lon, lat).
SST edits are applied fully inside the box and fade linearly to zero over TAPER degrees outside it.
"""
import numpy as np
from matplotlib.path import Path

POLY = [(-30.0, 62.5),   # top
        (-15.5, 51.3),   # right
        (-23.2, 47.5),   # bottom cut
        (-51.9, 47.5),   # bottom cut
        (-55.5, 50.2)]   # left
TAPER = 3.0              # degrees over which edits fade to zero outside the box

def inside(lon2d, lat2d):
    pts = np.column_stack([np.asarray(lon2d).ravel(), np.asarray(lat2d).ravel()])
    return Path(POLY).contains_points(pts).reshape(np.shape(lon2d))

def dist_outside(lon2d, lat2d):
    """Approx. distance (degrees, lon scaled by cos(lat)) from each point to the box edge; 0 inside."""
    lon, lat = np.asarray(lon2d, float), np.asarray(lat2d, float)
    c = np.cos(np.deg2rad(lat))
    best = np.full(lon.shape, np.inf)
    for (x1, y1), (x2, y2) in zip(POLY, POLY[1:] + POLY[:1]):
        px, py = (lon - x1) * c, lat - y1
        ex, ey = (x2 - x1) * c, np.full_like(lat, y2 - y1)
        t = np.clip((px * ex + py * ey) / (ex**2 + ey**2), 0, 1)
        best = np.minimum(best, np.hypot(px - t * ex, py - t * ey))
    return np.where(inside(lon, lat), 0.0, best)

def weights(lon2d, lat2d):
    """1 inside the box, fading linearly to 0 at TAPER degrees outside."""
    return np.clip(1 - dist_outside(lon2d, lat2d) / TAPER, 0, 1)

def outline():
    xs, ys = zip(*(POLY + POLY[:1]))
    return xs, ys
