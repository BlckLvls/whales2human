"""Descriptive checks added after transfer. The original test remains in masked.py."""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import masked as m


def enumerate_shifts(groups):
    # Each segment supplies a finite vector of costs, one per nonzero rotation.
    # Count pairs of partial sums at or below the observed cost without materializing
    # the full Cartesian product. Dates have equal weights on both sides.
    partial = [np.zeros(1), np.zeros(1)]
    observed, terms = 0., []
    for cases in groups:
        observed += np.mean([m.distance(r['truth'], r['model']) for r in cases])
        for segment in m.groups_of(cases, 'rec').values():
            terms.append(np.sum([r['shifts'] for r in segment], axis=0)/len(cases))
    for term in sorted(terms, key=len, reverse=True):
        j = int(len(partial[0]) > len(partial[1]))
        partial[j] = np.add.outer(partial[j], term).ravel()
    a, b = partial
    b.sort()
    hits = np.searchsorted(b, observed-a+1e-12, side='right').sum()
    print('as good or better', int(hits), 'of', len(a)*len(b))


def audit(rows, data):
    marks = {a.key:a for seq in data.values() for a in seq}
    for dates in (m.DAYS, m.EXTRA, ['birth']):
        cases = [r for r in rows if r['day'] in dates]
        print('days', dates, 'always five', sum(len(r['truth']) == 4 for r in cases),
              'masked clicks', sum(1+len(r['truth']) for r in cases))
        for name in ('own', 'model', 'closest', 'guided'):
            print(name, 'pooled', np.mean([m.distance(r['truth'], r[name]) for r in cases]))
        for key in ('past_own', 'past_model', 'left'):
            group = [r for r in cases if r['past']]
            print(key, 'past subset', m.daily(group, lambda r: m.distance(r['truth'], r[key])).mean())
        if dates == m.EXTRA:
            groups = list(m.groups_of(cases, 'day').values())
            for block in (groups, groups[:1], groups[1:]):
                print([g[0]['day'] for g in block], end=' ')
                enumerate_shifts(block)
        # Motivated by long rapid other-role trains on the May worksheets.
        slower = [r for r in cases if all(min(np.diff(marks[k].us)) >= 30000
                                         for k in r['flanks'][2:])]
        for label, group in [('slower A', slower), ('different B', [r for r in cases if r['different']]),
                             ('disjoint', [r for r in cases if r['disjoint']])]:
            if group:
                print(label, len(group), 'by date',
                      {k:len(v) for k,v in m.groups_of(group, 'day').items()},
                      'gain', m.daily(group, m.gain).mean(), 'count hits closest/guided/own/model',
                      [sum(len(r['truth']) == len(r[name]) for r in group)
                       for name in ('closest', 'guided', 'own', 'model')])


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder', type=Path)
    source = m.data(cli.parse_args().folder, True)
    masks = m.collect(source)
    m.split(masks, source)
    audit(masks, source)
