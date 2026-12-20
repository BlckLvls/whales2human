"""Independent reconstruction for masked-plan.md. Run from the repository root."""
import argparse
import csv
import hashlib
import json
import math
from collections import defaultdict
from itertools import accumulate, pairwise
from pathlib import Path
from typing import NamedTuple

import numpy as np

DEV = 'sw106a sw114b sw119a sw061b sw078a sw085a sw090a'.split()
TEST = ['sw103a', 'sw140b', 'sw143a']
ASSAYAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DISPUTED = {'S01:2100', 'S01:2152'}


class Mark(NamedTuple):
    key: str
    t: int
    who: int
    gaps: tuple
    ok: bool


def us(x):
    return round(float(x) * 10**6)


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        yield from enumerate(csv.DictReader(f), 2)


def near(a, b, n, tol):
    return min(len(a), len(b)) >= n and all(abs(x-y) <= tol for x, y in zip(a[:n], b[:n]))


def conflicts(mark, others):
    for rival in others:
        if not ((rival.who == mark.who == 1) or rival.key in DISPUTED):
            continue
        a, b = mark.gaps, rival.gaps
        if near(a, b, 3, 1000) or (len(a) == len(b) >= 3 and near(a, b, len(a), 2000)):
            return True
    return False


def recordings(root, manifest, transfer):
    pins = {k: v for v, k in map(str.split, manifest.read_text().splitlines())}
    pins['Assayag/roles.csv'] = ASSAYAG

    def checked(name):
        file = root / name
        if hashlib.sha256(file.read_bytes()).hexdigest() != pins[name]:
            raise ValueError(name)
        return file

    def gaps(r, count):
        return tuple(us(r[f'ICI{j}']) for j in range(1, count))

    # Role checks on S01 look only at the first two intervals of the second table.
    source = defaultdict(list)
    labels = defaultdict(list)
    for i, r in rows(checked('Assayag/roles.csv')):
        tag = r['Tag']
        if tag not in DEV and not (transfer and tag == TEST[0]):
            continue
        w, t = int(r['Whale']), us(r['TsTo'])
        ok = w > 0 and float(r['Focal']) == int(w == 1)
        if tag in DEV:
            labels[tag].append((t, gaps(r, min(3, int(r['nClicks']))), w, ok))
        else:
            g = gaps(r, int(r['nClicks']))
            source[tag, r['REC']].append(Mark(f'{tag}:{i}', t, w, g, ok))

    for i, r in rows(checked('S01/sperm-whale-dialogues.csv')):
        tag = r['REC'][:6]
        if not any(d[:5] == tag[:5] for d in DEV):
            continue
        w, t, g = int(r['Whale']), us(r['TsTo']), gaps(r, int(r['nClicks']))
        hits = [(a, good) for s, h, a, good in labels[tag]
                if abs(t-s) <= 1000 and near(g, h, 2, 1000)]
        source[tag, r['REC']].append(Mark(f'S01:{i}', t, w, g, hits == [(w, True)]))

    if transfer:
        import xlrd
        for name in pins:
            if not name.startswith('S04/'):
                continue
            path = checked(name)
            sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
            if path.stem in ('sw140b_Coda_27', 'sw143a_Coda_8'):
                continue
            if not any(x in (0, 1) for x in sheet.col_values(1)[1:]):
                continue
            for j in range(1, sheet.nrows):
                v = sheet.row_values(j)
                times = [us(s) for s in v[4:] if s != '']
                assert len(times) == int(v[0])
                role = {0: 2, 1: 1}.get(v[1], 0)
                g = tuple(b-a for a, b in pairwise(times))
                source[path.stem[:6], path.stem].append(
                    Mark(f'{path.stem}:{j+1}', times[0], role, g, role > 0))
        for i, r in rows(checked('S05/Haifa_annotations.csv')):
            intervals = list(gaps(r, 40))
            while intervals and intervals[-1] == 0:
                intervals.pop()
            source['birth', r['Recording']].append(
                Mark(f'S05:{i}', us(r['TfS']), int(r['SegmentWhale']), tuple(intervals), True))

    for (tag, rec), group in sorted(source.items()):
        if tag not in DEV + TEST + ['birth']:
            continue
        others = [x for (t, _), seq in source.items()
                  if t != tag and t[:5] == tag[:5] for x in seq]
        seq = []
        for p in sorted(group, key=lambda q: q.t):
            good = (p.ok and min(p.gaps, default=0) > 0 and p.key not in DISPUTED
                    and not conflicts(p, others))
            seq.append(p._replace(ok=good))
        yield tag, rec, seq


def resample(curve, steps):
    """Interpolate by integer subdivision of each gap."""
    size = len(curve) - 1
    for i in range(1, steps):
        j, rem = divmod(i*size, steps)
        yield (curve[j]*(steps-rem) + curve[j+1]*rem) / steps


def encode(gaps):
    ts = list(accumulate(gaps, initial=0))
    return [math.log(len(gaps)), math.log(ts[-1]/1e6),
            *(x / ts[-1] for x in resample(ts, 20))]


def decode(out):
    steps = min(39, max(1, round(math.exp(out[0]))))
    span = min(10, max(.02, math.exp(out[1])))
    time = [0]
    for j, z in enumerate(sorted(out[2:]), 1):
        time.append(span*(.99*min(1, max(0, z)) + .01*j/20))
    time.append(span)
    return [*resample(time, steps), span]


def loss(predicted, observed, scale=.1):
    """Best savings over deleting and reinserting every click after the first."""
    best = [0.]*(len(observed) + 1)
    for p in predicted:
        saved = [0.]
        for j, o in enumerate(observed):
            saved.append(max(best[j]+2.-abs(p-o)/scale, best[j+1], saved[j]))
        best = saved
    return float(1. - best[-1]/(len(observed) + len(predicted)))


def features(t, left, right, a, b, nl, nr):
    # No masked target is passed to this function except its onset.
    flank = [left, right, a, b]
    clocks = [math.log1p(abs(t-q.t)/1e6) for q in flank]
    return [*clocks, nl, nr, *(u for q in flank for u in encode(q.gaps))]


def extract(args):
    for tag, rec, seq in recordings(args.root, args.manifest, args.transfer):
        slots = defaultdict(list)
        for i, mark in enumerate(seq):
            if tag == 'birth' or mark.who == 1:
                slots[mark.who].append(i)
        for indices in slots.values():
            for l, m, r in zip(indices, indices[1:], indices[2:]):
                if min(m-l, r-m) < 2:
                    continue
                if max(seq[m].t-seq[l].t, seq[r].t-seq[m].t) > 30_000_000:
                    continue
                window = seq[l:r+1]
                if not all(q.ok for q in window) or any(
                        b.t-a.t <= 2000 for a, b in pairwise(window)):
                    continue
                x = features(seq[m].t, seq[l], seq[r], seq[m-1], seq[m+1], m-l-1, r-m-1)
                y = encode(seq[m].gaps)
                truth = [s/1e6 for s in accumulate(seq[m].gaps)]
                yield dict(tag=tag, rec=rec, id=seq[m].key, x=x, y=y, truth=truth)


def fit(training, test, ncols):
    x = np.array([r['x'][:ncols] for r in training])
    z = np.array([r['x'][:ncols] for r in test])
    y = np.array([r['y'] for r in training])
    mean, sd = x.mean(axis=0), x.std(axis=0)
    sd[np.ptp(x, axis=0) == 0] = 1
    X, Z = [np.column_stack([np.ones(len(q)), np.clip((q-mean)/sd, -5, 5)]) for q in (x,z)]
    penalty = np.eye(ncols + 1)[1:] * math.sqrt(.1 * len(training))
    coef = np.linalg.lstsq(np.vstack([X, penalty]), np.vstack([y, np.zeros((ncols, 21))]),
                           rcond=None)[0]
    return [decode(v) for v in Z @ coef]


def report(args):
    data = list(extract(args))
    results = []
    for holdout in [[t] for t in DEV] + ([TEST+['birth']] if args.transfer else []):
        training = [r for r in data if r['tag'] in DEV and r['tag'] not in holdout]
        test = [r for r in data if r['tag'] in holdout]
        for key, nc in [('clock',6), ('own',48), ('model',90)]:
            for r, pred in zip(test, fit(training, test, nc)):
                r[key] = pred
                r[key + '_loss'] = loss(pred, r['truth'])
        for r in test:
            results.append({k:v for k,v in r.items() if k not in ('x','y')})
    assert len({r['id'] for r in results}) == len(data)
    for dates in [DEV] + ([TEST, ['birth']] if args.transfer else []):
        by_day = []
        totals = []
        for tag in dates:
            rs = [r for r in results if r['tag'] == tag]
            totals.extend(rs)
            losses = [np.mean([q[k+'_loss'] for q in rs]) for k in ('clock', 'own', 'model')]
            by_day.append(losses)
            print(tag, len(rs), *(f'{x:.10f}' for x in losses+[losses[1]-losses[2]]))
        v = np.mean(by_day, axis=0)
        print('All',len(totals), *(f'{x:.10f}' for x in [*v,v[1]-v[2]]))
        print('Right count', *(sum(len(q[k]) == len(q['truth']) for q in totals)
                                 for k in ['clock','own','model']))
    if args.check:
        with args.check.open() as f:
            primary = {row['id']: row for row in (json.loads(s) for s in f if s.startswith('{'))}
        assert set(primary) == {r['id'] for r in results}
        worst = 0.
        for r in results:
            a = primary[r['id']]
            assert a['rec'] == r['rec'] and a['truth'] == r['truth']
            for k in ['clock', 'own', 'model', 'own_loss', 'model_loss']:
                x, y = np.asarray(a[k]), np.asarray(r[k])
                assert x.shape == y.shape
                worst = max(worst, float(np.max(np.abs(x-y))))
        assert worst < 1e-8, worst
        print('Verified', len(results), 'trains, maximum difference', worst)
    with args.output.open('w') as f:
        for r in results:
            print(json.dumps(r), file=f)


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('root', type=Path)
    cli.add_argument('output', type=Path)
    cli.add_argument('--manifest', type=Path, default=Path('experiments/inputs.sha256'))
    cli.add_argument('--check', type=Path, help='Detailed masked.py output')
    cli.add_argument('--transfer', action='store_true')
    report(cli.parse_args())
