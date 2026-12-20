"""Small constructed checks, with no field recordings or training data."""

from collections import Counter
from math import isclose

import numpy as np

from analysis import predictions
from predict import evaluate
from reach import ceiling, conservative, lower_phase, refined
from signals import Mark, RATE, Recording, paths


def record(marks, end=4.0):
    return Recording("artificial", "one", "one", "array", end, sorted(marks, key=lambda m: m.time), Counter())


def clocks(wobble):
    """Independent fixed schedules can appear responsive."""
    marks = []
    for n in range(5):
        s = (-1) ** n
        marks.append(Mark((600 * n + wobble * s + 100) / 1000, 0, 0, n))
        if n < 4:
            marks.append(Mark((600 * n + 300 - 5 * s + 100) / 1000, 100, 100, n + 10))
    _, cases, counts = next(evaluate(record(marks)))
    cases = [c for c in cases if c.b.end.locator == 3]
    if wobble == 10:
        assert counts["fixed_lag_pairs"] == 2 and not cases
    else:
        assert len(cases) == 1
    # Compute errors even on the deliberately rejected example.
    b, a = marks[6].time, marks[7].time
    p = 0.6 - 2 * wobble / 1000
    gap = marks[8].time - b
    f = [
        p,
        p + 0.1 * (a - b - p / 2),
        p + 0.1 * (marks[5].time + 0.6 - b - p / 2),
        marks[4].time - marks[2].time,
    ]
    errors = [round(abs(gap - v) * 1000, 6) for v in f]
    if cases:
        q = predictions(cases[0])
        assert np.allclose(f, [q[k] for k in ("median", "adjusted", "anticipated", "lag2")])
    print(f"±{wobble} ms, {len(cases)} admitted, errors", errors)
    return errors


def imposed(a):
    """Two directions in six-channel pressure with a known shift in the return."""
    rng = np.random.default_rng(105)
    x = np.zeros((6, 4 * RATE))
    pos = np.array([-42.0, -41.0, -40.0, 0.0, 1.0, 2.0])
    for slope, anchor in ((-10, 2.4), (12, 2.4 + a)):
        schedule = anchor - np.arange(4) * (0.6 if slope < 0 else 0.644)
        if slope < 0:
            schedule = np.r_[schedule, anchor + 0.6 + 0.1 * (a - 0.3)]
        for t in schedule:
            pulse = rng.normal(0, 300, 13)
            for ch, d in enumerate(pos.astype(int)):
                j = round(t * RATE) + slope * d
                x[ch, j - 6 : j + 7] = pulse
    marks, counts = paths(x, pos)
    assert counts["blind"] == 9
    rec = record(marks)
    (c,) = [c for c in next(evaluate(rec))[1] if c.b.end.time == 2.4]
    assert c.status == "scored" and isclose(c.outcome, c.b.period + c.correction, abs_tol=1e-10)
    # Truncation, earlier marks, an ambiguous return and missing coverage.
    assert paths(x[:, : int(c.issue * RATE)], pos)[0] == [m for m in marks if m.time < c.issue]
    for gap, slope, support, label in (
        (0.44, -160, -160, "before_cut"),
        (0.49, -160, -160, "in_buffer"),
        (0.53, -143, -143, "rival"),
        (0.55, -160, None, "local_only"),
    ):
        rival = Mark(2.4 + gap, slope, support, 555)
        assert next(evaluate(record(marks + [rival])))[1][0].status == label
    for end, label in ((3.0, "edge"), (4.0, "missing")):
        assert next(evaluate(record(marks[:-1], end)))[1][0].status == label


def propagation():
    # Stationary direct paths and arbitrary waiting. B is at the origin.
    rng = np.random.default_rng(79)
    a, p, q = rng.normal(size=(3, 50000, 3))

    def norm(u):
        return np.linalg.norm(u, axis=1)

    flight = norm(a) + rng.exponential(0.2, len(p))
    x, y = (flight + norm(r) - norm(r - a) for r in (p, q))
    limit = norm(p - q) ** 2 / (2 * (np.sqrt(y) - np.sqrt(x)) ** 2)
    assert np.all(limit + 1e-10 >= np.where(x <= y, norm(p), norm(q)))
    assert isclose(ceiling(0.0, 0.01, 28.0), 28.0) and np.isinf(ceiling(0.1, 0.1, 42))
    # Keep both inter-phone differences. Exercise the analytical refinement.
    lo = np.where((x <= y)[:, None], p, q)
    for u, v, b, d, r, s in zip(
        np.minimum(x, y),
        np.maximum(x, y),
        norm(lo),
        norm(p - q),
        abs(norm(q - a) - norm(p - a)),
        abs(norm(p) - norm(q)),
    ):
        assert refined(u, v, d, r, s) >= b - 1e-10
    # Perturb picks on two pairs and test the weaker motion-adjusted ceiling.
    pos = np.array([-42.0, -41.0, -40.0, 0.0, 1.0, 2.0])
    for low, h, e in ((0.052320, 0.054080, 0.00025), (0.061106, 0.066014, 0.001), (0.050434, 0.063246, 0.003)):
        assert np.isinf(conservative({3: low, 5: low, 0: h, 2: h}, pos, e))
    d = np.array([1.0, 0.0, 0.0])
    finite = 0
    for u, v, t in zip(a[:2000] * 500, p[:2000] * 500, flight[:2000] * 500):
        cue, target = {}, {}
        for j in (0, 2, 3, 5):
            z = v + pos[j] * d
            end = (t + np.linalg.norm(z)) / 1500
            lag = end - np.linalg.norm(z - u) / 1500
            start = end - lag * (1 + rng.uniform(-0.006, 0.006))
            cue[j] = round(start * 500000) + rng.integers(-124, 125)
            target[j] = round(end * 500000) + rng.integers(-124, 125)
        lags = {j: (target[j] - cue[j]) / 500000 for j in cue}
        if min(lags.values()) < 0:
            continue
        cap = conservative(lags, pos, 0.00025, (cue, target))
        assert cap >= np.linalg.norm(v)
        finite += np.isfinite(cap)
    assert finite > 0
    print("50,000 static and 2,000 perturbed geometries passed,", finite, "finite perturbed caps")


def check():
    import flexible

    flexible.verify()
    assert clocks(10) == [40, 37.5, 38.5, 0]
    assert clocks(15) == [60, 56.5, 57.5, 0]
    imposed(0.18)
    imposed(0.42)
    print("Both imposed corrections recovered. Prefix and blocking checks passed.")
    propagation()
    # Extremal subsonic motions and adverse opposing errors on adjacent ticks.
    rng = np.random.default_rng(790)
    for e in (0.00025, 0.001, 0.003):
        p = rng.uniform(0.35, 1.2, (10000, 3))
        gaps = p * (1400 - 15) / (1400 + 10) - 2 * e
        heard = rng.uniform(0.01, 1.8, len(gaps))
        obs = heard * (1400 + 15) / (1400 - 10) + 2 * e
        phases = [lower_phase(t, g, e) for t, g in zip(obs, np.median(gaps, axis=1))]
        assert np.allclose(phases, heard / np.median(p, axis=1))
    print("Listener bound at the extreme of each error budget passed.")
