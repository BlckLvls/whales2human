"""Three-tag depth forecast. Row numbers count the CSV header as one."""
import csv
import hashlib
import sys
from bisect import bisect_right
from collections import Counter
from pathlib import Path
from statistics import mean
from typing import NamedTuple

START = dict(a=13*3600+5*60+47, b=14*3600+43*60+15, c=16*3600+57*60+12)
HASH = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError("Expected original Isojunno CSV")
    tags = {k: {} for k in START}
    with path.open(newline="") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            tag = row["tagid"]
            if tag not in {"sw05_199"+k for k in START}:
                continue
            k = tag[-1]
            t = START[k] + round(float(row["sfromtot"]))
            assert t not in tags[k] and row["buzz"] in ("0", "1")
            tags[k][t] = i, float(row["depth"]), int(row["buzz"])
    return tags


class Case(NamedTuple):
    tag: str
    hour: int
    rows: tuple
    positive: int
    prior: bool
    contrast: float
    errors: tuple

    @property
    def gain(self):
        return self.errors[1] - self.errors[2]


def cases(tags, shift):
    times = {k: sorted(data) for k, data in tags.items()}
    for k, b in tags.items():
        counts = Counter()
        for t in times[k]:
            row, depth, _ = b[t]
            if depth < 50:
                counts["shallow"] += 1
                continue
            if t-120 not in b or t-60 not in b:
                counts["no past"] += 1
                continue
            if t+120 not in b or t+60 not in b:
                counts["no future"] += 1
                continue
            donors = []
            for j in sorted(set(tags)-{k}):
                # Donor end plus clock shift must lie in (t-120, t-60].
                idx = bisect_right(times[j], t-120-shift)-1
                if idx < 0:
                    break
                s = times[j][idx]
                if s+60 not in tags[j] or s+60+shift <= t-120:
                    break
                loc, start, buzz = tags[j][s]
                donors.append((loc, (start+tags[j][s+60][1])/2, buzz))
            if len(donors) < 2:
                counts["no overlap"] += 1
                continue
            if donors[0][2] == donors[1][2]:
                counts["both" if donors[0][2] else "neither"] += 1
                continue
            positive = donors[1][2]
            delta = depth-b[t-120][1]
            base = max(0, depth+delta/2)
            predictions = [min(base+10, max(base-10, z)) for _, z, _ in donors]
            contrast = abs(predictions[1]-predictions[0])
            forecasts = (base, mean(predictions), predictions[positive], predictions[1-positive])
            errors = tuple(abs(f-b[t+120][1]) for f in forecasts)
            prior = delta*(donors[positive][1]-depth) > 0
            counts["informative" if contrast >= 10 else "low contrast"] += 1
            yield Case(k, t//3600, (row, *(d[0] for d in donors), b[t+120][0]),
                       positive, prior, contrast, errors)
        print(k, shift, len(b), dict(counts))


def summary(label, rows):
    if not rows:
        print(label, "empty")
        return
    # Every donor label visits each case once over a full set of rotations.
    null = 0
    for k in START:
        group = [r for r in rows if r.tag == k]
        n = len(group)
        for offset in range(n):
            null += sum(r.errors[2 if r.positive == group[i-offset].positive else 3]
                        for i, r in enumerate(group))/n
    maes = [mean(col) for col in zip(*(r.errors for r in rows))]
    print(label, len(rows), *(round(x, 4) for x in (*maes, null/len(rows), maes[1]-maes[2])))


def main(path):
    tags = load(path)
    clock = {loc: t for data in tags.values() for t, (loc, _, _) in data.items()}
    layers = {loc: (z+data[t+60][1])/2 for data in tags.values()
              for t, (loc, z, _) in data.items() if t+60 in data}
    print("MAE columns: B shared cue swap rotation gain")
    for shift in (0, -60, 60):
        rows = list(cases(tags, shift))
        info = [r for r in rows if r.contrast >= 10]
        summary(f"all {shift}", rows)
        summary(f"primary {shift}", info)
        summary(f"no prior {shift}", [r for r in info if not r.prior])
        for k in START:
            summary(f"tag {k} {shift}", [r for r in info if r.tag == k])
        if not shift and info:
            # Post hoc: keep earliest non-overlapping targets per wearer and
            # use a positive donor bin at most once across all recipients.
            kept, used, until = [], set(), {}
            for r in sorted(info, key=lambda r: (clock[r.rows[0]], r.tag)):
                t = clock[r.rows[0]]
                source = r.rows[1+r.positive]
                if t >= until.get(r.tag, 0) and source not in used:
                    kept.append(r)
                    used.add(source)
                    until[r.tag] = t+120
            summary("disjoint targets", kept)
            # Post hoc: neither alternative is near the surface.
            summary("both layers deep", [r for r in info
                                         if min(layers[i] for i in r.rows[1:3]) >= 50])
            print("positive bins", len({r.rows[1+r.positive] for r in info}),
                  "wins", sum(r.gain > 0 for r in info))
            for k in START:
                summary("without "+k, [r for r in info if r.tag != k])
            for hour in sorted({r.hour for r in info}):
                summary(f"omit {hour}", [r for r in info if r.hour != hour])
            print("worst", min(info, key=lambda r: r.gain))
        print("case columns: shift B hour B-row donor-rows target-row positive-index prior contrast B shared cue swap")
        for r in rows:
            print("case", shift, r.tag, r.hour, *r.rows, r.positive, int(r.prior),
                  r.contrast, *r.errors)


if __name__ == "__main__":
    if sys.argv[2:] not in ([], ["--minus-two-hours"]):
        sys.exit("Expected CSV [--minus-two-hours]")
    if sys.argv[2:]:
        for tag in START:
            START[tag] -= 7200
    main(Path(sys.argv[1]))
