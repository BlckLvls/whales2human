"""Post-score bounds, in ms, using integer locators and exact rational day weights."""

import csv
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import median


def mean(days):
    return sum(Fraction(sum(v),len(v)) for v in days.values())/len(days)


def worst(parts, scale):
    """Worst MAE gain over latest for any t>=0. Integrate the exact slope, never fit a forecast."""
    changes = defaultdict(Fraction)
    slope = value = Fraction()
    for batch in parts.values():
        w = Fraction(1,20*scale*len(parts)*len(batch))
        for offset,delta,constant,side in batch:
            # constant + side*abs(offset - t*delta), with side +1 for unresolved.
            value += w*(constant + side*abs(offset))
            s = abs(delta) if offset==0 else (-delta if offset>0 else delta)
            slope += w*side*s
            if offset*delta>0:
                changes[Fraction(offset,delta)] += 2*w*side*abs(delta)
    upper,previous = value,0
    for knot,change in sorted(changes.items()):
        value += slope*(knot-previous)
        upper = max(upper,value)
        slope += change
        previous = knot
    return float("inf") if slope>0 else upper


def limits(rows, scale, sign, baseline="median"):
    parts = defaultdict(list)
    sums = [defaultdict(list) for _ in range(13)]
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
        col_name = "last_plus_ms" if baseline=="last" else ("adjusted_ms" if sign>0 else "opposite_ms")
        assert abs(alt/(20*scale)-float(r[col_name]))<1e-7
        day = r["day"]
        if r["status"]=="scored":
            y = 20*(int(r["next"])-b[-1])
            e = y-base
            parts[day].append((e,d,abs(y-last),-1))
            gain = abs(e)-abs(e-d)
            # Right derivative at 0, left derivative at 1.
            s0 = -abs(d) if not e else (d if e>0 else -d)
            s1 = abs(d) if e==d else (d if e>d else -d)
            for col,v in zip(sums[:5],(gain,s0,s1,abs(e),abs(y-last))):
                col[day].append(v)
            best = worst_value = abs(y-last)-abs(y-alt)
            value = abs(y-last)-abs(e)
            asymptote = abs(y-last)+(e if d>0 else -e) if d else value
            lines = (value,s0,worst_value-s1,s1,asymptote,-abs(d))
        else:
            best = abs(last-alt)
            worst_value = -best
            parts[day].append((last-base,d,0,1))
            lines = (abs(last-base),abs(d))*3
        for col,v in zip(sums[7:],lines):
            col[day].append(v)
        sums[5][day].append(worst_value)
        sums[6][day].append(best)
    agg = [mean(v)/(20*scale) for v in sums]
    g,h,k,mae,recent,lo,hi = agg[:7]
    assert h>=g>=k
    upper = 0 if h<=0 else (h*(g-k)/(h-k) if k<=0 else mae)
    # The constant cap from a nonnegative error is always available.
    upper = min(upper,mae)
    values = (g,h,k,upper,mae-upper,recent,lo,hi)
    # Each pair (intercept, slope) bounds savings over the latest gap for t >= 0.
    # Mix a rising and a falling line to get a constant bound without choosing t.
    lines = list(zip(agg[7::2],agg[8::2]))
    constants = [a for a,b in lines if b<=0]
    constants += [(b*f-j*a)/(b-j) for a,b in lines for f,j in lines if b>0>j]
    cap = min(constants,default=float("inf"))
    exact = worst(parts,scale)
    assert hi<=exact<=cap
    print(baseline,sign,len(sums[6]),*(f"{float(v):+.6f}" for v in values))
    print("  lines",[(round(float(a),6),round(float(b),6)) for a,b in lines],
          "vs last, unresolved included: cap and exact supremum",f"{float(cap):+.6f}", f"{float(exact):+.9f}")


if __name__=="__main__":
    folder = Path(sys.argv[1])
    for dataset,unit in [("test-array",500),("test-buoy-40",100),("test-second-40",100),("extension-buoy-40",100)]:
        with (folder/(dataset+"-cases.csv")).open() as f:
            rows = list(csv.DictReader(f))
        print(dataset,"base, sign, issued days, gain, slopes 0/1, gain cap, MAE floor, last MAE, bounds vs last")
        for sign in (1,-1):
            limits(rows,unit,sign)
        limits(rows,unit,1,"last")
