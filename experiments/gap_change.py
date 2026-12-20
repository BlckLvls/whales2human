"""Replay the T02 conditional forecast. Row numbers include the header."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import mean
from typing import NamedTuple


class Call(NamedTuple):
    row: int
    role: int
    start: float
    duration: float
    first: float
    second: float

    @property
    def change(self):
        return 1000 * (self.second - self.first)


def classify(triple, matches, calls, recs):
    links = [matches[x.row] for x in triple]
    if not any(links):
        return "unmatched"
    if not all(links):
        return "partial"
    if any(len(m) != 1 or len(matches[m[0]]) != 1 for m in links):
        return "ambiguous"
    a, b, c = (calls[m[0]] for m in links)
    if len({recs[x.row] for x in (a, b, c)}) != 1 or not a.start < b.start < c.start:
        return "sequence"
    if not (a.role == c.role > 1 and b.role == 1):
        return "roles"
    if any(abs((y.start-a.start) - (x.start-triple[0].start)) > .05
           for x, y in zip(triple[1:], (b, c))):
        return "timing"
    return "strict"


def score(records, buffer, subset=None):
    counts = Counter()
    groups = defaultdict(list)
    for rec, calls in records.items():
        calls.sort(key=lambda c: c.start)
        starts = Counter(c.start for c in calls)
        for i, b in enumerate(calls):
            if b.role <= 1:
                continue
            if i == 0 or calls[i-1].role != 1:
                counts["no prior 1"] += 1
                continue
            a = calls[i-1]
            if b.start - a.start > 5 or a.start + a.duration >= b.start:
                counts["old or overlapping prior"] += 1
                continue
            if i + 1 == len(calls):
                counts["no follow-up"] += 1
                continue
            c = calls[i+1]
            delay = c.start - (b.start + b.first + b.second)
            if c.role != 1:
                counts["other next"] += 1
            elif any(starts[x.start] > 1 or min(x.first, x.second) <= 0
                     for x in (a, b, c)):
                counts["tie or missing gap"] += 1
            elif delay <= buffer:
                counts["too early"] += 1
            elif delay > 5:
                counts["late"] += 1
            else:
                if subset:
                    triple = (a, b, c)
                    label = classify(triple, matches, calls_by_row, recs)
                    if subset == "strict" and label != "unmatched":
                        print("cross-tag", label, *(x.row for x in triple),
                              [[(j, calls_by_row[j].role) for j in matches[x.row]]
                               for x in triple])
                    if label != subset:
                        counts[label] += 1
                        continue
                    if label == "strict":
                        print("second tag", *(matches[x.row][0] for x in (a, b, c)))
                counts["scored"] += 1
                groups[rec, b.role].append((a, b, c))
    print(len(records), "REC", sum(map(len, records.values())), "calls",
          counts.total(), "other starts", dict(counts))
    errors = []
    print("prior cue target rotated | absolute ms: repeat halfway rotated zero-shrink")
    for triples in groups.values():
        for i, (a, b, c) in enumerate(triples):
            decoy = triples[i-1][1]
            x = a.change
            forecasts = x, (x+b.change)/2, (x+decoy.change)/2, x/2
            errors.append([abs(f-c.change) for f in forecasts])
            print(a.row, b.row, c.row, decoy.row, *map(round3, errors[-1]))
    print("groups", len(groups), "movable", sum(len(g) for g in groups.values()
                                               if len(g) > 1))
    return [mean(col) for col in zip(*errors)]


def round3(x):
    return f"{x:.3f}"


path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != (
        "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"):
    raise ValueError("Expected pinned S01 dialogues")
multi = sys.argv[2:] == ["--multi"]
if sys.argv[2:] and not multi:
    raise SystemExit("Usage: gap_change.py CSV [--multi]")
dates = ("sw106", "sw114", "sw119", "sw078", "sw090") if multi else ("sw061", "sw085")
tags = defaultdict(lambda: defaultdict(list))
calls_by_row = {}
recs = {}
by_length = defaultdict(list)
matches = defaultdict(list)
with path.open(newline="") as source:
    for i, r in enumerate(csv.DictReader(source), 2):
        rec = r["REC"]
        if rec[:5] not in dates:
            continue
        call = Call(i, int(r["Whale"]), float(r["TsTo"]), float(r["Duration"]),
                    float(r["ICI1"]), float(r["ICI2"]))
        tags[rec[:6]][rec].append(call)
        if multi:
            calls_by_row[i], recs[i] = call, rec
            n = int(r["nClicks"])
            gaps = [Decimal(r[f"ICI{k}"]) for k in range(1, n)]
            peers = by_length[rec[:5], n]
            for j, other in peers:
                if recs[j][:6] != rec[:6] and all(
                        abs(x-y) < Decimal(".002") for x, y in zip(gaps, other)):
                    matches[i].append(j)
                    matches[j].append(i)
            peers.append((i, gaps))

days = {}
for date in dates:
    sizes = {tag: sum(map(len, tags[tag].values())) for tag in tags if tag.startswith(date)}
    tag = min(sizes, key=lambda t: (-sizes[t], t))
    days[tag] = tags[tag]
    if multi:
        print("tag sizes", sizes, "selected", tag)

for subset in (("strict", "unmatched") if multi else (None,)):
    for buffer in (0, .2):
        scores = []
        for tag, records in days.items():
            if multi:
                print(tag, buffer, subset)
            else:
                print(tag, buffer)
            result = score(records, buffer, subset)
            if result:
                scores.append(result)
                print("MAE", *map(round3, result))
            else:
                print("no eligible triples")
        if scores:
            print("equal dates", *map(round3, map(mean, zip(*scores))))
        else:
            print("no scorable dates")
