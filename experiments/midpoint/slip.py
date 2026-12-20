"""Four selected alternatives outside the affine delay fit. Conditional timing constructions only."""

import argparse
from itertools import pairwise
from math import acos, cos, degrees, dist, radians, sin
from pathlib import Path
from statistics import median

# Seconds into January 11 file, primary, B4 locator, baseline m, smaller P angle,
# alternate companion A and B links. Times are samples at 100 kHz.
CASES = {
    "98": (9900, "B", 9891620, 636, 50.482553, (9701269, 9757869, 9832055), (9711964, 9766266, 9820047)),
    "C1": (6300, "C", 7926477, 665, 117.044877, (7797723, 7866724, 7931765), (7807397, 7862251, 7916610)),
    "C2": (
        6300,
        "C",
        14402014,
        664,
        112.139524,
        (14275686, 14340145, 14411187),
        (14224895, 14294994, 14366851),
    ),
    "383": (
        6300,
        "B",
        14717028,
        664,
        128.295193,
        (14545290, 14616601, 14691413),
        (14598924, 14647265, 14695284),
    ),
}
FILE = "2024-01-11--08-00-48--04-35-27"
FS, C = 100000, 1440


def clocks(label):
    import json

    if label == "383":
        return (14510253, 14581520, 14656310, 14728894), (14574373, 14620674, 14669678, 14717028, 14768711)
    loc = CASES[label][2]
    r = next(
        p for p in json.loads(Path(__file__).with_name("earlier-ticks.json").read_text()) if p["B4"] == loc
    )
    return tuple(t + loc for t in r["a"]), tuple(t + loc for t in r["b"][:3] + [0, r["b"][3]])


def witness(label):
    p = clocks(label)
    _, _, _, D, theta, *q = CASES[label]
    # Pick the midpoint of the three-observation delay range.
    difference = []
    for t, z in zip(p, q):
        raw = [(l - k) * C / FS for k, l in zip(t, z)]
        difference.append((max(raw) + min(raw)) / 2)
    x, y = difference
    assert abs(x) < D and abs(y) < D
    angle = radians(theta)
    r = (D * D - x * x) / (2 * (D * cos(angle) + x))
    s = (D - y) / 2
    assert r > 0 and s > 0
    a, b = (r * cos(angle), r * sin(angle)), (s, 0)
    primary, secondary = (0, 0), (D, 0)
    em = []
    extras = []
    for t, z, pos, d in zip(p, q, (a, b), difference):
        u, w = dist(primary, pos), dist(secondary, pos)
        assert abs(w - u - d) < 1e-8
        seq = []
        for j, k in enumerate(t):
            # Use only one nonzero excess per earlier pair. All later primary paths are direct.
            residual = (z[j] - k) * C / FS - d if j < 3 else 0
            ep, eq = max(0, -residual), max(0, residual)
            extras.append(abs(residual))
            time = k / FS - (u + ep) / C
            seq.append(time)
            assert abs(time + (u + ep) / C - k / FS) < 1e-10
            if j < 3:
                assert abs(time + (w + eq) / C - z[j] / FS) < 1e-10
        assert all(v > u0 for u0, v in pairwise(seq))
        em.append(seq)
    wait = em[1][-1] - em[0][-1] - dist(a, b) / C
    assert max(extras) <= 50 and wait > 0
    second = degrees(acos((D - a[0]) / dist(secondary, a)))
    print(
        label,
        "ranges",
        round(r, 3),
        round(s, 3),
        "angles",
        theta,
        round(second, 3),
        "max excess",
        round(max(extras), 4),
        "wait ms",
        round(1000 * wait, 4),
    )


def trackcheck(opener):
    import numpy as np

    intervals = {"98": (96, 98, 101), "C1": (76, 78, 81), "C2": (140, 143, 146), "383": (144, 146, 149)}
    with opener(FILE + ".hdf5") as f:
        for label, (start, _, _, base, *_) in CASES.items():
            lo, ref, hi = intervals[label]
            stations = []
            motion = []
            for name in ("B", "C"):
                tr = f["recorders/Rec-" + name + "/track"]
                x = np.column_stack([tr[k][start + lo : start + hi + 1] for k in "xyz"])
                stations.append(x[ref - lo])
                motion.append(float(np.max(np.linalg.norm(x - stations[-1], axis=1))))
            error = abs(dist(*stations) - base)
            print(label, "movement and rounding m", *[round(k, 4) for k in motion + [error]])
            assert max(motion) + error < 1


def pressure(folder, label):
    import blind
    import numpy as np
    import prior
    import tetra

    start, view, loc, _, theta, *qs = CASES[label]
    key = FILE + "_" + str(start)
    left = folder / f"{key}_{view}.f32"
    right = folder / f"{key}_{'C' if view == 'B' else 'B'}.f32"
    row = next(
        line for line in (prior.HERE / "prior-spacing.txt").read_text().splitlines() if line.split()[0] == key
    )
    bands = [tuple(map(int, s.split("="))) for s in row.split()[1:]]
    a, b = clocks(label)
    period = median(b[i + 1] - b[i] for i in range(3))
    end = (4 * b[3] + 3 * period) // 200000 * 50000
    issue = (b[3] + 0.75 * period + 5000) / FS
    rec = tetra.read(left, FILE[:10], FILE, 0.40, issue)
    rec.marks = [r for r in rec.marks if r.time <= issue - 0.05 + 1e-10]
    case = next(r for r in prior.opportunities(rec) if r.b.end.locator == loc)
    assert abs(prior.angle(case) - theta) < 1e-5
    assert tuple(m.locator for m in case.a.marks) == a and tuple(m.locator for m in case.b.marks) == b[:4]
    models = []
    for ticks, q in zip((a[:3], b[:3]), qs):
        rad = max(prior.gate(prior.ranges(bands, t)[1]) for t in ticks)
        assert ticks[0] >= rad + 428 and ticks[-1] + rad + 428 < end
        m = blind.Find(blind.source(left)[:, :end], blind.source(right)[:, :end], set(ticks), rad)
        old = m.paths(ticks, 0)
        assert old.strong
        rho, ids = [], []
        for t, k in zip(ticks, q):
            times, corr, which = m.near(t, 0)
            (j,) = np.flatnonzero(times == k)
            rho.append(float(corr[j]))
            ids.append(which[j])
        assert min(rho) >= 0.35 and median(rho) >= 0.45
        axes = blind.direction(np.array(q) / FS, m.cd[ids])
        assert blind.valid(axes)
        _, rate, resid, fit = blind.model(m.ref / FS, np.array(q) - m.ref, 1200, 150)
        inside = any(r.times == q for r in old.routes)
        assert bool(fit) == inside
        spread = np.nanmax(np.ptp(m.cd[ids], axis=0))
        print(
            label,
            ticks[0],
            "min and median NCC",
            round(min(rho), 3),
            round(median(rho), 3),
            "rate, residual",
            round(rate / 100, 3),
            round(resid / 100, 3),
            "axis span",
            spread,
            "in original",
            inside,
        )
        models.append((old.primary, axes, inside))
        m.clear()
    assert not all(z[2] for z in models)
    assert min(abs(j - k) for j in qs[0] for k in qs[1]) > 100
    print(
        label,
        "fitted separation",
        *[
            round(blind.dsep(models[0][i], models[1][i], t), 2)
            for i, t in enumerate(((a[2] + b[2]) / (2 * FS), (qs[0][2] + qs[1][2]) / (2 * FS)))
        ],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path, nargs="?")
    parser.add_argument("--tracks", action="store_true")
    parser.add_argument("--remote", action="store_true")
    opts = parser.parse_args()
    for label in CASES:
        witness(label)
        if opts.inputs:
            pressure(opts.inputs / "S09", label)
    if opts.tracks:
        from prepare import archive

        trackcheck(lambda name: archive(opts.inputs / "S09", name, opts.remote))
