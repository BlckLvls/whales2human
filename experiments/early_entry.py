"""T-108. Does a recent A onset predict that B beats its own clock?"""
import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd
from scipy import ndimage, signal
from scipy.optimize import minimize
from scipy.special import expit

MS = 1_000_000
S = 1000*MS
DAYS = dict(zip("106a 114b 119b 061b 078a 085a 090b".split(),
                "20140416 20140424 20140429 20150302 20150319 20150326 20150331".split()))
EXTRA = "dswp-2014-2016-retagged-maor-2025.csv"
HASH = {f: sha for name in ("inputs.sha256", "early-audio.sha256")
        for sha, f in (k.split() for k in Path(__file__).with_name(name).read_text().splitlines())}
HASH[EXTRA] = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
BIRTH, GREEDY = "20230708", "synthetic"


def ns(t):
    return round(float(t)*S)


def checked(root, path):
    f = root/path
    with f.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != HASH[path]:
            raise ValueError(f"Check {path}")
    return f


def read(root):
    data, groups = defaultdict(dict), defaultdict(list)
    flagged = set()
    for path in ("S01/sperm-whale-dialogues.csv", EXTRA, "S05/Haifa_annotations.csv"):
        with checked(root, path).open(newline="") as stream:
            for j, r in enumerate(csv.DictReader(stream), 2):
                if "TfS" in r:
                    key = BIRTH, r["Recording"]
                    start, n, focal = ns(r["TfS"]), 40, r["SegmentWhale"] == "1"
                else:
                    tag = r["REC"][2:6]
                    if path == EXTRA:
                        if r["Tag"] != "sw103a":
                            continue
                        day, focal = "20160412", float(r["Focal"]) == 1
                    else:
                        day = next((v for k, v in DAYS.items() if k[:3] == tag[:3]), None)
                        if not day:
                            continue
                        focal = r["Whale"] == "1"
                    key = day, r["REC"]
                    start, n = ns(r["TsTo"]), int(float(r["nClicks"]))
                gaps = [ns(r[f"ICI{k}"]) for k in range(1, n)]
                while gaps and gaps[-1] == 0:
                    gaps.pop()
                if path.startswith("S01/"):
                    if focal and len(gaps) >= 3:
                        peers = groups[day, len(gaps)]
                        for other, i, v in peers:
                            if tag != other and max(abs(x-y) for x, y in zip(v, gaps)) <= 2*MS:
                                flagged.update((i, j))
                        peers.append((tag, j, gaps))
                    if tag not in DAYS:
                        continue
                data[key][j] = focal, list(accumulate(gaps, initial=start))
    print("double-credit rows", len(flagged))
    for path in sorted(HASH):
        if not path.endswith(".xls") or not path.startswith("S04/"):
            continue
        f = checked(root, path)
        sheet = xlrd.open_workbook(str(f)).sheet_by_index(0)
        if (not set(sheet.col_values(1)[1:]) <= {0, 1}
                or f.stem in ("sw140b_Coda_27", "sw143a_Coda_8")):
            print("omit", f.stem, sheet.nrows-1)
            continue
        day = "20180523" if f.stem.startswith("sw143") else "20180520"
        for i in range(1, sheet.nrows):
            row = sheet.row_values(i)
            data[day, f.stem][i+1] = row[1] == 1, [ns(x) for x in row[4:] if x != ""]
    same = Counter()
    for (day, rec), calls in list(data.items()):
        if day != BIRTH:
            continue
        end = -1
        for j, (role, ts) in sorted(calls.items(), key=lambda item: (item[1][1][0], item[0])):
            first = ts[0] >= end
            if first:
                end = ts[-1]
            data[GREEDY, rec][j] = first, ts
            same[role, first] += 1
    print("birth actual / synthetic counts", dict(same))
    return data, flagged


@dataclass
class Case:
    day: str
    rec: str
    anchor: int
    target: int
    entrant: int | None
    x: list
    y: bool


def select(day, rec, calls, flagged, counts):
    marks = sorted((t, j) for j, (_, ts) in calls.items() for t in ts)
    counts.update(recordings=1, series=len(calls), clicks=len(marks))
    a, b, bad = [], [], set(flagged)
    for j, (who, ts) in calls.items():
        t = ts[0]
        lo = bisect_left(marks, (t-2*MS,))
        hi = bisect_right(marks, (t+2*MS, float("inf")))
        if any(k != j for _, k in marks[lo:hi]):
            bad.add(j)
        if who:
            b.append((t, j))
        elif j not in bad:
            a.append((t, j))
        else:
            counts["A_conflict"] += 1
    b.sort()
    a.sort()
    counts["B"] += len(b)

    def fresh(now):
        return [j for t, j in a if 100*MS <= now-t <= 600*MS]

    for i, (start, j) in enumerate(b):
        period = start-b[i-1][0] if i else 0
        now = start+period-S
        history = [k for t, k in b[:i] if start-8*S <= t < start]
        if not 2*S <= period <= 8*S:
            counts["no_period"] += 1
        elif j in bad or bad.intersection(history):
            counts["history_conflict"] += 1
        elif i+1 == len(b) or b[i+1][0] > now+3*S:
            counts["unobserved"] += 1
        elif b[i+1][0] <= now:
            counts["already"] += 1
        elif b[i+1][1] in bad:
            counts["target_conflict"] += 1
        else:
            counts["scored"] += 1
            hits = fresh(now)
            seen = [t for t in calls[j][1] if t <= now]
            x = [period/S, (period/S)**2, len(history),
                 sum(start-8*S <= t < start for t, _ in a),
                 sum(start <= t <= now-100*MS for t, _ in a),
                 len(seen), (now-max(seen))/S, bool(hits),
                 bool(fresh(now-period)), bool(fresh(now-S))]
            yield Case(day, rec, j, b[i+1][1], hits[-1] if hits else None,
                       x, b[i+1][0] < now+S)


def fit(x, y, train):
    mu, sd = x[train].mean(0), x[train].std(0)
    sd[sd == 0] = 1
    z = np.column_stack((np.ones(len(x)), (x-mu)/sd))[train]

    def objective(w):
        h = z @ w
        g = z.T @ (expit(h)-y[train])
        g[1:] += 5*w[1:]
        return np.logaddexp(0, h).sum()-h @ y[train]+2.5*w[1:] @ w[1:], g

    result = minimize(objective, np.zeros(z.shape[1]), method="L-BFGS-B", jac=True,
                      options={"ftol": 1e-14, "gtol": 1e-9})
    if not result.success:
        raise RuntimeError(result.message)
    w = result.x
    beta = w[1:]/sd
    return (x-mu) @ beta+w[0], beta[-1]


def score(cases, details):
    x = np.array([c.x for c in cases], float)
    days = np.array([c.day for c in cases])
    y = np.array([c.y for c in cases], int)
    dev = np.isin(days, list(DAYS.values()))
    transfer = ~dev & ~np.isin(days, [BIRTH, GREEDY])
    flag = x[:, 7].astype(bool)
    logits = np.zeros((len(y), 5))
    for d in [*DAYS.values(), "pooled"]:
        test = days == d if d != "pooled" else ~dev
        for j, extra in enumerate([[], [7], [8], [8, 7], [9]]):
            pred, coef = fit(x[:, list(range(7))+extra], y, dev & ~test)
            logits[test, j] = pred[test]
            if j == 1:
                print("coefficient", d, f"{coef:+.6f}")
                if d == "pooled":
                    slope = coef
    prob = expit(logits)
    losses = (prob-y[:, None])**2
    gain = losses[:, 0]-losses[:, 1]
    if details:
        for i, c in enumerate(cases):
            print("case", c.day, c.rec, c.anchor, c.target, c.entrant, y[i],
                  *(f"{v:.8f}" for v in [*prob[i], gain[i]]))

    def weights(mask):
        counts = Counter(days[mask])
        return np.array([1/(len(counts)*counts[d]) if ok else 0 for ok, d in zip(mask, days)])

    for label, group in [(d, days == d) for d in np.unique(days)]+[("dev", dev), ("transfer", transfer)]:
        w = weights(group)
        print(label, "n", group.sum(), "flagged / rest",
              *(f"{y[group & f].sum()}/{(group & f).sum()}" for f in (flag, ~flag)),
              "flag expected", *(f"{v:.3f}" for v in prob[group & flag, :2].sum(0)),
              "losses", *(f"{v:.7f}" for v in w @ losses), "gain", f"{w @ gain:+.7f}")
        if label in ("dev", "transfer"):
            for day in np.unique(days[group]):
                print("omit", day, f"{weights(group & (days != day)) @ gain:+.7f}")
    groups = defaultdict(list)
    for i in np.flatnonzero(transfer):
        groups[cases[i].rec].append(i)
    move = [v for v in groups.values() if 0 < flag[v].sum() < len(v)]
    rng = np.random.default_rng(104)
    w = weights(transfer)
    null = []
    for _ in range(999):
        shuffled = x[:, 7].copy()
        for v in move:
            shuffled[v] = np.roll(shuffled[v], rng.integers(len(v)))
        updated = expit(logits[:, 1]+slope*(shuffled-x[:, 7]))
        null.append(w @ (losses[:, 0]-(updated-y)**2))
    print("movable", len(move), sum(map(len, move)), "null", np.mean(null),
          "tail", (1+sum(v >= w @ gain-1e-12 for v in null))/1000)
    return gain


def role_check(data):
    """Diagnostic only. Actual marks and a greedy allocation are separate histories."""
    totals = defaultdict(Counter)
    for (day, rec), calls in data.items():
        if day == GREEDY:
            continue
        masks = [(day, set())]
        if day == BIRTH:
            masks.append(("birth-clean", {898, 3123, 3546}))
        for label, drop in masks:
            actual = synthetic = -1
            counts = totals[label]
            for j, (role, ts) in sorted(calls.items(), key=lambda item: (item[1][1][0], item[0])):
                if j in drop:
                    continue
                free = ts[0] >= synthetic
                counts["total"] += 1
                counts["agree"] += int(free == role)
                counts["B_as_A"] += int(role and not free)
                counts["A_as_B"] += int(not role and free)
                counts["B" if role else "A"] += 1
                if ts[0] < actual:
                    counts["B_inside" if role else "A_inside"] += 1
                if free:
                    synthetic = ts[-1]
                if role:
                    actual = max(actual, ts[-1])
    for label, counts in sorted(totals.items()):
        print("roles", label, dict(counts))


def audio(root, data, cases, gain):
    sos = signal.butter(4, [3000, 20000], fs=60000, btype="bandpass", output="sos")

    def pulse(f, t):
        k = round(t*60000/S)
        if k < 1800 or k+1800 > len(f):
            return None
        f.seek(k-1800)
        wave = signal.sosfiltfilt(sos, f.read(3600))
        power = ndimage.uniform_filter1d(wave**2, 15)
        peak = 1680+np.argmax(power[1680:1921])
        if power[peak] <= 0 or power[peak] < 16*np.median(power):
            return None
        return wave[peak-42:peak+42]

    def match(a, b):
        window = np.lib.stride_tricks.sliding_window_view(b, 60)
        ref = a[12:-12]
        norm = np.linalg.norm(ref)*np.linalg.norm(window, axis=1)
        return np.max(abs(window @ ref)/np.maximum(norm, 1e-18))

    for c, g in zip(cases, gain):
        if not c.day.startswith("2018") or not c.entrant:
            continue
        with sf.SoundFile(checked(root, f"S04/{c.rec}.flac")) as f:
            assert f.samplerate == 60000 and f.channels == 1
            rows = data[c.day, c.rec]
            waves = [pulse(f, t) for j in (c.entrant, c.target) for t in rows[j][1][:2]]
        print("audio", c.rec, c.entrant, c.target, int(c.y), f"{g:+.6f}", end=" ")
        if len(waves) != 4 or any(v is None for v in waves):
            print("weak")
            continue
        a, b, d, e = waves
        within = min(match(a, b), match(d, e))
        across = max(match(x, z) for x in (a, b) for z in (d, e))
        print(f"{within:.4f}", f"{across:.4f}", "pass" if within >= .65 and across < .55 else "uncertain")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    data, flagged = read(args.root)
    counts = defaultdict(Counter)
    cases = []
    for (day, rec), calls in sorted(data.items()):
        omit = flagged if day in DAYS.values() else set()
        cases.extend(select(day, rec, calls, omit, counts[day]))
    for d, c in sorted(counts.items()):
        print(d, dict(c))
    gain = score(cases, args.details)
    audio(args.root, data, cases, gain)
    role_check(data)
