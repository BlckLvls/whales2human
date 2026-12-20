"""T-151. Conditional duration at a marked start, given the local role."""
import argparse
import csv
import hashlib
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate, pairwise
from pathlib import Path

import numpy as np
import xlrd

DEV = "106a 114b 119b 061b 078a 085a 090a".split()
TRANSFER = ["103a", "140", "143"]
S = 10**9
EPS = 2_000_000


def ns(t):
    return round(float(t)*S)


@dataclass
class Call:
    tag: str
    row: int
    role: int
    times: list
    clean: bool
    link: bool = False

    @property
    def t(self):
        return self.times[0]

    @property
    def end(self):
        return self.times[-1]

    @property
    def duration(self):
        return (self.end-self.t)/S

    def opening(self):
        x, y, z = self.times[:3]
        return [(y-x)/S, (z-y)/S]


def read(root):
    recs, credits = defaultdict(list), defaultdict(list)

    def store(day, rec, c, use):
        gaps = [b-a for a, b in pairwise(c.times)]
        c.clean &= bool(gaps) and min(gaps) > 0
        if c.role == 1 and len(gaps) >= 3 and c.clean:
            for other, g in credits[day, len(gaps)]:
                if c.tag != other.tag and max(abs(i-j) for i, j in zip(gaps, g)) <= EPS:
                    c.clean = other.clean = False
            credits[day, len(gaps)].append((c, gaps))
        if use:
            recs[day, rec].append(c)

    days = {tag[:3]: tag for tag in DEV+TRANSFER}
    for manifest in ["inputs.sha256", "paired-opening.sha256"]:
        for line in Path(__file__).with_name(manifest).read_text().splitlines():
            digest, name = line.split()
            sheet = name.startswith("S04/") and name.endswith(".xls")
            if not (sheet or name.endswith("2025.csv")):
                continue
            path = root/name
            if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError(name)
            if sheet:
                book = xlrd.open_workbook(str(path)).sheet_by_index(0)
                tag = path.stem[2:6]
                use = (set(book.col_values(1)[1:]) <= {0, 1}
                       and path.stem != "sw140b_Coda_27")
                if not use:
                    print("exclude", path.stem, book.nrows-1)
                for i in range(1, book.nrows):
                    row = book.row_values(i)
                    times = [ns(t) for t in row[4:] if t != ""]
                    call = Call(tag, i+1, int(row[1] == 1), times, True)
                    store(tag[:3], path.stem, call, use)
                continue
            with path.open(newline="") as stream:
                for i, r in enumerate(csv.DictReader(stream), 2):
                    tag = r["Tag"][2:]
                    if tag[:3] not in days:
                        continue
                    day = days[tag[:3]]
                    role = int(r["Whale"])
                    count = int(float(r["nClicks"]))
                    gaps = [ns(r[f"ICI{k}"]) for k in range(1, min(41, count))]
                    times = list(accumulate(gaps, initial=ns(r["TsTo"])))
                    valid = count <= 41 and r["Focal"] == str(float(role == 1))
                    links = [int(float(r[k]))+2 for k in r if k.endswith("_pair") and r[k]]
                    link = links == [i+1] and r["past_codas"] not in ("", "[]")
                    store(day, r["REC"], Call(tag, i, role, times, valid, link), tag == day)
    return recs


@dataclass
class Case:
    day: str
    rec: str
    a: Call
    b: Call
    history: list
    p: int = 0


def examples(recs):
    cases, pairs = [], []
    counts = defaultdict(Counter)
    for (day, rec), seq in sorted(recs.items()):
        seq.sort(key=lambda c: (c.t, c.row))
        n = counts[day]
        n.update(files=1, rows=len(seq), invalid=sum(not c.clean for c in seq))
        last = {}
        for i, b in enumerate(seq):
            j = last.get(b.role)
            last[b.role] = i
            if i == 0:
                continue
            a = seq[i-1]
            if (a.role == 1) == (b.role == 1):
                n["same_side"] += 1
                continue
            if (day in DEV and a.clean and b.clean and a.link and b.row == a.row+1
                    and len(a.times) >= 3):
                pairs.append(Case(day, rec, a, b, []))
            if b.t-a.t > 5*S:
                n["late"] += 1
            elif j is None or b.t-seq[j].t > 30*S or len(seq[j].times) < 3:
                n["no_prior"] += 1
            elif not all(c.clean for c in seq[j:i+1]):
                n["invalid_window"] += 1
            elif b.t-seq[j].end < ns(.4):
                n["ongoing_prior"] += 1
            elif any(b.t-EPS <= t <= b.t for c in seq if c != b for t in c.times):
                n["collision"] += 1
            else:
                n["before_guard"] += 1
                n["A_end_ge_B1"] += int(a.end >= b.t)
                n["A_end_ge_Bend"] += int(a.end >= b.end)
                if len(a.times) < 3 or b.t-a.times[2] < ns(.1):
                    n["unavailable"] += 1
                    continue
                p = seq[j]
                recent = [c for c in seq[:i] if b.t-c.t <= 30*S]
                done = [c for c in recent if c != a and c.clean and b.t-c.end >= ns(.4)]
                history = [p.duration, *p.opening(), int(b.role == 1), (b.t-p.t)/S,
                           (b.t-a.t)/S, len(recent),
                           np.mean([c.duration for c in done if c.role == b.role]),
                           np.mean([c.duration for c in done])]
                cases.append(Case(day, rec, a, b, history, p.row))
                n["scored"] += 1
    for d in DEV+TRANSFER:
        print(d, dict(counts[d]))
    return cases, pairs


def ridge(train, test, y):
    mu, sd = train.mean(0), train.std(0)
    z = (train-mu)/np.where(sd > 1e-12, sd, 1)
    z[:, sd <= 1e-12] = 0
    beta = np.linalg.solve(z.T@z+np.eye(len(mu)), z.T@(y-y.mean()))
    beta = np.where(sd > 1e-12, beta/np.where(sd > 1e-12, sd, 1), 0)
    return y.mean()+(test-mu)@beta, beta


def nearby(cases, groups, slopes, openings, loss, residual):
    pairs = []
    for group in groups.values():
        pending = list(group)
        while pending:
            i = pending.pop(0)
            a = cases[i]
            for j in pending:
                b = cases[j]
                if b.b.t-a.b.t > 30*S:
                    break
                if a.a.role != b.a.role:
                    continue
                need = max(c.a.times[2]-c.a.t for c in (a, b))
                if min(c.b.t-c.a.t for c in (a, b)) >= need+ns(.1):
                    pairs.extend([(i, j), (j, i)])
                    pending.remove(j)
                    break
    if not pairs:
        print("nearby none")
        return
    i, j = np.array(pairs).T
    delta = ((openings[j]-openings[i])*slopes[i]).sum(1)
    swapped = (residual[i]+delta)**2
    day = Counter(cases[k].day for k in i)
    w = np.array([1/(len(day)*day[cases[k].day]) for k in i])
    print("nearby matched", dict(day), "history actual swapped",
          *np.round(w@np.c_[loss[i, -2:], swapped], 8))
    by_rec = defaultdict(float)
    for k, v in zip(i, w*(swapped-loss[i, -1])):
        by_rec[cases[k].rec] += v
    rng = random.Random(151)
    changes = [sum(v for v in by_rec.values() if rng.randrange(2)) for _ in range(999)]
    print("matched recordings", len(by_rec), "tail", (1+sum(v <= 1e-12 for v in changes))/1000)


def score(cases, days, details, diagnostic=False, omit=False):
    if omit:
        cases = [r for r in cases if r.day != "119b"]
    y = np.array([r.b.duration for r in cases])
    day = np.array([r.day for r in cases])
    role = np.array([r.b.role for r in cases])
    history = np.array([r.history for r in cases])
    full = np.array([[r.a.duration, *r.a.opening()] for r in cases])
    update = np.c_[history, full[:, 1:]]
    pred = np.zeros((len(y), 2 if diagnostic else 5))
    slopes = np.zeros((len(y), 2))
    keep = np.isin(day, days)
    print("diagnostic" if diagnostic else "onset", "n", keep.sum(),
          "end at/after B starts, ends, prefix unavailable",
          sum(r.a.end >= r.b.t for r in cases if r.day in days),
          sum(r.a.end >= r.b.end for r in cases if r.day in days),
          sum(r.b.t-r.a.times[2] < ns(.1) for r in cases if r.day in days))
    for d in days:
        train = np.isin(day, DEV) & (day != d)
        test = day == d
        if not test.any():
            print(d, "no cases")
            continue
        pred[test, 0] = y[train].mean()
        pred[test, 1], _ = ridge(full[train], full[test], y[train])
        if not diagnostic:
            pred[test, 2] = history[test, 0]
            pred[test, 3], _ = ridge(history[train], history[test], y[train])
            pred[test, 4], coef = ridge(update[train], update[test], y[train])
            slopes[test] = coef[-2:]
            print(d, "slopes", *np.round(coef[-2:], 6))
    loss = (y[:, None]-pred)**2
    if details:
        for i in np.flatnonzero(keep):
            r = cases[i]
            print("pair" if diagnostic else "case", r.day, r.rec, r.p, r.a.row, r.b.row,
                  r.b.role, f"{y[i]:.9f}", *(f"{v:.9f}" for v in pred[i]))

    def report(label, mask):
        chunks = [loss[mask & (day == d)] for d in days if (mask & (day == d)).any()]
        if not chunks:
            print(label, "no cases")
            return
        mse = np.mean([g.mean(0) for g in chunks], axis=0)
        print(label, len(chunks), mask.sum(), "MSE", *(f"{v:.8f}" for v in mse),
              "wins ties", (loss[mask, -1] < loss[mask, -2]).sum(),
              (loss[mask, -1] == loss[mask, -2]).sum())

    for d in days:
        report(d, day == d)
    report("equal", keep)
    if diagnostic:
        print("pooled RMSE", *np.sqrt(loss[keep].mean(0)))
        return
    if omit:
        return
    report("wearer", keep & (role == 1))
    report("other", keep & (role != 1))
    report("omit sheet 8", keep & np.array([r.rec != "sw143a_Coda_8" for r in cases]))
    for d in days:
        report("omit "+d, keep & (day != d))
    groups = defaultdict(list)
    for i in np.flatnonzero(keep):
        groups[cases[i].rec, role[i]].append(i)
    nearby(cases, groups, slopes, full[:, 1:], loss, pred[:, -1]-y)
    rng = random.Random(151)
    # Each row gets its held-out fold's slope, rotating only the added pair.
    shifts = np.zeros((999, len(y)))
    movable = 0
    for g in groups.values():
        if len(g) < 2:
            continue
        movable += len(g)
        offsets = np.array([rng.randrange(1, len(g)) for _ in range(999)])
        src = np.array(g)[(np.arange(len(g))-offsets[:, None]) % len(g)]
        shifts[:, g] = ((full[src, 1:]-full[g, 1:])*slopes[g]).sum(2)
    change = shifts*(shifts+2*(pred[:, -1]-y))
    null = np.mean([change[:, day == d].mean(1) for d in days if (day == d).any()], axis=0)
    print("movable", movable, "null minus observed", *np.quantile(null, [.025, .5, .975]),
          "tail", (1+sum(null <= 1e-12))/1000)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--transfer", action="store_true")
    args = parser.parse_args()
    recordings = read(args.root)
    if not args.transfer:
        recordings = {k: v for k, v in recordings.items() if k[0] in DEV}
    main, linked = examples(recordings)
    if not args.transfer:
        score(linked, DEV, args.details, True)
    score(main, TRANSFER if args.transfer else DEV, args.details)
    print("refit excluding 119b")
    score(main, TRANSFER if args.transfer else DEV, False, omit=True)
