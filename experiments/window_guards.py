"""Post-score sensitivity checks on fixed links. See window-guard-plan.md."""

from collections import defaultdict
from fractions import Fraction as F
from statistics import mean
import wave


def diagnostics(root, representatives, cases, reversed_links):
    lengths = {}
    for clip in representatives:
        with wave.open(str(root / f"S07/{clip}.wav")) as w:
            lengths[clip] = F(w.getnframes(), w.getframerate()) - 1

    groups, records = defaultdict(list), defaultdict(list)
    print("clip,row,error_in_samples,other_matches_1ms,nearest_clip,nearest_error_ms,hidden,decoy")
    for clip, row, rec, ns in cases:
        duration = F(ns, 10**9)
        delta = (lengths[clip] - duration) * 120000
        hit = abs(delta) <= 120
        hidden = duration > F(1, 2) and lengths[clip] > F(1, 2)
        alternatives = sorted((abs(t - duration), i) for i, t in lengths.items() if i != clip)
        print(
            clip,
            row,
            round(float(delta), 5),
            sum(v <= F(1, 1000) for v, _ in alternatives),
            alternatives[0][1],
            round(float(alternatives[0][0]) * 1000, 4),
            int(hidden),
            int(clip in reversed_links),
            sep=",",
        )
        groups["all"].append(hit)
        groups["one frame"].append(abs(delta) <= 1)
        if hidden:
            groups["both ends hidden"].append(hit)
        if clip not in reversed_links:
            groups["no reverse link"].append(hit)
            if hidden:
                groups["both guards"].append(hit)
        records[rec].append(hit)

    for name, values in groups.items():
        print(name, sum(values), len(values))
    for rec, values in records.items():
        print(rec, sum(values), len(values))
    if cases:
        print("Equal recording-label mean", mean(mean(g) for g in records.values()))
        hits, n = sum(groups["all"]), len(groups["all"])
        print("Remove one hit", hits - 1, n - 1, "recode one hit", hits - 1, n)
