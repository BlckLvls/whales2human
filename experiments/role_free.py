"""T-129. Count overlap with supplied, discarded and timing-only labels."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from datetime import datetime
from itertools import groupby
from pathlib import Path
from typing import NamedTuple

import numpy as np
import xlrd

DEV = set("106 114 119 061 078 085 090".split())
HERE = Path(__file__).parent
FILES = {f: h for name in ("inputs", "paired-opening")
         for h, f in (line.split() for line in (HERE/(name+".sha256")).read_text().splitlines())}
S = 10**9


class Mark(NamedTuple):
    t: int
    row: int
    d: int
    role: int
    gaps: tuple


def ns(t):
    return round(float(t)*S)


def checked(root, path):
    with (root/path).open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != FILES[path]:
            raise ValueError(f"Check release of {path}")
    return root/path


def datasets(root):
    tags, records = Counter(), defaultdict(list)
    with checked(root, "S01/sperm-whale-dialogues.csv").open(newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            rec = r["REC"]
            tag = rec[2:6]
            if tag[:3] not in DEV:
                continue
            tags[tag] += 1
            g = tuple(ns(r[f"ICI{k}"]) for k in range(1, 29) if float(r[f"ICI{k}"]) > 0)
            records[rec].append(Mark(ns(r["TsTo"]), i, sum(g), int(r["Whale"]), g))
    chosen = {}
    for j in sorted(DEV):
        tag = min((k for k in tags if k[:3] == j), key=lambda k: (-tags[k], k))
        chosen[tag] = datetime.strptime(("14" if j[0] == "1" else "15")+j, "%y%j").date().isoformat()
    print("views", sorted(tags.items()), "using", sorted(chosen))
    yield "S01", {(chosen[r[2:6]], r): sorted(m)
                  for r, m in records.items() if r[2:6] in chosen}
    birth = defaultdict(list)
    with checked(root, "S05/Haifa_annotations.csv").open(newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            name = r["Recording"]
            g = tuple(ns(r[f"ICI{k}"]) for k in range(1, 40))
            assert min(g) >= 0
            birth[name, name].append(Mark(ns(r["TfS"]), i, sum(g), 0, ()))
    yield "S05", {k: sorted(v) for k, v in birth.items()}
    for series in ("CETI22", "CETI23"):
        data = {}
        for f in sorted(FILES):
            if not f.startswith("Remote/"+series) or not f.endswith(".xls"):
                continue
            name = Path(f).stem
            sheet = xlrd.open_workbook(str(checked(root, f))).sheet_by_index(0)
            marks = []
            for i in range(sheet.nrows):
                ts = [ns(t) for t in sheet.row_values(i) if t != ""]
                assert ts == sorted(ts)
                marks.append(Mark(ts[0], i+1, ts[-1]-ts[0], 0, ()))
            data[name, name] = sorted(marks)
        yield series, data


def track_ids(starts, lengths):
    free = []
    result = []
    for t, d in zip(starts, lengths):
        for j, end in enumerate(free):
            if end <= t:
                free[j] = t+d
                break
        else:
            j = len(free)
            free.append(t+d)
        result.append(j)
    return result


def disputed(marks):
    """For each B row, which A roles contain at least one potential copy?"""
    copies = defaultdict(set)
    close = set()
    for i, a in enumerate(marks):
        for b in marks[i+1:]:
            if b.t-a.t > S:
                break
            if b.t-a.t <= S//10:
                close.update([a.row, b.row])
            if (a.role != b.role and len(a.gaps) == len(b.gaps)
                    and all(abs(x-y) <= 2_000_000 for x, y in zip(a.gaps, b.gaps))):
                copies[a.row].add(b.role)
                copies[b.row].add(a.role)
    return copies, close


def measure(marks, span, copies, details, name):
    """Every count and expectation below includes ordered pairs."""
    n = len(marks)
    counts = Counter(m.role for m in marks)
    tracks = track_ids([m.t for m in marks], [m.d for m in marks])
    allocation = Counter(tracks)
    blocked = Counter(role for b in marks for role in copies.get(b.row, ()))
    out = Counter(n=n, rec=1, multirole=int(len(counts) > 1),
                  blocked=sum(blocked.values()))
    for i, a in enumerate(marks):
        out["all_e"] += a.d*(n-1)/span
        out["cross_e"] += a.d*(n-counts[a.role])/span
        out["kept_e"] += a.d*(n-counts[a.role]-blocked[a.role])/span
        out["track_e"] += a.d*(n-allocation[tracks[i]])/span
        for j in range(i+1, n):
            b = marks[j]
            if b.t >= a.t+a.d:
                break
            if b.t == a.t:
                continue
            cross = a.role != b.role
            keep = cross and a.role not in copies.get(b.row, ())
            out["all_o"] += 1
            out["cross_o"] += int(cross)
            out["kept_o"] += int(keep)
            out["track_o"] += int(tracks[i] != tracks[j])
            if details:
                print("pair", name, a.row, b.row, a.role, b.role, (b.t-a.t)/S, int(keep))
    if n > 1:
        prob = sum(k*(n-k) for k in counts.values())/(n*(n-1))
        for suffix in ("o", "e"):
            out["shuffle_"+suffix] = prob*out["all_"+suffix]
    return out


def ratio(a, b):
    return a/b if b else float("nan")


def describe(sample, subset, table):
    total = sum(table.values(), Counter())
    groups = sorted(table)
    print(sample, subset, "recs", total["rec"], "multi", total["multirole"],
          "marks", total["n"], "copy exclusions", total["blocked"])
    for kind in (["kept", "cross", "all", "track", "shuffle"] if sample == "S01" else ["all"]):
        o, e = kind+"_o", kind+"_e"
        a, b = total[o], total[e]
        leave = [ratio(a-table[d][o], b-table[d][e]) for d in groups if b > table[d][e]+1e-10]
        print(kind, f"{a:.3f} {b:.5f} {ratio(a,b):.5f}", "delete",
              f"{min(leave):.5f} {max(leave):.5f}" if leave else "NA")
    if sample == "S01":
        print("fractions", *(f"{ratio(total['cross_'+k],total['all_'+k]):.5f}"
                             for k in ("o", "e")))
        for d in groups:
            c = table[d]
            print(d, c["n"], *(f"{c[a+'_o']}/{c[a+'_e']:.3f}" for a in ("kept", "cross", "all", "track")))


def retain(starts, lengths, roles, size):
    free = [0]*size
    out = []
    for t, d, k in zip(starts, lengths, roles):
        if free[k] > t:
            for k, end in enumerate(free):
                if end <= t:
                    break
            else:
                k = len(free)
                free.append(t+d)
        out.append(k)
        free[k] = t+d
    return out


def rotate(records):
    """Shift each role's whole train, then discard labels and count all starts."""
    rng = np.random.default_rng(129)
    total = np.zeros(999, int)
    for name in sorted(records):
        marks, span = records[name]
        roles, inverse = np.unique([m.role for m in marks], return_inverse=True)
        if len(roles) == 1:
            # Supplied S01 tracks never overlap themselves. Check before skipping.
            assert all(b.t >= a.t+a.d or b.t == a.t for a, b in zip(marks, marks[1:]))
            continue
        lo = marks[0].t
        t = np.array([m.t-lo for m in marks])
        d = np.array([m.d for m in marks])
        shifts = rng.integers(span, size=(len(total), len(roles)))
        x = (t+shifts[:, inverse]) % span
        for i, starts in enumerate(x):
            z = np.sort(starts)
            z = np.concatenate((z, z+span))
            hi = np.searchsorted(z, starts+d)
            lower = np.searchsorted(z, starts, side="right")
            total[i] += np.maximum(0, hi-lower).sum()
    print("rotated", total.mean(), np.quantile(total, [.025, .5, .975]),
          "at least 665", int(sum(total >= 665)), "of", len(total))


def simulate(records):
    """Uniform independent starts on circles. Assign tracks after cutting at zero."""
    rng = np.random.default_rng(104)
    trials = 999
    observed = np.zeros((4, trials))
    changes = size = 0
    expected = np.zeros_like(observed)
    for name in sorted(records):
        marks, span = records[name]
        n = len(marks)
        if n < 2:
            continue
        lengths = np.array([m.d/span for m in marks])
        roles = np.array([m.role for m in marks])
        u = rng.random((trials, n))
        order = np.argsort(u, axis=1)
        x = np.take_along_axis(u, order, axis=1)
        d = lengths[order]
        ids, codes = np.unique(roles, return_inverse=True)
        r = codes[order]
        partial = np.array([retain(a, b, c, len(ids)) for a, b, c in
                            zip(x.tolist(), d.tolist(), r.tolist())])
        changes += np.count_nonzero(partial != r)
        size += r.size
        labels = np.array([track_ids(a, b) for a, b in zip(x.tolist(), d.tolist())])

        # Count forward neighbors on a doubled circle. Durations never exceed one lap.
        idx = np.arange(n)
        z = np.hstack([x, x+1])
        for h in range(1, n):
            inside = z[:, h:h+n] < x+d
            if not inside.any():
                break
            j = (idx+h) % n
            observed[0] += inside.sum(axis=1)
            observed[1] += (inside & (r != r[:, j])).sum(axis=1)
            observed[2] += (inside & (labels != labels[:, j])).sum(axis=1)
            observed[3] += (inside & (partial != partial[:, j])).sum(axis=1)
        expected[0] += (n-1)*lengths.sum()
        expected[1] += sum(a*(n-b) for a, b in
                           zip(lengths, np.bincount(roles)[roles]))
        for i, names in enumerate((labels, partial), 2):
            for k in range(names.max()+1):
                mask = names == k
                expected[i] += (d*mask).sum(axis=1)*(n-mask.sum(axis=1))
    print("changed", changes, "of", size, "non-singletons")
    for label, obs, exp in zip(["all", "supplied", "allocated", "retain"], observed, expected):
        v = obs/exp
        print("simulation", label, "mean counts", obs.mean(), exp.mean(),
              "quantiles", np.quantile(v, [.025, .5, .975]), ">=1.77", int(sum(v >= 1.77)), trials)


def analyze(sample, records, details):
    reference = {}
    groups = {k: defaultdict(Counter) for k in ("full", "both", "100ms")}
    for (day, name), marks in sorted(records.items()):
        span = max(m.t+m.d for m in marks)-marks[0].t
        if not span:
            print("omit span", name, len(marks))
            continue
        reference[name] = marks, span
        copies, close = disputed(marks)
        counts = measure(marks, span, copies, details, name)
        groups["full"][day].update(counts)
        if sample == "S01" and counts["multirole"]:
            groups.setdefault("multi", defaultdict(Counter))[day].update(counts)
        if sample == "S01":
            clean = [m for m in marks if m.row not in copies]
            groups["both"][day].update(measure(clean, span, {}, False, name))
        separated = [m for m in marks if m.row not in close]
        groups["100ms"][day].update(measure(separated, span, {}, False, name))
        if details:
            print("file", sample, day, name, len(marks), span/S, len(copies), len(close))
    for label, table in groups.items():
        if table:
            describe(sample, label, table)
    if sample == "S01":
        simulate(reference)
        rotate(reference)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    for sample, records in datasets(args.root):
        analyze(sample, records, args.details)
