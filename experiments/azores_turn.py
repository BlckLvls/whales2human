"""T-117. Next annotated role in the Azores and Dominica."""
import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from itertools import accumulate
from pathlib import Path

import numpy as np
import xlrd

DEV = dict(zip("106a 114b 119b 061b 078a 085a 090b".split(),
               "20140416 20140424 20140429 20150302 20150319 20150326 20150331".split()))
AZ = "20200812"
S = 10**9
EXTRA = "dswp-2014-2016-retagged-maor-2025.csv"
HASH = {f: sha for sha, f in (line.split() for line in
        Path(__file__).with_name("inputs.sha256").read_text().splitlines())}
HASH[EXTRA] = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
HASH["Aco_audit_case1.csv"] = "a789cfa62a7ca101963c3c02cf921f7b9e97d1951d75edc6a9f46e43bebcb604"
HASH["Case1.mp4"] = "40f144b4f7da39f598ef6a159decb25a2cfa43acbcbb81321390e98c5146f9f8"


def checked(root, path):
    with (root/path).open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != HASH[path]:
            raise ValueError(f"Check release of {path}")
    return root/path


@dataclass
class Call:
    day: str
    rec: str
    row: int
    b: int
    t: int
    end: int
    plural: bool = False
    blocked: bool = False


def sec(mmss):
    m, s = map(int, mmss.split(":"))
    return (60*m+s)*S


def azores(root):
    calls = []
    with checked(root, "Aco_audit_case1.csv").open(newline="") as stream:
        for i, row in enumerate(csv.reader(stream)):
            if not i or not row[2].startswith("CODA"):
                continue
            start, end, code = row[:3]
            kind, role = code.strip().split(maxsplit=1)
            calls.append(Call(AZ, "Case1", i+1, int(role == "f"), sec(start), sec(end),
                              kind == "CODAS", role not in ("f", "nf")))
    return calls


def ns(t):
    return round(float(t)*S)


def tagged(root):
    data = defaultdict(list)
    peers = defaultdict(list)
    for path in ["S01/sperm-whale-dialogues.csv", EXTRA]:
        with checked(root, path).open(newline="") as stream:
            for j, r in enumerate(csv.DictReader(stream), 2):
                tag = r["REC"][2:6]
                if path == EXTRA:
                    if r["Tag"] != "sw103a":
                        continue
                    day, b = "20160412", int(float(r["Focal"]))
                else:
                    day = next((v for k, v in DEV.items() if tag[:3] == k[:3]), None)
                    if day is None:
                        continue
                    b = int(r["Whale"] == "1")
                gaps = [ns(r[f"ICI{k}"]) for k in range(1, int(float(r["nClicks"])))]
                ts = list(accumulate(gaps, initial=ns(r["TsTo"])))
                c = Call(day, r["REC"], j, b, ts[0], ts[-1])
                if path != EXTRA and b and len(gaps) >= 3:
                    group = peers[day, len(gaps)]
                    for other, prev in group:
                        if tag != other.rec[2:6] and max(abs(x-y) for x, y in zip(gaps, prev)) <= 2_000_000:
                            c.blocked = other.blocked = True
                    group.append((c, gaps))
                if tag in DEV or path == EXTRA:
                    data[day, c.rec].append((c, ts))
    for path in sorted(HASH):
        if not path.startswith("S04/") or not path.endswith(".xls"):
            continue
        file = checked(root, path)
        sheet = xlrd.open_workbook(str(file)).sheet_by_index(0)
        if (file.stem in ("sw140b_Coda_27", "sw143a_Coda_8")
                or not set(sheet.col_values(1)[1:]) <= {0, 1}):
            print("omit", file.stem, sheet.nrows-1)
            continue
        day = "20180523" if file.stem.startswith("sw143") else "20180520"
        for i in range(1, sheet.nrows):
            row = sheet.row_values(i)
            ts = [ns(x) for x in row[4:] if x != ""]
            data[day, file.stem].append((Call(day, file.stem, i+1, int(row[1]),
                                             ts[0], ts[-1]), ts))
    for key in sorted(data):
        calls = data[key]
        marks = sorted((t, c.row) for c, ts in calls for t in ts)
        for c, _ in calls:
            i = bisect_left(marks, (c.t-2_000_000,))
            j = bisect_right(marks, (c.t+2_000_000, float("inf")))
            if any(k != c.row for _, k in marks[i:j]):
                c.blocked = True
        yield [c for c, _ in calls]


def windows(records):
    calls, cases, groups = [], [], []
    counts = defaultdict(Counter)
    for seq in records:
        seq.sort(key=lambda c: (c.t, c.row))
        n = counts[seq[0].day]
        n.update(records=1, onsets=len(seq))
        times = Counter(c.t for c in seq)
        indices, prior = [], []
        for j, c in enumerate(seq):
            i = len(calls)
            calls.append(c)
            if times[c.t] > 1:
                c.blocked = True
            if c.blocked:
                n["blocked"] += 1
                prior.clear()
                continue
            indices.append(i)
            prior = [k for k in prior if c.t-calls[k].t <= 60*S][-4:]
            if not prior:
                n["no_history"] += 1
            elif j+1 == len(seq):
                n["no_next"] += 1
            elif seq[j+1].blocked or times[seq[j+1].t] > 1:
                n["next_blocked"] += 1
            elif not 2*S <= seq[j+1].t-c.t <= 30*S:
                n["outside"] += 1
            else:
                cases.append((i, prior))
                n["scored"] += 1
            prior = prior + [i]
        groups.append(indices)
    for d, n in sorted(counts.items()):
        print(d, dict(n))
    return calls, cases, groups


def evaluate(records, details, diagnostic=False):
    calls, cases, groups = windows(records)
    idx = np.array([i for i, _ in cases], int)
    if not cases:
        print("No eligible cases")
        return
    dates = np.array([calls[i].day for i in idx])
    roles = np.array([c.b for c in calls])
    hist = np.array([v + [-1]*(4-len(v)) for _, v in cases])
    size = (hist >= 0).sum(axis=1)

    def loss(b):
        count = (b[hist]*(hist >= 0)).sum(axis=1)
        p = (1+count)/(2+size)
        odds = np.where(b[idx] == 1, 2/3, 1.5)
        predictions = np.column_stack((p, p*odds/(1-p+p*odds),
                                       p/(p+(1-p)*odds), (1+count+b[idx])/(3+size)))
        return predictions, (predictions-b[idx+1, None])**2

    prob, errors = loss(roles)
    used = set()
    disjoint = []
    for z, (i, history) in enumerate(cases):
        c, nxt = calls[i:i+2]
        keep = i not in used
        disjoint.append(keep)
        if keep:
            used.update([i, i+1])
        if details:
            print("case", c.day, c.rec, c.row, nxt.row, (nxt.t-c.t)/S, c.b, nxt.b,
                  ",".join(str(calls[k].row) for k in history),
                  *(f"{v:.7f}" for v in prob[z]), f"{errors[z,0]-errors[z,1]:+.7f}")

    def weights(mask):
        n = Counter(dates[mask])
        return np.array([1/(len(n)*n[d]) if ok else 0 for d, ok in zip(dates, mask)])

    def describe(label, mask):
        w = weights(mask)
        if not w.sum():
            print(label, "no cases")
            return
        before, after = roles[idx[mask]], roles[idx[mask]+1]
        print(label, len(before), "AB BA",
              *(f"{(after[before == x] != x).sum()}/{(before == x).sum()}" for x in (0, 1)),
              "losses", *(f"{v:.7f}" for v in w @ errors),
              "gain", f"{w @ (errors[:,0]-errors[:,1]):+.7f}")

    for d in np.unique(dates):
        describe(d, dates == d)
    all_rows = np.ones(len(cases), bool)
    describe("total", all_rows)
    if diagnostic:
        return
    describe("disjoint", np.array(disjoint))
    describe("lag>=3", np.array([calls[i+1].t-calls[i].t >= 3*S for i in idx]))
    describe("past end", np.array([calls[i].end < calls[i+1].t for i in idx]))
    if AZ in dates:
        describe("singular", np.array([not (calls[i].plural or calls[i+1].plural) for i in idx]))
        describe("short blocks", np.array([all(c.end-c.t <= S for c in calls[i:i+2])
                                            for i in idx]))
    else:
        for d in np.unique(dates):
            print("omit", d, f"{weights(dates != d) @ (errors[:,0]-errors[:,1]):+.7f}")
    w = weights(all_rows)
    gain = w @ (errors[:,0]-errors[:,1])
    rng = np.random.default_rng(117)
    null = []
    for _ in range(999):
        shuffled = roles.copy()
        for v in groups:
            if len(v) > 1:
                shuffled[v] = rng.permutation(roles[v])
        _, changed = loss(shuffled)
        null.append(w @ (changed[:,0]-changed[:,1]))
    print("shuffle mean", np.mean(null), "tail", (1+sum(x >= gain-1e-12 for x in null))/1000)

    if AZ in dates:
        by_minute = defaultdict(list)
        for i in groups[0]:
            by_minute[calls[i].t//(60*S)].append(i)
        observed = w @ (errors[:, 0]-errors[:, 2])
        gains = []
        for _ in range(999):
            shuffled = roles.copy()
            for v in by_minute.values():
                shuffled[v] = rng.permutation(roles[v])
            _, e = loss(shuffled)
            gains.append(w @ (e[:, 0]-e[:, 2]))
        print("post hoc persistence", observed, "within minute", np.mean(gains), "tail",
              (1+sum(v >= observed-1e-12 for v in gains))/1000)


def audio(root, calls):
    """Check level rank on the published soundtrack. No clips saved."""
    import av
    from scipy.signal import butter, sosfilt

    with av.open(str(checked(root, "Case1.mp4"))) as file:
        stream = file.streams.audio[0]
        fs = stream.codec_context.sample_rate
        sos = butter(4, [2000, 15000], btype="bandpass", fs=fs, output="sos")
        state = np.zeros((len(sos), 2))
        peaks = defaultdict(float)
        samples = skipped = 0
        for frame in file.decode(stream):
            assert frame.format.is_planar and frame.sample_rate == fs
            # AAC timestamps advance by one extra sample every 500 frames.
            # Bin on presentation time and filter the actual decoded signal.
            assert frame.time_base*fs == 1 and frame.pts-samples in (0, 1)
            skipped += frame.pts-samples
            samples = frame.pts
            data, state = sosfilt(sos, frame.to_ndarray()[0], zi=state)
            i = 0
            while i < len(data):
                at = samples//fs
                n = min(len(data)-i, fs-samples % fs)
                peaks[at] = max(peaks[at], float(np.max(np.abs(data[i:i+n]))))
                i += n
                samples += n
    print("sample rate", fs, "seconds", samples/fs, "unfilled ticks", skipped)
    for shift in (0, -1, 1):
        scores = defaultdict(list)
        for c in calls:
            k = c.t//S+shift
            if (c.blocked or c.plural or k < 0 or k >= samples//fs
                    or any(v is not c and v.t <= k*S <= v.end for v in calls)):
                continue
            scores[c.b].append(peaks[k])
        a, b = scores[0], scores[1]
        print("level", shift, "nf", len(a), "f", len(b), "P(f>nf)",
              np.mean([int(y > x)+.5*(y == x) for x in a for y in b]) if a and b else "NA")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--audio", action="store_true")
    args = parser.parse_args()
    evaluate(tagged(args.root), args.details)
    clip = azores(args.root)
    evaluate([clip], args.details)
    for label, barrier in [("block plural", lambda c: c.plural),
                           ("block focal run", lambda c: 14 <= c.row <= 29)]:
        print("post hoc", label)
        evaluate([[replace(c, blocked=c.blocked or barrier(c)) for c in clip]],
                 False, diagnostic=True)
    if args.audio:
        audio(args.root, clip)
