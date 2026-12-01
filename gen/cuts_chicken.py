"""Retail chicken cuts for the display case, laid out the way a shop tray holds them. Units: metres. X length, Y up, Z depth."""
import numpy as np
from sdf import *
import cuts as B
import chicken
from cuts import ell2, poly2, slab, bump, two, sstep, XZ, FAR

K = {}       # registry: name -> dict(build, bbox, h, mat)
SKIN = '#f2dcc2'                                                   # raw skin: pale cream
WH = dict(meat='#f1bcab', meat2='#e2a291', fat=SKIN, marb=0.0, grain=0.7, gloss=0.55, rough=0.42)    # breast: white meat
DK = dict(meat='#e39a8c', meat2='#c97b70', fat=SKIN, marb=0.0, grain=0.6, gloss=0.5, rough=0.44)     # leg: dark meat
SK = dict(meat='#f1d7bb', meat2='#e5c2a0', fat='#f6e6cc', marb=0.0, grain=0.0, gloss=0.55, rough=0.42, marrow=0.004)   # skin-covered pieces
YL = dict(meat='#f0c873', meat2='#e2ad52', fat='#f5ddb0', marb=0.0, grain=0.0, gloss=0.45, rough=0.48, marrow=0.003)   # feet


def cut(name, bbox, h, mat):
    return B.cut(name, bbox, h, mat, reg=K)


def U(*ds):
    out = ds[0]
    for d in ds[1:]:
        out = np.minimum(out, d)
    return out


def floor(d, P, y=0.002):
    return np.maximum(d, -(P[:, 1] - y))


def turn(P, c, ang):
    """Rotate points about the Y axis through c (x, z) so a piece can be laid at an angle."""
    x = P[:, 0] - c[0]; z = P[:, 2] - c[1]
    ca, sa = np.cos(ang), np.sin(ang)
    Q = P.copy(); Q[:, 0] = ca * x + sa * z; Q[:, 2] = -sa * x + ca * z
    return Q


# ============================================================ breast
@cut('ape', ((-0.13, -0.01, -0.11), (0.13, 0.09, 0.11)), 0.0048, dict(WH, marrow=0.004))
def breast(P):
    """Whole breast on the bone, skin on: two teardrop halves either side of the keel, broad at the wing end."""
    X, Y, Z = P[:, 0], P[:, 1], P[:, 2]
    k = 1.0 - 0.55 * sstep(-0.06, 0.11, X)                                   # narrower and thinner toward the tip
    d = None
    for s in (1, -1):
        Q = np.stack([X, Y / (0.55 + 0.45 * k), (Z - 0.048 * s * k) / k], 1)
        e = ellipsoid(Q, (-0.005, 0.0, 0.0), (0.112, 0.062, 0.052)) * k
        d = e if d is None else smin(d, e, 0.01)
    d = smax(d, -(np.abs(Z) - 0.004 + 0.4 * np.maximum(0.05 - Y, 0)), 0.006)  # crease along the keel
    d = floor(d, P) + bump(P, 22, 0.003, 3) + bump(P, 150, 0.0009, 8)       # skin bumps
    skin = -(d + 0.004) + 0.03 * sstep(-0.085, -0.10, X) * sstep(0.004, 0.02, Y)   # the wing end shows the meat
    skin = np.maximum(skin, -(Y - 0.008))
    keel = capsule(P, (0.115, 0.004, 0), (0.07, 0.045, 0), 0.006, 0.0045)    # white cartilage at the tip
    return d, skin, keel, None


@cut('apf', ((-0.14, -0.01, -0.11), (0.14, 0.05, 0.11)), 0.0046, dict(WH, grainDir=[1, 0, 0.2], seamW=0.0025, seamCol='#f8efe6'))
def fillet(P):
    """Two boneless, skinless breast fillets."""
    d = None; seam = None
    for cz, ang, sx in ((0.048, 0.12, 1), (-0.05, -0.1, -1)):
        Q = turn(P, (0, cz), ang)
        X, Z = Q[:, 0] * sx, Q[:, 2]
        o = poly2(X, Z, [(-0.12, -0.004), (-0.08, 0.034), (0.03, 0.044), (0.10, 0.028), (0.115, -0.006), (0.06, -0.038), (-0.06, -0.026)], 0.014) + bump(Q * [1, 0, 1], 18, 0.005, 2)
        ht = 0.019 - 0.011 * sstep(-0.02, -0.12, X)                             # thick at the shoulder end, thin at the tip
        s = slab(Q, o, ht, 0.008, yc=ht)
        d = s if d is None else np.minimum(d, s)
        sm = Z + 0.012 - 0.01 * np.sin(X * 30)
        seam = sm if seam is None else np.where(np.abs(P[:, 2] - cz) < 0.06, sm, seam)
    return d, None, None, np.where(np.abs(P[:, 0]) < 0.09, seam, FAR)


@cut('afi', ((-0.12, -0.01, -0.09), (0.12, 0.04, 0.09)), 0.0040, dict(WH, meat='#f3c2b3', grainDir=[1, 0, 0], seamW=0.0035, seamCol='#fbf5ee'))
def tenders(P):
    """Four tenderloins (the small muscle under the breast) with the white tendon at one end."""
    d = None
    for i, cz in enumerate((-0.06, -0.02, 0.02, 0.06)):
        Q = turn(P, (0, cz), 0.06 * (i - 1.5))
        X, Y, Z = Q[:, 0], Q[:, 1], Q[:, 2]
        e = capsule(np.stack([X, Y / 0.7, Z], 1), (-0.09, 0.016, 0), (0.0, 0.016, 0.002), 0.008, 0.017)
        e = smin(e, capsule(np.stack([X, Y / 0.7, Z], 1), (0.0, 0.016, 0.002), (0.09, 0.016, -0.002), 0.017, 0.011), 0.01) * 0.7
        d = e if d is None else np.minimum(d, e)
    d = floor(d, P) + bump(P, 30, 0.002, 4)
    seam = np.abs(np.mod(P[:, 2] + 0.08, 0.04) - 0.02) - 0.0002
    return d, None, None, np.where(P[:, 0] < -0.055, seam, FAR)


# ============================================================ wings
def flatseg(Q, a, b, w, th, yc):
    """A flattened segment from a to b (x, z) of half-width w and half-thickness th, centred at height yc."""
    X, Y, Z = Q[:, 0], Q[:, 1], Q[:, 2]
    ax, az = a; bx, bz = b
    ex, ez = bx - ax, bz - az
    t = np.clip(((X - ax) * ex + (Z - az) * ez) / (ex * ex + ez * ez), 0, 1)
    dist = np.sqrt((X - ax - t * ex) ** 2 + (Z - az - t * ez) ** 2)
    ww = w(t) if callable(w) else w
    a2 = dist - ww; b2 = np.abs(Y - yc) - th
    r = min(th, 0.006)
    return (np.minimum(np.maximum(a2 + r, b2 + r), 0) + np.sqrt(np.maximum(a2 + r, 0) ** 2 + np.maximum(b2 + r, 0) ** 2) - r).astype(F)


def one_wing(P, c, ang, parts=(1, 1, 1)):
    """A wing laid flat in its Z shape: drumette, flat (two bones under a web of skin) and tip."""
    Q = turn(P, c, ang)
    A, B, C, D = (-0.075, 0.03), (0.0, -0.012), (0.07, 0.02), (0.105, -0.022)
    out = []
    if parts[0]:
        dm = capsule(Q, (A[0], 0.019, A[1]), (B[0], 0.017, B[1]), 0.019, 0.012)          # club-shaped drumette
        dm = smin(dm, sphere(Q, (A[0] - 0.006, 0.018, A[1] + 0.003), 0.012), 0.008)
        out.append(dm)
    if parts[1]:
        out.append(flatseg(Q, B, C, lambda t: 0.017 + 0.006 * np.sin(np.pi * t), 0.009, 0.012))
    if parts[2]:
        out.append(flatseg(Q, C, D, lambda t: 0.012 - 0.008 * t, 0.005, 0.008))
    d = out[0]
    for o in out[1:]:
        d = smin(d, o, 0.01)
    bone = sphere(Q, (A[0] - 0.014, 0.018, A[1] + 0.003), 0.0075) if parts[0] else np.full(len(P), FAR, F)
    return d, bone


@cut('aal', ((-0.14, -0.01, -0.11), (0.14, 0.05, 0.11)), 0.0040, dict(SK))
def wings(P):
    """Two whole wings."""
    a, ba = one_wing(P, (-0.005, 0.05), 0.05)
    b, bb = one_wing(P, (0.005, -0.05), np.pi + 0.05)
    d = floor(np.minimum(a, b), P) + bump(P, 50, 0.0015, 3) + bump(P, 160, 0.0007, 4)
    return d, None, np.minimum(ba, bb), None


@cut('aax', ((-0.13, -0.01, -0.10), (0.13, 0.05, 0.10)), 0.0040, dict(SK))
def wingettes(P):
    """Party wings: drumettes and flats, cut at the joints."""
    d = None; bone = None
    for (cx, cz, ang, pt) in ((-0.045, -0.06, 0.7, (1, 0, 0)), (-0.05, 0.0, 0.5, (1, 0, 0)), (-0.04, 0.06, 0.8, (1, 0, 0)),
                              (0.025, -0.06, -0.4, (0, 1, 0)), (0.03, 0.0, -0.25, (0, 1, 0)), (0.025, 0.06, -0.45, (0, 1, 0))):
        Q = P.copy(); Q[:, 0] -= cx
        a, b = one_wing(Q, (-0.035 if pt[0] else 0.035, cz), ang, pt)
        d = a if d is None else np.minimum(d, a)
        bone = b if bone is None else np.minimum(bone, b)
    d = floor(d, P) + bump(P, 50, 0.0015, 5) + bump(P, 160, 0.0007, 6)
    return d, None, bone, None


# ============================================================ legs
def drum(P, c, ang, L=0.11):
    """Drumstick: a teardrop of meat on a bone that ends in a knuckle."""
    Q = turn(P, c, ang)
    d = capsule(Q, (-L / 2 + 0.03, 0.026, 0), (L / 2 - 0.035, 0.024, 0), 0.03, 0.011)
    d = smin(d, sphere(Q, (L / 2 - 0.012, 0.016, 0), 0.012), 0.008)
    bone = sphere(Q, (L / 2 - 0.006, 0.016, 0), 0.0085)
    return d, bone


def thigh(P, c, ang, k=1.0):
    """Bone-in thigh, skin side up: a rounded, lumpy pad with the skin pulled tight over it."""
    Q = turn(P, c, ang) / k
    X, Y, Z = Q[:, 0], Q[:, 1], Q[:, 2]
    o = ell2(X, Z, (0.0, 0.0), (0.052, 0.042), 0.2) + 0.008 * (fbm(Q * [1, 0, 1], 22, 2, 7) - 0.5) + 0.006 * np.sin(np.arctan2(Z, X) * 3 + 1)
    ht = 0.016 + 0.007 * (1 - np.clip((X / 0.05) ** 2 + (Z / 0.04) ** 2, 0, 1))
    d = slab(Q, o, ht, 0.012, yc=ht)
    d = smin(d, capsule(Q, (0.035, 0.016, -0.026), (0.062, 0.016, -0.04), 0.012, 0.009), 0.01)
    bone = sphere(Q, (0.066, 0.016, -0.042), 0.0085)
    skin = -(Y - 2 * ht + 0.007) - 0.003 * np.sin(X * 90 + Z * 60)            # skin over the top, dark meat round the sides
    return d * k, bone * k, skin * k


@cut('apr', ((-0.15, -0.01, -0.11), (0.15, 0.06, 0.11)), 0.0046, dict(DK, marrow=0.004))
def legquarter(P):
    """Two whole legs (thigh and drumstick in one piece), skin on."""
    d = None; bone = None
    for cz, ang, sx in ((0.045, 0.1, 1), (-0.05, -0.12, -1)):
        Q = P.copy(); Q[:, 0] *= sx
        a, ba, _ = thigh(Q, (-0.06, cz), 0.0)
        b, bb = drum(Q, (0.045, cz), 0.0, 0.13)
        e = smin(a, b, 0.02)
        d = e if d is None else np.minimum(d, e)
        bone = bb if bone is None else np.minimum(bone, bb)
    d = floor(d, P) + bump(P, 28, 0.003, 7)
    skin = -(d + 0.005) + np.where(P[:, 1] < 0.014, 0.03, 0.0)
    return d, skin, bone, None


@cut('amu', ((-0.13, -0.01, -0.11), (0.13, 0.06, 0.11)), 0.0044, dict(DK, marrow=0.004))
def thighs(P):
    """Four thighs, bone in, skin on."""
    d = bone = skin = None
    for cx, cz, ang in ((-0.058, -0.05, 0.3), (0.058, -0.052, -0.2), (-0.054, 0.052, -0.15), (0.062, 0.05, 0.25)):
        a, b, s = thigh(P, (cx, cz), ang, 0.82)
        if d is None:
            d, bone, skin = a, b, s
        else:
            pick = a < d
            skin = np.where(pick, s, skin); d = np.minimum(d, a); bone = np.minimum(bone, b)
    return floor(d, P), skin, bone, None


@cut('api', ((-0.13, -0.01, -0.10), (0.13, 0.06, 0.10)), 0.0042, dict(SK, meat='#efcfb2', meat2='#dfb795'))
def drumsticks(P):
    """Three drumsticks, laid head to tail."""
    d = bone = None
    for cz, ang in ((-0.064, 0.05), (0.0, np.pi - 0.04), (0.064, 0.03)):
        a, b = drum(P, (0.0, cz), ang, 0.12)
        d = a if d is None else np.minimum(d, a)
        bone = b if bone is None else np.minimum(bone, b)
    return floor(d, P) + bump(P, 50, 0.0015, 2), None, bone, None


# ============================================================ frame, neck, feet
@cut('aca', ((-0.14, -0.01, -0.09), (0.14, 0.07, 0.09)), 0.0046, dict(DK, meat='#d98a7f', meat2='#bb6c63', grain=0.2, marrow=0.002, seamW=0.0))
def carcass(P):
    """The carcass: back and ribcage with the meat that is left on them, for stock. Laid cavity up."""
    X, Y, Z = P[:, 0], P[:, 1], P[:, 2]
    shell = ellipsoid(P, (0, 0.058, 0), (0.12, 0.058, 0.07))
    inner = ellipsoid(P, (0.005, 0.064, 0), (0.104, 0.048, 0.056))
    d = np.maximum(shell, -inner)
    d = np.maximum(d, Y - 0.052 - 0.006 * np.sin(X * 60))                     # open on top
    d = smin(d, capsule(P, (-0.11, 0.02, 0), (0.11, 0.018, 0), 0.012, 0.014), 0.01)       # spine along the bottom
    d = floor(d + bump(P, 34, 0.004, 3), P)
    per = np.abs(np.mod(X + 0.5, 0.026) - 0.013)
    rib = np.maximum(per - 0.0022, np.maximum(-inner - 0.005, np.abs(X) - 0.065))  # ribs show on the inside
    spine = capsule(P, (-0.12, 0.024, 0), (0.12, 0.022, 0), 0.0075)
    return d, None, np.minimum(rib, spine), None


@cut('acu', ((-0.12, -0.01, -0.09), (0.12, 0.04, 0.09)), 0.0040, dict(SK, meat='#ebc3a6', meat2='#d9a988', marrow=0.004))
def necks(P):
    """Three necks: a row of vertebrae under a loose skin."""
    d = bone = None
    for cz, ang in ((-0.05, 0.08), (0.0, -0.05), (0.05, 0.1)):
        Q = turn(P, (0.0, cz), ang)
        X, Y, Z = Q[:, 0], Q[:, 1], Q[:, 2]
        r = 0.013 + 0.0025 * np.cos(X * 260) - 0.003 * sstep(0.0, 0.09, X)
        e = np.sqrt(Z * Z + (Y - 0.015) ** 2) - r
        e = np.maximum(e, np.abs(X) - 0.095)
        d = e if d is None else np.minimum(d, e)
        b = np.where(X > 0.09, np.sqrt(Z * Z + (Y - 0.015) ** 2) - 0.006, FAR)
        bone = b if bone is None else np.minimum(bone, b)
    return floor(d, P).astype(F), None, bone.astype(F), None


def foot(P, c, ang):
    Q = turn(P, c, ang)
    d = capsule(Q, (-0.10, 0.012, 0), (0.0, 0.012, 0), 0.011, 0.012)          # shank
    for tz, tx in ((0.032, 0.062), (0.0, 0.075), (-0.032, 0.062)):
        d = smin(d, capsule(Q, (0.004, 0.010, 0), (tx, 0.008, tz), 0.009, 0.0055), 0.006)
    d = smin(d, capsule(Q, (-0.004, 0.009, 0.004), (-0.028, 0.007, 0.022), 0.007, 0.004), 0.005)   # back toe
    d = d + 0.0008 * np.sin(Q[:, 0] * 900) * sstep(0.0, -0.02, Q[:, 0])          # scales on the shank
    bone = np.where(Q[:, 0] < -0.098, capsule(Q, (-0.12, 0.012, 0), (0.0, 0.012, 0), 0.0055), FAR)
    return d, bone


@cut('apa', ((-0.13, -0.01, -0.10), (0.13, 0.04, 0.10)), 0.0036, dict(YL))
def feet(P):
    d = bone = None
    for cx, cz, ang in ((0.0, -0.055, 0.1), (0.01, 0.0, -0.08), (-0.005, 0.055, 0.14)):
        a, b = foot(P, (cx, cz), ang)
        d = a if d is None else np.minimum(d, a)
        bone = b if bone is None else np.minimum(bone, b)
    return floor(d, P), None, bone, None


# ============================================================ giblets and ground
@cut('ahi', ((-0.11, -0.01, -0.09), (0.11, 0.04, 0.09)), 0.0038,
     dict(meat='#7c2b25', meat2='#5f1c18', fat='#e9d2a4', marb=0.0, grain=0.0, gloss=1.0, rough=0.2, bone=0))
def livers(P):
    d = None
    rng = np.random.RandomState(4)
    for cx, cz in ((-0.06, -0.045), (0.0, -0.05), (0.06, -0.04), (-0.055, 0.025), (0.01, 0.02), (0.065, 0.035), (-0.02, 0.07)):
        a = rng.uniform(0, np.pi)
        Q = turn(P, (cx, cz), a)
        e = ellipsoid(Q, (-0.012, 0.011, -0.006), (0.03, 0.012, 0.02))
        e = smin(e, ellipsoid(Q, (0.016, 0.010, 0.008), (0.024, 0.011, 0.017)), 0.008)
        d = e if d is None else smin(d, e, 0.004)
    return floor(d, P) + bump(P, 40, 0.0025, 3), None, None, None


@cut('amo', ((-0.11, -0.01, -0.09), (0.11, 0.045, 0.09)), 0.0038,
     dict(meat='#a2453f', meat2='#843330', fat='#dfe0e2', marb=0.0, grain=0.3, gloss=0.8, rough=0.3, bone=0, seamW=0.006, seamCol='#e6e7ea'))
def gizzards(P):
    """Gizzards: two firm dark lobes joined by a silvery-white membrane."""
    d = seam = None
    for cx, cz, a in ((-0.05, -0.04, 0.3), (0.05, -0.04, -0.4), (-0.045, 0.045, 1.2), (0.05, 0.045, 0.7)):
        Q = turn(P, (cx, cz), a)
        X, Y, Z = Q[:, 0], Q[:, 1], Q[:, 2]
        e = smin(ellipsoid(Q, (-0.017, 0.015, 0), (0.024, 0.016, 0.026)), ellipsoid(Q, (0.017, 0.015, 0), (0.024, 0.016, 0.026)), 0.01)
        sm = np.abs(X) - 0.004
        if d is None:
            d, seam = e, sm
        else:
            seam = np.where(e < d, sm, seam); d = np.minimum(d, e)
    return floor(d, P) + bump(P, 50, 0.0015, 4), None, None, seam


@cut('aco', ((-0.10, -0.01, -0.08), (0.10, 0.045, 0.08)), 0.0034,
     dict(meat='#8e2a2a', meat2='#6c1d1f', fat='#f0dfb4', marb=0.0, grain=0.4, grainDir=[1, 0, 0], gloss=0.8, rough=0.3, bone=0))
def hearts(P):
    """Hearts: small cones with a cap of fat at the wide end."""
    d = fat = None
    rng = np.random.RandomState(7)
    for i in range(9):
        cx = -0.06 + (i % 3) * 0.06 + rng.uniform(-0.008, 0.008); cz = -0.05 + (i // 3) * 0.05 + rng.uniform(-0.006, 0.006)
        Q = turn(P, (cx, cz), rng.uniform(0, 2 * np.pi))
        e = capsule(Q, (-0.012, 0.013, 0), (0.016, 0.011, 0), 0.014, 0.005)
        f = Q[:, 0] + 0.017
        if d is None:
            d, fat = e, f
        else:
            fat = np.where(e < d, f, fat); d = np.minimum(d, e)
    return floor(d, P) + bump(P, 60, 0.0012, 6), fat, None, None


cut('amd', ((-0.12, -0.01, -0.09), (0.12, 0.08, 0.09)), 0.0048,
    dict(meat='#f1c0b0', meat2='#e2a796', fat='#f6ead8', marb=1.0, marbScale=230, grain=0.0, gloss=0.4, rough=0.5))(B.ground)


# ============================================================ whole birds
def plucked(P, feet=False):
    """A plucked, trussed bird lying on its back: breast up, drumsticks tied over the tail end."""
    X, Y, Z = P[:, 0], P[:, 1], P[:, 2]
    d = ellipsoid(P, (0.0, 0.055, 0), (0.115, 0.06, 0.085))
    for s in (1, -1):
        d = smin(d, ellipsoid(P, (-0.02, 0.075, 0.035 * s), (0.085, 0.045, 0.045)), 0.03)           # breast lobes
        d = smin(d, capsule(P, (0.07, 0.065, 0.06 * s), (0.14, 0.105, 0.03 * s), 0.032, 0.013), 0.025)   # drumsticks up
        d = smin(d, sphere(P, (0.145, 0.108, 0.028 * s), 0.013), 0.008)
        d = smin(d, capsule(P, (-0.07, 0.03, 0.08 * s), (0.0, 0.02, 0.098 * s), 0.02, 0.016), 0.02)        # wings tucked
        if feet:
            d = smin(d, capsule(P, (0.15, 0.11, 0.028 * s), (0.22, 0.11, 0.035 * s), 0.009, 0.008), 0.006)
            for tz in (0.018, 0.0, -0.018):
                d = smin(d, capsule(P, (0.22, 0.11, 0.035 * s), (0.25, 0.10, (0.035 + tz) * s), 0.006, 0.004), 0.004)
    d = smax(d, -(np.abs(Z) - 0.004 + 0.6 * np.maximum(0.112 - Y, 0)), 0.01)     # line of the keel
    d = smax(d, -sphere(P, (-0.12, 0.06, 0), 0.02), 0.01)                       # neck opening
    d = floor(d, P) + bump(P, 40, 0.0018, 9)
    shank = (X - 0.155) if feet else np.full(len(P), -1.0, F)                   # fat field marks the yellow feet
    return d.astype(F), (-shank).astype(F) if feet else None, None, None


cut('aen', ((-0.15, -0.005, -0.12), (0.17, 0.15, 0.12)), 0.0044, dict(SK, gloss=0.6))(lambda P: plucked(P))
cut('agl', ((-0.15, -0.005, -0.12), (0.27, 0.15, 0.12)), 0.0046,
    dict(SK, meat='#f0d39b', meat2='#e3bc78', fat='#eeb64a', gloss=0.55))(lambda P: plucked(P, feet=True))


if __name__ == '__main__':
    import sys
    pk = Pack()
    only = sys.argv[1].split(',') if len(sys.argv) > 1 else None
    mats = B.build_cuts(pk, only, reg=K)
    cols = 6
    for i, e in enumerate(pk.entries):
        e['at'] = [(i % cols - (cols - 1) / 2) * 0.36, 0.0, (i // cols - 1) * 0.30]
    print('bytes', pk.write('out/chicken_cuts_test.bin', dict(mats=mats)))
