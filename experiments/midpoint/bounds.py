"""Post-score bounds, in ms, using integer locators and exact rational day weights."""

import csv
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import median


def mean(days):
    return sum(Fraction(sum(v),len(v)) for v in days.values())/len(days)


def limits(rows, scale, sign, baseline="median"):
    sums = [defaultdict(list) for _ in range(7)]
    for r in rows:
        if (r["status"] in ("before_cut","in_buffer")
                or float(r["issue_s"]) > (60 if scale==500 else 180)):
            continue
        b = list(map(int,r["b"].split()))
        a = int(r["a"].split()[-1])-b[-1]
        p = median([y-x for x,y in zip(b,b[1:])])
        # Work in twentieths of a sample through aggregation, including median/phase ties.
        d = sign*(2*a-p)
        last = (b[-1]-b[-2])*20
        regular = 20*p
        base = regular if baseline=="median" else last
        alt = base+d
        assert abs(alt/(20*scale)-float(r[{"median":"adjusted_ms","last":"last_plus_ms"}[baseline]]))<1e-7 or sign<0
        day = r["day"]
        if r["status"]=="scored":
            y = 20*(int(r["next"])-b[-1])
            e = y-base
            gain = abs(e)-abs(e-d)
            # Right derivative at 0, left derivative at 1.
            s0 = -abs(d) if not e else (d if e>0 else -d)
            s1 = abs(d) if e==d else (d if e>d else -d)
            for col,v in zip(sums[:5],(gain,s0,s1,abs(e),abs(y-last))):
                col[day].append(v)
            best = worst = abs(y-last)-abs(y-alt)
        else:
            best = abs(last-alt)
            worst = -best
        sums[5][day].append(worst)
        sums[6][day].append(best)
    g,h,k,mae,recent,lo,hi = [mean(v)/(20*scale) for v in sums]
    assert h>=g>=k
    upper = 0 if h<=0 else (h*(g-k)/(h-k) if k<=0 else mae)
    # The constant cap from a nonnegative error is always available.
    upper = min(upper,mae)
    values = (g,h,k,upper,mae-upper,recent,lo,hi)
    print(baseline,sign,len(sums[-1]),*(f"{float(v):+.6f}" for v in values))


if __name__=="__main__":
    folder = Path(sys.argv[1])
    for dataset,unit in [("test-array",500),("test-buoy-40",100),("test-second-40",100),("extension-buoy-40",100)]:
        with (folder/(dataset+"-cases.csv")).open() as f:
            rows = list(csv.DictReader(f))
        print(dataset,"base, sign, issued days, gain, slopes 0/1, gain cap, MAE floor, last MAE, bounds vs last")
        for sign in (1,-1):
            limits(rows,unit,sign)
        limits(rows,unit,1,"last")
