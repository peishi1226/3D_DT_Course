import numpy as np

def shift(a, dr, dc, fill=-9999.0):
    '''out[r, c] = a[r + dr, c + dc]; cells shifted in from outside get `fill`.'''
    H, W = a.shape
    out = np.full_like(a, fill)
    rs, re = max(0, dr), H + min(0, dr)
    cs, ce = max(0, dc), W + min(0, dc)
    if rs < re and cs < ce:
        out[rs - dr:re - dr, cs - dc:ce - dc] = a[rs:re, cs:ce]
    return out

def ground_shadow(obstacles, ground, res, azimuth, elevation, canopy=None):
    '''Boolean raster: True where the ground is shaded.
    obstacles: model DSM; ground: filled DTM (same grid, north-up, square pixels);
    azimuth: degrees clockwise from grid north; elevation: degrees above the horizon;
    canopy: boolean mask of tree crowns (ground directly below counts as shaded).'''
    if elevation <= 0:
        return np.ones(ground.shape, bool)
    az, tan_el = np.radians(azimuth), np.tan(np.radians(elevation))
    dx, dy = np.sin(az), np.cos(az)                # unit step towards the sun (east, north)
    step = res / max(abs(dx), abs(dy))             # metres per step = one pixel on the main axis
    obs = np.nan_to_num(obstacles, nan=-9999.0)
    max_dist = (np.nanmax(obstacles) - np.nanmin(ground)) / tan_el   # nothing further can block
    shadow = np.zeros(ground.shape, bool)
    for k in range(1, int(max_dist / step) + 1):
        d = k * step
        dc = int(round(dx * d / res))
        dr = int(round(-dy * d / res))             # rows increase southwards
        shadow |= shift(obs, dr, dc) > ground + d * tan_el
    if canopy is not None:
        shadow |= canopy
    return shadow
