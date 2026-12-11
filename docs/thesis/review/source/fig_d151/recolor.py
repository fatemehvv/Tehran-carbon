import numpy as np
from PIL import Image
from matplotlib.colors import LinearSegmentedColormap, to_rgb

def hexes(c): return np.array([to_rgb(h) for h in c]) * 255

def recolor(src, dst, old, new, thr=9.0):
    """Swap colours: every pixel that is an old colour blended with white becomes the new colour with the same blend."""
    im = Image.open(src); mode = im.mode
    a = np.asarray(im.convert("RGB")).astype(float)
    u, inv = np.unique(a.reshape(-1, 3), axis=0, return_inverse=True)
    out = u.copy(); best = np.full(len(u), np.inf)
    for W in (255.0, 0.0):                      # old colour blended with white (fills, edges) or with black (ink)
        d = u[:, None, :] - W
        c = old[None, :, :] - W
        al = np.clip((d * c).sum(2) / (c * c).sum(2), 0, 1)
        res = np.linalg.norm(d - al[..., None] * c, axis=2)
        k = res.argmin(1); r = res[np.arange(len(u)), k]; al_k = al[np.arange(len(u)), k]
        m = (r < thr) & (al_k > 0.04) & (r < best)
        out[m] = W + al_k[m, None] * (new[k[m]] - W); best[m] = r[m]
    out[(u.max(1) - u.min(1)) < 12] = u[(u.max(1) - u.min(1)) < 12]   # greys (text, axes, land) stay as they are
    m = np.isfinite(best)
    b = out[inv.ravel()].reshape(a.shape)
    Image.fromarray(np.clip(np.rint(b), 0, 255).astype(np.uint8)).save(dst)
    return m.sum(), len(u)

def ramp(cols, n=256):
    cm = LinearSegmentedColormap.from_list("r", cols)
    return cm(np.linspace(0, 1, n))[:, :3] * 255
