"""Reconstruct one missing coda at a time. See masked-plan.md and sources in SOURCES.md."""
import argparse
import csv
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import file_digest
from itertools import accumulate, combinations, product
from pathlib import Path

import numpy as np

T = 1_000_000
PRIMARY = 'sw106a sw114b sw119a sw061b sw078a sw085a sw090a'.split()
DAYS = [tag[2:5] for tag in PRIMARY]
EXTRA = ['103', '140', '143']
PINS = {p: h for h, p in (line.split() for line in Path(__file__).with_name(
    'inputs.sha256').read_text().splitlines())}
PINS['Assayag/roles.csv'] = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'


@dataclass
class Call:
    key: str
    role: int
    us: tuple
    good: bool = True

    def __post_init__(self):
        self.good &= self.role > 0 and len(self.us) >= 2 and all(
            x < y for x, y in zip(self.us, self.us[1:]))

    @property
    def start(self):
        return self.us[0]


def checked(folder, key):
    path = folder / key
    with path.open('rb') as f:
        if file_digest(f, 'sha256').hexdigest() != PINS[key]:
            raise ValueError(f'Unexpected version of {key}')
    return path


def read_table(folder, key, source, days, cap):
    with checked(folder, key).open(encoding='utf-8-sig', newline='') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            if source == 'S05':
                rec, role, onset, n = r['Recording'], int(r['SegmentWhale']), r['TfS'], 39
            else:
                rec = r['REC']
                if r.get('Tag', rec[:6])[2:5] not in days:
                    continue
                role, onset = int(float(r['Whale'])), r['TsTo']
                n = min(int(r['nClicks']) - 1, cap)
            gaps = [round(T * float(r[f'ICI{j}'])) for j in range(1, n + 1)]
            if source == 'S05':
                while gaps and gaps[-1] == 0:
                    gaps.pop()
            ts = tuple(accumulate(gaps, initial=round(T * float(onset))))
            ok = 'Focal' not in r or float(r['Focal']) == int(role == 1)
            yield rec, Call(f'{source}:{i}', role, ts, ok)


def matches(a, b, n, tol):
    if min(len(a.us), len(b.us)) <= n:
        return False
    return all(abs((a.us[i+1]-a.us[i]) - (b.us[i+1]-b.us[i])) <= tol for i in range(n))


def screen(views):
    # Retrospective assignment checks from #92. Keep suspect rows as barriers.
    disputed = {'S01:2100', 'S01:2152'}
    drop = disputed.copy()
    for tag, other in combinations(views, 2):
        if tag[:5] != other[:5]:
            continue
        for (_, a), (_, b) in product(views[tag], views[other]):
            if a.role == b.role == 1 or a.key in disputed or b.key in disputed:
                if matches(a, b, 3, 1000) or (len(a.us) == len(b.us) >= 4
                        and matches(a, b, len(a.us) - 1, 2000)):
                    drop.update((a.key, b.key))
    for tag, rows in sorted(views.items()):
        for _, c in rows:
            if c.key in drop:
                c.good = False
        print('QC', tag, len(rows), 'cross/disputed', sum(c.key in drop for _, c in rows),
              'invalid total', sum(not c.good for _, c in rows))


def data(folder: Path, transfer: bool):
    views, retag, recordings = defaultdict(list), defaultdict(list), defaultdict(list)
    for rec, c in read_table(folder, 'Assayag/roles.csv', 'retag', DAYS, 2):
        retag[rec[:6]].append(c)
    for rec, c in read_table(folder, 'S01/sperm-whale-dialogues.csv', 'S01', DAYS, 28):
        hits = [a for a in retag[rec[:6]] if abs(a.start-c.start) <= 1000 and matches(a, c, 2, 1000)]
        c.good &= len(hits) == 1 and hits[0].good and hits[0].role == c.role
        views[rec[:6]].append((rec, c))
    tags = PRIMARY.copy()
    if transfer:
        import xlrd
        tags += ['sw103a', 'sw140b', 'sw143a']
        views['sw103a'].extend(read_table(folder, 'Assayag/roles.csv', 'sw103a', ['103'], 40))
        for key in sorted(k for k in PINS if k.startswith('S04/')):
            path = checked(folder, key)
            sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
            rows = []
            for j in range(1, sheet.nrows):
                v = sheet.row_values(j)
                ts = tuple(round(x*T) for x in v[4:4+int(v[0])])
                role = {1: 1, 0: 2}.get(v[1], 0)
                rows.append((path.stem, Call(f'{path.stem}:{j+1}', role, ts)))
            if not any(c.good for _, c in rows) or path.stem in ('sw140b_Coda_27', 'sw143a_Coda_8'):
                print('skipped', path.stem, len(rows))
            else:
                views[path.stem[:6]].extend(rows)
        birth = list(read_table(folder, 'S05/Haifa_annotations.csv', 'S05', None, 39))
        for rec, c in birth:
            recordings['birth', rec].append(c)
        print('QC birth', len(birth), 'invalid total', sum(not c.good for _, c in birth))
    screen(views)
    for tag in tags:
        for rec, c in views[tag]:
            recordings[tag[2:5], rec].append(c)
    return {k: sorted(seq, key=lambda c: (c.start, c.key)) for k, seq in sorted(recordings.items())}


GRID = np.linspace(0, 1, 21)


def times(call):
    """Elapsed seconds, excluding the first click which is fixed at zero."""
    return (np.asarray(call.us[1:]) - call.start) / T


def encode(t):
    curve = np.interp(GRID[1:-1], np.linspace(0, 1, len(t)+1), np.r_[0, t]/t[-1])
    return np.r_[np.log([len(t), t[-1]]), curve]


def decode(v):
    n = int(np.clip(np.rint(np.exp(v[0])), 1, 39))
    duration = np.clip(np.exp(v[1]), .02, 10.)
    curve = np.r_[0, np.sort(v[2:].clip(0, 1)), 1]
    return duration * np.interp(np.arange(1, n+1)/n, GRID, .99*curve + .01*GRID)


def distance(t, p, unit=.1):
    """Edit two trains. Alignment may skip clicks but cannot cross."""
    row = list(range(len(p)+1))
    for i, a in enumerate(t, 1):
        prev, row = row, [i]
        for j, b in enumerate(p, 1):
            row.append(min(row[-1]+1, prev[j]+1, prev[j-1]+abs(a-b)/unit))
    return row[-1] / (len(t)+len(p))


def design(seq, l, i, r):
    # No use of the mask's click train, including its end.
    anchors = [seq[j] for j in (l, r, i-1, i+1)]
    delays = [np.log1p(abs(a.start-seq[i].start)/T) for a in anchors]
    return np.concatenate([delays, [i-l-1, r-i-1]] + [encode(times(a)) for a in anchors])


def select_neighbor(r, seq):
    # Secondary selection check from masked-checks.md.
    earlier = r['x'][0] <= r['x'][1]
    r['far'] = r['right' if earlier else 'left']
    a = [times(seq[k]) for k in r['flanks'][2:]]
    costs = [sum(distance(r[side], u) for u in a) for side in ('left', 'right')]
    r['guided'] = r['closest'] if costs[0] == costs[1] else r['left' if costs[0] < costs[1] else 'right']
    r['changed'] = r['guided'] is r['far']


def collect(data):
    rows, flow = [], defaultdict(Counter)
    for (day, rec), seq in data.items():
        f = flow[day]
        f.update(files=1, calls=len(seq), clicks=sum(len(c.us) for c in seq))
        roles = sorted({c.role for c in seq}) if day == 'birth' else [1]
        eligible = []
        lookup = {c.key: c for c in seq}
        for b in roles:
            ids = [i for i, c in enumerate(seq) if c.role == b]
            f.update(targets=len(ids), edge=min(2, len(ids)))
            for l, i, r in zip(ids, ids[1:], ids[2:]):
                t = seq[i].start
                if max(t-seq[l].start, seq[r].start-t) > 30*T:
                    f['long'] += 1
                elif i-l == 1 or r-i == 1:
                    f['no_A'] += 1
                elif not all(c.good for c in seq[l:r+1]):
                    f['quality'] += 1
                elif any(seq[j+1].start-seq[j].start <= 2000 for j in range(l, r)):
                    f['tie'] += 1
                else:
                    eligible.append((r, l, i))
        last = -1
        for r, l, i in sorted(eligible):
            a = seq[i]
            masked = seq.copy()
            masked[i] = Call('mask', a.role, (a.start, a.start+1))
            x = design(masked, l, i, r)
            assert np.array_equal(x, design(seq, l, i, r))
            rows.append(dict(day=day, rec=rec, id=a.key, x=x, truth=times(a),
                             flanks=[seq[j].key for j in (l, r, i-1, i+1)],
                             left=times(seq[l]), right=times(seq[r]),
                             closest=times(seq[l if x[0] <= x[1] else r]),
                             disjoint=l > last, different=len(seq[l].us) != len(seq[r].us),
                             two=len({c.role for c in seq[l:r+1]}) == 2,
                             clear=all(seq[j].us[-1] < seq[j+1].start for j in range(l, r)),
                             past=max(seq[l].us[-1], seq[i-1].us[-1]) < a.start))
            select_neighbor(rows[-1], lookup)
            if l > last:
                last = r
        f['kept'] += len(eligible)
    for d, counts in flow.items():
        print('selection', d, dict(counts))
    return rows


def fit(train, cols):
    x = np.stack([r['x'][cols] for r in train])
    y = np.stack([encode(r['truth']) for r in train])
    mu, sd = x.mean(0), x.std(0)
    sd[np.ptp(x, axis=0) == 0] = 1

    def transform(z):
        return np.column_stack([np.ones(len(z)), ((z-mu)/sd).clip(-5, 5)])

    z = transform(x)
    pen = .1 * len(train) * np.eye(z.shape[1])
    pen[0, 0] = 0
    w = np.linalg.solve(z.T @ z + pen, z.T @ y)
    return lambda test: transform(test[:, cols]) @ w


def predict(train, test, prefix='', past=False):
    if not test:
        return
    assert not {r['day'] for r in train} & {r['day'] for r in test}
    x = np.stack([r['x'] for r in test])
    cols = np.r_[0, 2, 4, 6:27, 48:69] if past else np.arange(90)
    for name, n in zip(('clock', 'own', 'model'), (3, 24, 45) if past else (6, 48, 90)):
        model = fit(train, cols[:n])
        for r, p in zip(test, model(x)):
            r[prefix+name] = decode(p)
    return model


def shifts(test, model, data):
    # Cache all offsets once per segment. A reused in two masks rotates identically.
    groups = defaultdict(list)
    for r in test:
        groups[r['day'], r['rec']].append(r)
    for tag, rows in groups.items():
        others = [c for c in data[tag] if c.good and c.role != 1]
        q = {c.key: i for i, c in enumerate(others)}
        vectors = np.stack([encode(times(c)) for c in others])
        offsets = np.arange(1, len(others))
        assert len(offsets)
        for r in rows:
            x = np.tile(r['x'], (len(offsets), 1))
            i, j = [q[k] for k in r['flanks'][2:]]
            x[:, 48:69] = vectors[(i+offsets) % len(others)]
            x[:, 69:] = vectors[(j+offsets) % len(others)]
            r['shifts'] = np.array([distance(r['truth'], decode(v)) for v in model(x)])


def split(rows, data):
    dev = [r for r in rows if r['day'] in DAYS]
    groups = [[d] for d in DAYS] + [EXTRA + ['birth']]
    for days in groups:
        tr = [r for r in dev if r['day'] not in days]
        te = [r for r in rows if r['day'] in days]
        if not te:
            continue
        fitted = predict(tr, te)
        shifts([r for r in te if r['day'] != 'birth'], fitted, data)
        predict([r for r in tr if r['past']], [r for r in te if r['past']], 'past_', True)
        predict([r for r in tr if r['day'] != '106'],
                [r for r in te if r['day'] != '106'], 'cut_')


def groups_of(rows, key):
    groups = defaultdict(list)
    for r in rows:
        groups[r[key]].append(r)
    return dict(sorted(groups.items()))


def daily(rows, fn):
    return np.array([np.mean([fn(r) for r in group], axis=0)
                     for group in groups_of(rows, 'day').values()])


def score(r, name):
    t, p = r['truth'], r[name]
    return [distance(t, p), len(t) == len(p), 1000*abs(t[-1]-p[-1]),
            1000*abs(t[0]-p[0]), distance(t, p, .05), distance(t, p, .2)]


def gain(r, prefix=''):
    return distance(r['truth'], r[prefix+'own']) - distance(r['truth'], r[prefix+'model'])


def show(stage, rows):
    if not rows:
        return
    def fmt(v):
        return np.round(v, 8).tolist()
    days, files = groups_of(rows, 'day'), groups_of(rows, 'rec')
    print(stage, 'masks', len(rows), 'days', len(days), 'recordings', len(files))
    for day, cases in days.items():
        print(day, len(cases), len(groups_of(cases, 'rec')),
              fmt([np.mean([distance(r['truth'], r[k]) for r in cases])
                   for k in ('own', 'model')]+[np.mean([gain(r) for r in cases])]))
    print('name count_hits balanced [loss, accuracy, duration_ms, first_gap_ms, loss50, loss200]')
    for name in ('clock', 'left', 'right', 'closest', 'own', 'model', 'far', 'guided'):
        print(name, sum(len(r['truth']) == len(r[name]) for r in rows),
              fmt(daily(rows, lambda r: score(r, name)).mean(0)))
    changed = [r for r in rows if r['changed']]
    for name in ('closest', 'guided'):
        if changed:
            print('changed', len(changed), name, sum(len(r['truth']) == len(r[name]) for r in changed),
                  fmt(daily(changed, lambda r: distance(r['truth'], r[name])).mean()))

    def check(label, cases, prefix=''):
        if cases:
            print(label, len(cases), len(groups_of(cases, 'day')),
                  fmt(daily(cases, lambda r: gain(r, prefix)).mean()))
    check('all', rows)
    for k in ('disjoint', 'different', 'two', 'clear', 'past'):
        check(k, [r for r in rows if r[k]], 'past_' if k == 'past' else '')
    check('refit_no106', [r for r in rows if r['day'] != '106'], 'cut_')
    for key, gs in [('day', days), ('rec', files)]:
        biggest = max(gs, key=lambda g: len(gs[g]))
        check('without '+biggest, [r for r in rows if r[key] != biggest])
    for r in (min(rows, key=gain), max(rows, key=gain)):
        print('extreme', r['id'], fmt(gain(r)))
    if stage == 'birth':
        return
    g = daily(rows, gain)
    rng = np.random.default_rng(20261221)
    print('date bootstrap', fmt(np.percentile(rng.choice(g, (10000, len(g))).mean(1), [2.5, 97.5])))
    rng = np.random.default_rng(20261220)
    random_losses = np.zeros(1999)
    for cases in days.values():
        for group in groups_of(cases, 'rec').values():
            costs = np.mean([r['shifts'] for r in group], axis=0)
            random_losses += costs[rng.integers(len(costs), size=1999)] * len(group)/len(cases)/len(days)
    observed = daily(rows, lambda r: distance(r['truth'], r['model'])).mean()
    hits = np.count_nonzero(random_losses <= observed + 1e-12)
    print('shift loss, hits, plus-one tail', fmt(random_losses.mean()), hits, (1+hits)/2000)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--transfer', action='store_true')
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    recordings = data(args.folder, args.transfer)
    rows = collect(recordings)
    split(rows, recordings)
    for name, subset in [('development', DAYS), ('transfer', EXTRA), ('birth', ['birth'])]:
        show(name, [r for r in rows if r['day'] in subset])
    if args.details:
        for r in rows:
            out = {k:v for k,v in r.items() if k not in ('shifts', 'x')}
            out.update(own_loss=score(r, 'own')[0], model_loss=score(r, 'model')[0])
            print(json.dumps(out, default=lambda v: v.tolist(), allow_nan=False))
