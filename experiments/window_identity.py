"""Search fixed-length S07 prefixes without ranking or timing against the file end."""

import argparse
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import sys
import wave

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from window_check import S01_SHA, components, inventory, pcm, rms_peaks, winner
from window_guards import diagnostics

TAGS = set(
    "sw106a sw106b sw114a sw114b sw119a sw119b sw061b sw078a sw078b sw078c sw085a sw090a sw090b".split()
)
RATE = 120000


def ns(x):
    return round(Decimal(x) * 10**9)


def build_bank(source):
    """Only clicks before the anchor from other rows, first three from the anchor."""
    if sha256(source.read_bytes()).hexdigest() != S01_SHA:
        raise ValueError("S01 hash")
    anchor = {}
    context = defaultdict(list)
    with source.open(newline="") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            rec = row["REC"]
            if rec[:6] not in TAGS:
                continue
            marks = [ns(row["TsTo"])]
            for j in range(1, int(row["nClicks"])):
                gap = ns(row[f"ICI{j}"])
                if not 15000000 <= gap <= 600000000:
                    break
                marks.append(marks[-1] + gap)
            anchor[i] = rec, marks[:3]
            context[rec].extend(marks)
    print("Development S01 rows", len(anchor))
    bank = {}
    for i, (rec, marks) in anchor.items():
        t = marks[0]
        rel = [x - t for x in context[rec] if -450000000 <= x - t <= -3000000]
        rel += [x - t for x in marks if x - t <= 450000000]
        kept = []
        for x in sorted(rel):
            if not kept or x - kept[-1] >= 3000000:
                kept.append(x)
        if len(kept) >= 4:
            bank[i] = tuple(kept)
    return bank


def reverse(times):
    """Reverse the gaps on each side separately without moving the anchor."""

    def flip(side):
        if not side:
            return []
        return [side[-1] - v for v in [0] + side[:-1]]

    left = flip(sorted(-v for v in times if v < 0))
    right = flip(sorted(v for v in times if v > 0))
    return tuple(sorted([-v for v in left] + [0] + right))


def projections(bank):
    # All marks are at least 3 ms apart, so the 1 ms gates cannot reuse a peak.
    all_marks = sorted(set(t for v in bank.values() for t in v))
    index = {t: i for i, t in enumerate(all_marks)}
    lookup = {row: tuple(index[t] for t in times) for row, times in bank.items()}
    return np.asarray(all_marks) * 1e-9 + 0.5, lookup


def match(crops, bank):
    marks, lookup = projections(bank)
    by_row, by_clip = defaultdict(set), defaultdict(set)
    partial = 0
    for clip, x in crops.items():
        if len(x) != RATE:
            raise ValueError("Expected exactly one second per clip")
        energy = np.r_[0, np.cumsum(np.diff(x.astype(np.int64)) ** 2)]
        peaks = rms_peaks(energy, RATE)
        a = np.searchsorted(peaks, marks - 0.001 - 1e-12)
        b = np.searchsorted(peaks, marks + 0.001 + 1e-12)
        ok = (a < b).tolist()
        for row, required in lookup.items():
            count = sum(ok[j] for j in required)
            if count == len(required):
                by_row[row].add(clip)
                by_clip[clip].add(row)
            elif count == len(required) - 1:
                partial += 1
    chosen = {}
    for clip, candidates in by_clip.items():
        if len(candidates) == 1:
            row = next(iter(candidates))
            if len(by_row[row]) == 1:
                chosen[clip] = row
    print(
        "  one mark missing",
        partial,
        "candidates",
        sum(map(len, by_clip.values())),
        "clips",
        len(by_clip),
        "ambiguous clips",
        sum(len(v) > 1 for v in by_clip.values()),
        "one-to-one",
        len(chosen),
    )
    return chosen


def retrieve(bank, crops):
    left = match({k: x[:, 0] for k, x in crops.items()}, bank)
    right = match({k: x[:, 1] for k, x in crops.items()}, bank)
    return {k: row for k, row in left.items() if right.get(k) == row}


def durations(source, linked, root, tail):
    with source.open(newline="") as f:
        rows = dict(enumerate(csv.DictReader(f), 2))
    valid = []
    for clip, row in sorted(linked.items()):
        r = rows[row]
        n = int(r["nClicks"])
        gaps = [ns(r[f"ICI{j}"]) for j in range(1, n)]
        if n < 4 or not all(15000000 <= g <= 600000000 for g in gaps):
            print(
                "Unknown suffix",
                clip,
                row,
                "out-of-range gaps (ms)",
                [g / 1e6 for g in gaps if not 15000000 <= g <= 600000000],
            )
            continue
        with wave.open(str(root / "S07" / f"{clip}.wav")) as w:
            frames = w.getnframes()
        observed = sum(gaps)
        header = (frames - RATE) / RATE * 1e9
        valid.append((clip, row, r["REC"], observed, header, tail[clip]))
    true = sum(abs(r[3] - r[4]) <= 1e6 for r in valid)
    wrong = sum(abs(r[3] - q[4]) <= 1e6 for r in valid for q in valid if r != q)
    print(
        "Correct headers within 1 ms",
        true,
        len(valid),
        "wrong",
        wrong,
        len(valid) * (len(valid) - 1),
        "transient hit",
        sum(r[5] for r in valid),
    )
    print("Tag labels in candidate references", dict(Counter(r[2][:6] for r in valid)))
    for clip, row, rec, obs, header, strong in valid:
        tag = rec[:6]
        print(
            f"clip {clip} row {row} {tag} duration {obs * 1e-6:.6f} ms, "
            f"header error {(header - obs) * 1e-6:+.6f} ms, tail hit {int(strong)}"
        )

    return [v[:4] for v in valid]


def combined_cut(bank):
    """Reproduce the second analyst’s stricter interpretation as a sensitivity."""
    shorter = {}
    for row, marks in bank.items():
        keep = [marks[0]]
        for mark in marks[1:]:
            if not 15_000_000 <= mark - keep[-1] <= 600_000_000:
                break
            keep.append(mark)
        if len(keep) >= 4 and 0 in keep:
            shorter[row] = tuple(keep)
    return shorter


def main(args):
    # Deduplication, unlike retrieval, uses entire files. Select by group only.
    fmt = inventory(args.data)
    groups, _ = components({i: pcm(p) for i, p in fmt[RATE, 2]}, RATE)
    representatives = [i for i, g in groups.items() if g == i and g != groups[1301]]
    crops = {}
    for i, p in fmt[RATE, 2]:
        if i in representatives:
            with wave.open(str(p)) as w:
                crops[i] = np.frombuffer(w.readframes(RATE), "<i2").reshape(RATE, 2)
    if len(crops) != len(representatives):
        raise ValueError("Representative list disagrees with WAV formats")
    src = args.data / "S01/sperm-whale-dialogues.csv"
    bank = build_bank(src)
    print("Reference rows", len(bank), "representatives", len(crops))
    print("Real templates")
    linked = retrieve(bank, crops)
    print("Concordant unique", len(linked))
    print("Reversed intervals")
    decoys = retrieve({k: reverse(v) for k, v in bank.items()}, crops)
    print("Concordant reverse", len(decoys))
    stricter = combined_cut(bank)
    print("Also truncate across calls (sensitivity)", len(stricter))
    conservative = retrieve(stricter, crops)
    print("Concordant stricter", len(conservative))
    # Each excerpt used for retrieval was exactly one second.
    # Only now use the full lengths and tail audio for scoring.
    flags = {}
    for i in linked.keys() | decoys.keys() | conservative.keys():
        with wave.open(str(args.data / f"S07/{i}.wav")) as wav:
            signal = np.frombuffer(wav.readframes(wav.getnframes()), "<i2")[::2]
        energy = np.r_[0, np.cumsum(np.diff(signal.astype(np.int64)) ** 2)]
        flags[i] = winner(energy, RATE, len(signal) - RATE // 2) == 0
    print("Real")
    valid = durations(src, linked, args.data, flags)
    print("Reverse")
    durations(src, decoys, args.data, flags)
    diagnostics(args.data, representatives, valid, decoys)
    print("Stricter")
    durations(src, conservative, args.data, flags)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("data", type=Path)
    main(p.parse_args())
