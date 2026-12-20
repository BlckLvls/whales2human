"""Local S07 follow-up. No network requests or exported audio."""

import argparse
import csv
import sys
from collections import Counter, defaultdict
from hashlib import blake2b, sha256
from itertools import accumulate
from math import ceil
from pathlib import Path
import wave

import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.signal import find_peaks

WAV_SHA = "69315b65931c9075e6c6fc0040f745825bfaf19fcbe0377202300ec74f7571ea"
S01_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
SHIFTS = tuple(range(-450, 451, 25))


def inventory(root):
    formats, h = defaultdict(list), sha256()
    for i in range(1, 1502):
        p = root / "S07" / f"{i}.wav"
        h.update(sha256(p.read_bytes()).digest())
        with wave.open(str(p)) as w:
            if w.getsampwidth() != 2 or w.getcomptype() != "NONE":
                raise ValueError(p.name)
            formats[w.getframerate(), w.getnchannels()].append((i, p))
    if h.hexdigest() != WAV_SHA:
        raise ValueError("WhAM WAV content or file order changed")
    return formats


def pcm(p):
    with wave.open(str(p)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, w.getnchannels())


def components(records, rate):
    """Reconstruct exact duplicate links within a single native PCM format."""
    radius, need = ceil(rate / 1000), ceil(0.05 * rate)
    # The digest only proposes candidate offsets. Always compare exact frames.
    seeds, pairs = {}, {}
    for i, x in records.items():
        mag = np.abs(x[:, 0].astype(np.int32))
        left = maximum_filter1d(mag, radius, origin=(radius - 1) // 2)
        right = maximum_filter1d(mag[::-1], radius, origin=(radius - 1) // 2)[::-1]
        peaks = np.flatnonzero((mag[1:-1] > left[:-2]) & (mag[1:-1] > right[2:])) + 1
        for k in peaks[(peaks >= radius) & (peaks + radius < len(x))]:
            block = x[k - radius : k + radius + 1]
            key = blake2b(block, digest_size=12).digest()
            if key in seeds:
                for j, a in seeds[key]:
                    if i == j or (j, i) in pairs:
                        continue
                    y = records[j]
                    # Find the exact run enclosing the proposed seed, in both channels.
                    low, high = max(-a, -k), min(len(x) - k, len(y) - a)
                    if high - low < need:
                        continue
                    same = np.all(x[k + low : k + high] == y[a + low : a + high], axis=1)
                    if not same[-low]:
                        continue
                    before = np.flatnonzero(~same[:-low])
                    after = np.flatnonzero(~same[-low:])
                    start = low + before[-1] + 1 if len(before) else low
                    end = after[0] if len(after) else high
                    if end - start >= need and len(np.unique(x[k + start : k + end, 0])) >= 16:
                        pairs[j, i] = (int(a + start), int(k + start), int(end - start))
                seeds[key].append((i, int(k)))
            else:
                seeds[key] = [(i, int(k))]
    groups = {i: i for i in records}
    for i, j in pairs:
        a, b = sorted((groups[i], groups[j]))
        if a != b:
            for k in groups:
                if groups[k] == b:
                    groups[k] = a
    return groups, pairs


def winner(energy, rate, center):
    # Centers and bounds stay integer until rounding to avoid drifting half-samples.
    left = [center + round(rate * (s - 2) / 1000) for s in SHIFTS]
    right = [center + round(rate * (s + 2) / 1000) for s in SHIFTS]
    if min(left) < 0 or max(right) >= len(energy):
        return "abstain"
    rms = np.sqrt((energy[right] - energy[left]) / np.subtract(right, left))
    peak, typical = np.max(rms), np.median(rms)
    if typical <= 0 or peak < typical * 4 or np.sum(rms == peak) != 1:
        return "none"
    return SHIFTS[int(np.argmax(rms))]


def rms_peaks(energy, rate):
    width = round(0.00025 * rate)
    rms = np.sqrt((energy[width:] - energy[:-width]) / width)
    floor = np.median(rms)
    if floor <= 0:
        return np.array([])
    indices = find_peaks(rms, height=6 * floor, distance=ceil(0.003 * rate))[0]
    return (indices + width // 2) / rate


def locate(peaks, times):
    """Test all possible alignment offsets, no use of the expected clip margins."""
    if len(peaks) < len(times):
        return None
    # A feasible set of peak-minus-mark offsets spans at most 4 ms.
    eps = 0.004 + 1e-10
    starts = peaks[peaks <= peaks[-1] - times[-1] + eps]
    if not len(starts):
        return None
    # Filter cheaply before requiring distinct peaks and a common offset.
    for t in times[1:]:
        j = np.searchsorted(peaks, starts + t - eps)
        starts = starts[(j < len(peaks)) & (peaks[np.minimum(j, len(peaks) - 1)] <= starts + t + eps)]
        if not len(starts):
            return None
    for anchor in starts:
        low = anchor - eps
        # At least one offset equals the left edge of the tightest interval.
        candidates = {anchor}
        for t in times[1:]:
            for p in peaks[np.searchsorted(peaks, low + t) : np.searchsorted(peaks, anchor + t + eps)]:
                if p - t <= anchor:
                    candidates.add(p - t)
        for offset in sorted(candidates):
            chosen = []
            for t in times:
                index = int(np.searchsorted(peaks, offset + t - 1e-11))
                if chosen:
                    index = max(index, chosen[-1] + 1)
                if index >= len(peaks) or peaks[index] > offset + t + eps:
                    break
                chosen.append(index)
            if len(chosen) == len(times):
                return peaks[chosen]
    return None


def targets(path):
    if sha256(path.read_bytes()).hexdigest() != S01_SHA:
        raise ValueError("Expected S01")
    with path.open(encoding="utf-8-sig", newline="") as f:
        source = dict(enumerate(csv.DictReader(f), 2))
    patterns = {}
    for row in (1784, 1917):
        trains = []
        for i in (row, row + 1):
            r = source[i]
            start = float(r["TsTo"]) - float(source[row]["TsTo"])
            trains.append(
                np.array(list(accumulate([float(r[f"ICI{k}"]) for k in range(1, 5)], initial=start)))
            )
        for lag in (0, -150, -100, -50, 50, 100, 150):
            t = np.sort(np.r_[trains[0], trains[1] + lag / 1000])
            patterns[row, lag] = t - t[0]
        patterns[row, "rev"] = patterns[row, 0][-1] - patterns[row, 0][::-1]
    return patterns


def injected(patterns):
    r = np.random.default_rng(1839)
    for rate in (44100, 48000, 96000, 120000):
        for row in (1784, 1917):
            x = r.normal(0, 1, rate * 2)
            idx = np.rint((patterns[row, 0] + 0.201) * rate).astype(int)
            x[idx] += 2000
            energy = np.r_[0, np.cumsum(np.diff(x) ** 2)]
            times = locate(rms_peaks(energy, rate), patterns[row, 0])
            if times is None or np.max(np.abs(times - idx / rate)) > 0.002:
                raise ValueError("Failed artificial timing check")


def describe(label, values, key):
    choices = [item[key] for item in values if item[key] != "abstain"]
    if choices:
        hits = choices.count(0)
        other = sum(c not in ("none", 0) for c in choices)
        diff = 100 * (hits - other / 36) / len(choices)
        print(
            f"{label:19} {key:6} {hits:4}/{len(choices):4} vs {other:4}/{36 * len(choices):5}"
            f" displaced, excess {diff:+7.2f} pp, missing {len(values) - len(choices)}"
        )


def main(args):
    formats = inventory(args.data)
    targets_by_case = targets(args.data / "S01" / "sperm-whale-dialogues.csv")
    injected(targets_by_case)
    print("WAV manifest checked and eight injections recovered")
    rows, matches, edges = [], [], {}
    for (rate, channels), entries in sorted(formats.items()):
        records = {i: pcm(p) for i, p in entries}
        groups, pairs = components(records, rate)
        edges.update(pairs)
        sizes = Counter(groups.values())
        print(
            rate,
            channels,
            "files",
            len(entries),
            "pairs",
            len(pairs),
            "groups",
            len(sizes),
            "singletons",
            list(sizes.values()).count(1),
            flush=True,
        )
        for i, x in records.items():
            for col in range(channels):
                energy = np.r_[0, np.cumsum(np.diff(x[:, col].astype(np.int64)) ** 2)]
                start = winner(energy, rate, rate // 2)
                end = winner(energy, rate, len(x) - rate // 2)
                early = winner(energy, rate, len(x) - round(0.510 * rate))
                both = "abstain" if "abstain" in (start, end) else start if start == end else "none"
                rows.append(
                    dict(
                        clip=i,
                        channel=col + 1,
                        rate=rate,
                        channels=channels,
                        group=groups[i],
                        size=sizes[groups[i]],
                        start=start,
                        end=end,
                        both=both,
                        early=early,
                    )
                )
                peaks = rms_peaks(energy, rate)
                for (row, shift), marks in targets_by_case.items():
                    found = locate(peaks, marks)
                    if found is not None:
                        matches.append((i, col + 1, groups[i], row, shift, round(found[0], 6)))
    ignore = next(r["group"] for r in rows if r["clip"] == 1301)
    print("Pairs", len(edges), "excluded component", ignore)
    for channel in (1, 2):
        all_rows = [r for r in rows if r["channel"] == channel and r["group"] != ignore]
        unique = [r for r in all_rows if r["clip"] == r["group"]]
        primary = [r for r in unique if r["rate"] != 120000]
        print("Channel", channel)
        for label, sub in (
            ("primary", primary),
            ("all primary files", [r for r in all_rows if r["rate"] != 120000]),
            ("primary singletons", [r for r in primary if r["size"] == 1]),
            ("120kHz", [r for r in unique if r["rate"] == 120000]),
            ("all formats", unique),
        ):
            for key in ("end", "start", "both", "early"):
                describe(label, sub, key)
        for fmt in sorted(formats):
            if fmt[0] != 120000:
                describe(f"only {fmt}", [r for r in primary if (r["rate"], r["channels"]) == fmt], "end")
                describe(f"drop {fmt}", [r for r in primary if (r["rate"], r["channels"]) != fmt], "end")
    print("W03 hits including decoys:", len(matches))
    for m in matches:
        print("W03", *m)
    if args.cases:
        print("file1,file2,start1,start2,frames")
        for (a, b), offsets in sorted(edges.items()):
            print(a, b, *offsets, sep=",")
        writer = csv.DictWriter(sys.stdout, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(sorted(rows, key=lambda r: (r["clip"], r["channel"])))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--cases", action="store_true")
    main(parser.parse_args())
