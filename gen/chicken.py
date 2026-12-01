"""Hen as an SDF, split into pieces. Head toward -X, Y up.
Modelled at display size (about 3.5x life) so it fills the same plinth as the steer.
A bird's wings and legs sit beside the body, so the pieces are split by 3D seeds (SEED3)."""
import numpy as np
from sdf import *
from cow import sstep, mix

SIDES = (1.0, -1.0)
PREFIX = 'hen.'
SIDED = ('a_pe', 'a_al', 'a_mu', 'a_pi', 'a_pa')
SEED3 = True


def wing(P, s):
    """Folded wing lying along the flank, tips toward the tail."""
    d = oellipsoid(P, (0.10, 0.86, 0.285 * s), frame((1.0, 0.16, -0.10 * s), (0, 1, 0)), (0.34, 0.17, 0.065))
    d = smin(d, oellipsoid(P, (0.40, 0.93, 0.255 * s), frame((1.0, 0.30, -0.12 * s), (0, 1, 0)), (0.20, 0.10, 0.05)), 0.06)   # primaries
    return d


def body(P):
    d = ellipsoid(P, (0.04, 0.80, 0), (0.46, 0.33, 0.29))                     # barrel
    d = smin(d, ellipsoid(P, (-0.25, 0.70, 0), (0.30, 0.29, 0.255)), 0.12)    # breast, carried forward and low
    d = smin(d, ellipsoid(P, (0.16, 1.00, 0), (0.40, 0.13, 0.21)), 0.10)      # saddle
    d = smin(d, ellipsoid(P, (0.12, 0.54, 0), (0.30, 0.14, 0.22)), 0.10)      # fluff under the belly
    d = smin(d, ellipsoid(P, (0.50, 0.96, 0), (0.15, 0.13, 0.13)), 0.08)      # rump (the "pope's nose")
    # tail: two fans of feathers rising back
    fr = frame((0.55, 1.0, 0), (1, 0, 0))
    d = smin(d, oellipsoid(P, (0.66, 1.16, 0), fr, (0.25, 0.16, 0.06)), 0.07)
    d = smin(d, oellipsoid(P, (0.74, 1.24, 0), frame((0.8, 1.0, 0), (1, 0, 0)), (0.20, 0.10, 0.035)), 0.04)
    # neck with its hackle feathers, and the head
    d = smin(d, capsule(P, (-0.26, 0.92, 0), (-0.46, 1.27, 0), 0.17, 0.085), 0.10)
    h = sphere(P, (-0.50, 1.34, 0), 0.095)
    h = smin(h, ellipsoid(P, (-0.555, 1.31, 0), (0.07, 0.06, 0.07)), 0.03)
    beak = capsule(P, (-0.575, 1.325, 0), (-0.69, 1.285, 0), 0.034, 0.006, zs=0.8)
    beak = smin(beak, capsule(P, (-0.575, 1.30, 0), (-0.665, 1.282, 0), 0.024, 0.006, zs=0.8), 0.01)
    h = smin(h, beak, 0.015)
    # comb: a row of points along the crown, flat sideways
    Q = P.copy(); Q[:, 2] = Q[:, 2] * 3.2
    comb = ellipsoid(Q, (-0.51, 1.44, 0), (0.10, 0.045, 0.07))
    for i, (x, y, r) in enumerate(((-0.585, 1.475, 0.032), (-0.545, 1.50, 0.036), (-0.50, 1.51, 0.037), (-0.455, 1.50, 0.034), (-0.415, 1.475, 0.03))):
        comb = smin(comb, sphere(Q, (x, y, 0), r), 0.02)
    h = smin(h, comb / 3.2, 0.012)
    # wattles under the beak
    for s in SIDES:
        h = smin(h, ellipsoid(P, (-0.575, 1.225, 0.018 * s), (0.032, 0.05, 0.016)), 0.02)
        h = smin(h, ellipsoid(P, (-0.47, 1.30, 0.07 * s), (0.03, 0.035, 0.012)), 0.02)    # ear lobe
    d = smin(d, h, 0.05)
    for s in SIDES:
        d = smin(d, wing(P, s), 0.04)
        # leg: feathered thigh into the body, bare scaly shank, four toes
        d = smin(d, ellipsoid(P, (0.14, 0.52, 0.16 * s), (0.13, 0.16, 0.10)), 0.06)
        d = smin(d, capsule(P, (0.11, 0.40, 0.15 * s), (0.09, 0.07, 0.145 * s), 0.036, 0.03), 0.03)
        foot = None
        for tx, tz in ((-0.17, 0.10), (-0.20, 0.0), (-0.17, -0.10), (0.15, 0.0)):
            a = (0.09, 0.045, 0.145 * s); b = (0.09 + tx, 0.022, 0.145 * s + tz * s * (0.6 if tx > 0 else 1))
            t = capsule(P, a, b, 0.024, 0.014)
            foot = t if foot is None else smin(foot, t, 0.012)
        d = smin(d, foot, 0.02)
    d = np.maximum(d, -(P[:, 1] - 0.0))
    return d.astype(F)


BBOX = ((-0.78, -0.02, -0.46), (0.98, 1.60, 0.46))

# 3D seeds: (x, y, z). Paired parts get a seed on each side; SIDED splits them at z = 0.
L = lambda a, b, z: [((a[0], a[1], z), (b[0], b[1], z)), ((a[0], a[1], -z), (b[0], b[1], -z))]
SEEDS = {
    'a_cu': dict(segs=[((-0.28, 0.98, 0), (-0.50, 1.36, 0))], bias=0.0),
    'a_pe': dict(segs=L((-0.40, 0.70), (-0.06, 0.58), 0.12) + L((-0.30, 0.80), (-0.08, 0.72), 0.17), bias=0.01),
    'a_al': dict(segs=L((-0.12, 0.84), (0.50, 0.95), 0.33), bias=-0.03),
    'a_ca': dict(segs=[((-0.12, 1.05, 0), (0.36, 1.07, 0))], bias=-0.01),
    'a_ra': dict(segs=[((0.52, 0.98, 0), (0.80, 1.30, 0))], bias=0.0),
    'a_mu': dict(segs=L((0.14, 0.74), (0.30, 0.78), 0.17) + L((0.16, 0.56), (0.36, 0.66), 0.05), bias=0.0),
    'a_pi': dict(segs=L((0.15, 0.52), (0.12, 0.43), 0.19), bias=-0.02),
    'a_pa': dict(segs=L((0.11, 0.36), (0.09, 0.03), 0.145) + L((-0.08, 0.03), (0.20, 0.03), 0.145), bias=-0.03),
}


def i_fi(P, s):   # tenderloin (pectoralis minor), one per side, against the keel under the breast
    d = capsule(P, (-0.40, 0.74, 0.050 * s), (-0.18, 0.66, 0.060 * s), 0.026, 0.040)
    return smin(d, capsule(P, (-0.18, 0.66, 0.060 * s), (0.00, 0.62, 0.060 * s), 0.040, 0.026), 0.02)


def i_vi(P):      # giblets: liver, gizzard and heart in the body cavity
    d = ellipsoid(P, (0.12, 0.76, 0), (0.15, 0.10, 0.11))
    d = smin(d, sphere(P, (0.02, 0.84, 0.0), 0.075), 0.03)
    return d


INTERNAL = [('a_fi', i_fi, True), ('a_vi', i_vi, False)]


def bones(P):
    d = capsule(P, (-0.48, 1.32, 0), (-0.30, 0.98, 0), 0.026, 0.03)             # neck
    d = np.minimum(d, capsule(P, (-0.30, 0.98, 0), (0.52, 1.00, 0), 0.03, 0.028))   # back
    d = np.minimum(d, capsule(P, (0.52, 1.00, 0), (0.62, 1.06, 0), 0.028, 0.02))
    d = np.minimum(d, ellipsoid(P, (-0.20, 0.62, 0), (0.30, 0.20, 0.013)))      # keel
    for s in SIDES:
        d = np.minimum(d, capsule(P, (-0.24, 0.92, 0.17 * s), (0.02, 0.86, 0.27 * s), 0.022, 0.02))    # humerus
        d = np.minimum(d, capsule(P, (0.02, 0.86, 0.28 * s), (0.30, 0.90, 0.28 * s), 0.018, 0.016))    # forearm
        d = np.minimum(d, capsule(P, (0.10, 0.98, 0.12 * s), (0.50, 0.96, 0.10 * s), 0.024, 0.02))     # pelvis
        d = np.minimum(d, capsule(P, (0.24, 0.86, 0.17 * s), (0.15, 0.62, 0.17 * s), 0.026, 0.024))    # femur
        d = np.minimum(d, capsule(P, (0.15, 0.60, 0.165 * s), (0.11, 0.40, 0.155 * s), 0.024, 0.02))   # drumstick bone
        d = np.minimum(d, capsule(P, (0.11, 0.38, 0.15 * s), (0.09, 0.06, 0.145 * s), 0.018, 0.016))
    return d.astype(F)


def rim(Vc):
    """Skin and the thin yellow fat under it."""
    y = Vc[:, 1]
    return (0.011 + 0.008 * fbm(Vc, 7.0, 2, 4)) * sstep(0.30, 0.45, y)


def hide_color(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    B = lambda c: np.broadcast_to(np.array(c, F), P.shape)
    n = fbm(P, 5.0, 3, 3)
    n2 = fbm(P * [1.0, 2.6, 1.0], 26.0, 2, 7)        # feather streaks
    col = mix(B((0.96, 0.93, 0.86)).copy(), B((0.88, 0.84, 0.76)), np.clip(0.15 + 0.8 * n, 0, 1))
    col = col * (0.93 + 0.12 * n2)[:, None]
    col = mix(col, B((0.98, 0.96, 0.91)), 0.5 * sstep(0.65, 0.50, y) * sstep(0.35, 0.0, x))               # pale breast and belly
    wingm = sstep(0.24, 0.29, np.abs(z)) * sstep(0.70, 0.78, y) * sstep(-0.12, -0.04, x)
    col = mix(col, col * 0.86, 0.6 * wingm * sstep(0.2, 0.5, x))                                          # shaded flight feathers
    tail = sstep(0.55, 0.65, x) * sstep(1.00, 1.10, y)
    col = mix(col, B((0.84, 0.80, 0.72)), 0.5 * tail)
    # bare yellow shanks and toes
    col = mix(col, B((0.93, 0.72, 0.28)), sstep(0.37, 0.33, y))
    col = mix(col, B((0.80, 0.56, 0.20)), sstep(0.03, 0.012, y))
    # head: red comb, face and wattles, yellow beak, white feathers behind
    comb = sstep(1.42, 1.44, y) * sstep(-0.36, -0.40, x)
    face = sstep(-0.46, -0.49, x) * sstep(1.20, 1.23, y)
    watt = sstep(-0.53, -0.55, x) * sstep(1.29, 1.27, y) * sstep(1.16, 1.18, y)
    col = mix(col, B((0.84, 0.15, 0.14)), np.maximum(np.maximum(comb, face), watt))
    beak = sstep(-0.585, -0.60, x) * sstep(1.25, 1.26, y)
    col = mix(col, B((0.95, 0.74, 0.30)), beak)
    return np.clip(col, 0, 1).astype(F)


def preview(path='out/hen.png', h=0.012):
    """Side view at three depths and a top view, coloured by piece."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import cow
    xs, ys, zs = grid_points(*BBOX, h)
    vol = eval_grid(body, xs, ys, zs)
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing='ij')
    D = cow.seed_dist(X, Y, SEEDS, Z)
    lab = np.argmin(D, 0).astype(float)
    fig, ax = plt.subplots(2, 3, figsize=(21, 13))
    for k, zc in enumerate((0.02, 0.15, 0.28)):
        iz = int(np.argmin(np.abs(zs - zc)))
        L_ = lab[:, :, iz].copy(); L_[vol[:, :, iz] > 0] = np.nan
        a = ax[0, k]; a.pcolormesh(xs, ys, L_.T, cmap='tab10', vmin=0, vmax=9, shading='auto')
        a.contour(xs, ys, vol.min(axis=2).T, levels=[0], colors='k', linewidths=1)
        a.set_title('z=%.2f' % zc); a.set_aspect('equal')
    for k, yc in enumerate((0.55, 0.80, 1.0)):
        iy = int(np.argmin(np.abs(ys - yc)))
        L_ = lab[:, iy, :].copy(); L_[vol[:, iy, :] > 0] = np.nan
        a = ax[1, k]; a.pcolormesh(xs, zs, L_.T, cmap='tab10', vmin=0, vmax=9, shading='auto')
        a.set_title('y=%.2f' % yc); a.set_aspect('equal')
    names = list(SEEDS)
    fig.suptitle('  '.join('%d=%s' % (i, n) for i, n in enumerate(names)))
    fig.tight_layout(); fig.savefig(path, dpi=60)


if __name__ == '__main__':
    import sys, cow
    if len(sys.argv) > 1 and sys.argv[1] == 'preview':
        preview()
    else:
        pk = Pack()
        cow.build_pieces(pk, h=float(sys.argv[1]) if len(sys.argv) > 1 else 0.02, spec=sys.modules[__name__])
        print('bytes', pk.write('out/hen_test.bin'))
