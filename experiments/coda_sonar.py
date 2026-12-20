"""T-126. Check timing, rapid returns and shared peaks in two CETI tables."""
import argparse
import hashlib
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import openpyxl
import soundfile as sf
import xlrd
from scipy.signal import butter, sosfilt

S = 1_000_000_000
MS = S//1000
INPUTS = {p: h for h, p in (line.split() for line in
          Path(__file__).with_name("coda-sonar.sha256").read_text().splitlines())}
BOOK = "IPI_dataset.xlsx"
INPUTS[BOOK] = "8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e"


def checked(root, p):
    with (root/p).open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != INPUTS[p]:
            raise ValueError(f"Check release of {p}")
    return root/p


def ns(t):
    return round(t*S)


def first_clicks(root, split):
    wb = openpyxl.load_workbook(checked(root, BOOK), read_only=True)
    records = defaultdict(list)
    for sheet in wb:
        for i, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), 2):
            year, kind, day, name, toa, phase = row[:6]
            name = name.strip()
            if f"Remote/{name}.xls" not in INPUTS:
                continue
            assert year == 2023 and day.month == 3 and kind == "1st clicks"
            if (day.day <= 4) != (split == "dev"):
                continue
            records[day.day, name, sheet.title].append((ns(toa), i, phase))
    wb.close()
    assert len(records) == len({k[1] for k in records}) == (5 if split == "dev" else 7)
    return records


def examine(root, key, rows, details, diagnostic):
    day, name, unit = key
    audio, fs = sf.read(checked(root, f"Remote/{name}.WAV"))
    assert fs == 96000 and audio.ndim == 1
    levels = np.abs(sosfilt(butter(4, [2000, 20000], fs=fs, btype="bandpass",
                                   output="sos"), audio))
    sheet = xlrd.open_workbook(str(checked(root, f"Remote/{name}.xls"))).sheet_by_index(0)
    codas, starts = [], []
    for i in range(sheet.nrows):
        ts = [ns(t) for t in sheet.row_values(i) if t != ""]
        assert ts == sorted(ts)
        starts.append((ts[0], i+1))
        codas.extend((t, i+1, j) for j, t in enumerate(ts, 1))
    codas.sort()
    starts.sort()
    rows.sort()

    # Coverage ceiling over any contiguous excerpt of the same length.
    lo = best = 0
    for hi, (t, _, _) in enumerate(rows):
        while (t-rows[lo][0])*fs >= len(audio)*S:
            lo += 1
        best = max(best, hi-lo+1)
    print("span", name, len(audio)/fs, rows[0][0]/S, rows[-1][0]/S,
          "minimum outside", len(rows)-best)

    def inside(t):
        return 0 <= t*fs < len(audio)*S

    def peak(t):
        mid = round(t*fs/S)
        a, b = max(0, mid-192), min(len(levels), mid+193)
        return a+np.argmax(levels[a:b])

    if diagnostic:
        clock_diagnostic(name, rows, levels, fs, peak, codas)
        if name == "CETI23-225":
            reuse(rows, fs, peak, codas, audio, details)

    def clock(marks):
        test = [t for t, *_ in marks if t >= 52*MS and inside(t+2*MS)]
        n = len(test)
        wins = sum(int(levels[peak(t)] > levels[peak(t-50*MS)]) for t in test)
        return f"{wins}/{n}", n >= 10 and wins > .60*n

    ca, a_ok = clock(codas)
    cb, b_ok = clock(rows)
    verified = a_ok and b_ok
    times = np.array([t for t, *_ in codas if inside(t)])
    valid = [inside(t) for t, _, _ in rows]
    shifts = Counter()
    clash = set()
    same = 0
    for t, r, _ in rows:
        if not inside(t):
            continue
        for offset in (-50, 0, 50):
            if np.any(np.abs(times-(t+offset*MS)) <= 2*MS):
                shifts[offset] += 1
        if np.any(np.abs(times-t) <= 2*MS):
            clash.add(r)
            dt, x, i, j = min((abs(t-x), x, i, j) for x, i, j in codas if inside(x))
            shared = int(peak(x) == peak(t))
            same += shared
            if details:
                print("match", name, unit, r, i, j, dt/MS, shared, peak(x), peak(t))
    print("file", day, name, unit, "A series marks outside clock", len(starts), len(codas),
          sum(not inside(t) for t, *_ in codas), ca, "B marks outside clock", len(rows),
          valid.count(False), cb, "verified", verified, "near -50 0 +50 exact",
          shifts[-50], shifts[0], shifts[50], same)

    def cue(t):
        j = bisect_right(starts, (t-40*MS, float("inf")))-1
        if j >= 0 and t-starts[j][0] <= 300*MS and inside(starts[j][0]):
            return starts[j][1]
        return 0

    def gap(j):
        if 0 < j < len(rows) and valid[j-1] and valid[j]:
            d = rows[j][0]-rows[j-1][0]
            if 20*MS <= d <= 2*S:
                return d
        return None

    excluded = Counter()
    cases = []
    for i, (t, r, _) in enumerate(rows):
        if not valid[i]:
            excluded["outside"] += 1
            continue
        if gap(i) is None:
            excluded["no_prior_gap"] += 1
            continue
        if gap(i+1) is None:
            excluded["no_next_gap"] += 1
            continue
        hist = []
        for j in range(i, max(i-5, 0), -1):
            if gap(j) is None:
                break
            hist.append(gap(j) <= 300*MS)
        p = (1+sum(hist))/(2+len(hist))
        flag, older = cue(t), cue(t-S)
        y = int(gap(i+1) <= 300*MS)
        triple = rows[i-1:i+2]
        clean = all(k not in clash for _, k, _ in triple)
        phases = [v for _, _, v in triple if isinstance(v, (int, float))]
        stable = len(phases) == 3 and max(phases)-min(phases) <= .2+1e-12
        guard = clean and stable and verified
        cases.append((day, name, p, y, flag > 0, older > 0, clean, guard))
        if details:
            print("case", day, name, unit, *(k for _, k, _ in triple), flag, older,
                  gap(i+1)/MS, y, f"{p:.8f}", f"{(2*p/(1+p) if flag else p):.8f}",
                  int(clean), int(stable), int(verified))
    print("excluded", name, dict(excluded), "scored", len(cases))
    return cases


def reuse(rows, fs, peak, codas, audio, details):
    """Compare only marks inside the selected excerpt. Never wrap them."""
    t0 = 20*S
    ticks = np.array([x for x, *_ in codas])
    near, strong = Counter(), Counter()
    seen, groups, offsets = set(), Counter(), Counter()
    covered = []
    times = []
    raw_hits = 0

    def raw_peak(t):
        k = round(t*fs/S)
        a = max(k-192, 0)
        return a+np.argmax(np.abs(audio[a:k+193]))

    for v, r, _ in rows:
        t = v-t0
        if not 0 <= t*fs < len(audio)*S:
            continue
        covered.append(t)
        for dt in (-50, 0, 50):
            offsets[dt] += int(np.any(np.abs(ticks-(t+dt*MS)) <= 2*MS))
        x, i, j = codas[np.argmin(np.abs(ticks-t))]
        if abs(x-t) > 2*MS:
            continue
        hit = peak(x) == peak(t)
        for tolerance in (.5, 1, 2):
            if abs(x-t) <= tolerance*MS:
                near[tolerance] += 1
                strong[tolerance] += int(hit)
        raw_hits += int(raw_peak(x) == raw_peak(t))
        if hit:
            seen.add(peak(x))
            groups[i] += 1
            times.append(t/S)
        if details:
            print("reuse", r, i, j, t/S, (t-x)/MS, peak(x), peak(t),
                  raw_peak(x), raw_peak(t))
    print("aligned", len(covered), "near -50 0 +50", *[offsets[d] for d in (-50, 0, 50)],
          "raw hits", raw_hits)
    for k in (.5, 1, 2):
        print("within", k, "ms", near[k], "identical", strong[k])
    print("distinct peaks", len(seen), "series", len(groups), "range",
          min(times, default=None), max(times, default=None), "top", groups.most_common(3))


def clock_diagnostic(name, rows, levels, fs, peak, codas):
    """Post hoc audio diagnostics only. No offset feeds back into a forecast."""
    from scipy.ndimage import maximum_filter1d

    t = np.array([r[0] for r in rows])
    radius = fs//500
    a = maximum_filter1d(levels, size=2*radius+1)
    offsets = np.arange(-5, 6)*(fs//20)
    candidates = []
    c = np.array([x for x, *_ in codas])
    for sec in range(t[-1]//S+1):
        ticks = t-sec*S
        good = (ticks >= 252*MS) & ((ticks+252*MS)*fs < len(a)*S)
        odd = t[good]//S % 2 == 1
        mids = np.rint(ticks[good]*fs/S).astype(int)
        heights = a[mids[:, None]+offsets]
        winners = heights == heights.max(axis=1, keepdims=True)
        winners[winners.sum(axis=1) > 1] = False
        train, test = winners[~odd].sum(axis=0), winners[odd].sum(axis=0)
        n, m = len(odd)-int(odd.sum()), int(odd.sum())
        if name == "CETI23-225" and sec == 20:
            far = np.all(np.abs(ticks[good, None]-c) > 2*MS, axis=1)
            mask = odd & far
            print("odd away", f"{winners[mask, 5].sum()}/{mask.sum()}")
        if sec == 0:
            print("at zero", name, f"{train[5]}/{n}", f"{test[5]}/{m}")
        if min(n, m) >= 10:
            candidates.append(((train[5]-n/11)/np.sqrt(n), -sec, train[5], n,
                               test[5], m, np.delete(test, 5).max()))
    if candidates:
        _, neg, h, n, k, m, rival = max(candidates)
        print("crop", name, "tried", len(candidates), "start", -neg,
              "even odd rival", f"{h}/{n}", f"{k}/{m}", rival,
              "pass", bool(2*h >= n and 2*k >= m and k > rival))
    else:
        print("crop", name, "no candidate")
    if name != "CETI23-225":
        return
    counts = []
    for sec in range(130):
        hits = 0
        for x in (t[(0 <= t) & (t < 130*S)]+sec*S) % (130*S):
            i = np.argmin(np.abs(c-x))
            if abs(c[i]-x) <= 2*MS and peak(c[i]) == peak(x):
                hits += 1
        counts.append(hits)
    print("shared at zero", counts[0], "other offsets", dict(Counter(counts[1:])),
          "at least observed", sum(h >= counts[0] for h in counts[1:]), "/129")


def score(label, cases):
    if not cases:
        print(label, "no cases")
        return
    day, file, p, y, flag, older, _, _ = map(np.array, zip(*cases))
    boosted = 2*p/(1+p)
    predictions = np.column_stack((p, np.where(flag, boosted, p),
                                   np.where(flag, p/(2-p), p), np.where(older, boosted, p)))
    err = (predictions-y[:, None])**2
    dates, counts = np.unique(day, return_counts=True)
    wt = np.array([1/(len(dates)*n) for n in counts])
    w = wt[np.searchsorted(dates, day)]
    savings = (err[:, 0]-(boosted-y)**2)*w
    rng = np.random.default_rng(125)
    null = np.zeros(999)
    expectation = 0.
    for f in np.unique(file):
        idx = file == f
        flags = flag[idx].astype(int)
        a = savings[idx]
        if len(a) == 1:
            gains = flags*a
        else:
            gains = np.array([np.roll(flags, j) @ a for j in range(1, len(a))])
        null += rng.choice(gains, size=len(null))
        expectation += gains.mean()

    def report(key, mask):
        a = mask & flag
        b = mask & ~flag
        losses = np.average(err[mask], weights=w[mask], axis=0)
        gain = losses[0]-losses[1]
        print(label, key, len(err[mask]), f"{y[a].sum()}/{a.sum()}",
              f"{y[b].sum()}/{b.sum()}", *(f"{v:.7f}" for v in losses),
              f"{gain:+.7f}")
        return gain

    for d in dates:
        report(d, day == d)
    gain = report("total", day > 0)
    print("rotated loss", f"{w @ err[:, 0]-expectation:.7f}", "tail",
          (1+np.sum(null >= gain-1e-12))/1000)
    if len(dates) > 1:
        print("omit", *(f"{d}={np.average((err[:, 0]-err[:, 1])[day != d], weights=w[day != d]):+.7f}"
                        for d in dates))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--split", choices=["dev", "reserve"], required=True)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--diagnostic", action="store_true")
    args = parser.parse_args()
    all_cases = []
    for key, rows in sorted(first_clicks(args.root, args.split).items()):
        all_cases.extend(examine(args.root, key, rows, args.details, args.diagnostic))
    for label, subset in [("raw", all_cases), ("time", [c for c in all_cases if c[-2]]),
                          ("guard", [c for c in all_cases if c[-1]])]:
        score(label, subset)
