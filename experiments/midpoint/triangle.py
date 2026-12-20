"""Post-hoc spatial constraints on the only jointly matched three-station packet."""

from collections import Counter
from pathlib import Path

import numpy as np

import assign
import blind
import paired
import predict
import prepare
import tetra
import witness
from signals import HERE, verify

WINDOW = "2024-01-11--08-00-48--04-35-27_6300"


def packet(folder):
    hashes = {}
    for name in ("buoys-test","witness"):
        lines = (HERE / (name+".sha256")).read_text().splitlines()
        hashes.update({Path(p).name:s for s,p in map(str.split,lines)})
    limits = {pair:int(d) for tag,pair,d in map(str.split,(HERE/"witness-limits.txt").read_text().splitlines())
              if tag==WINDOW}
    files = {k:folder/(WINDOW+"_"+k+".f32") for k in "BACD"}
    for p in files.values():
        verify(p,hashes[p.name])
    prim = tetra.read(files["B"],"2024-01-11",WINDOW,.4)
    c, = [v for v in next(predict.evaluate(prim))[1] if v.b.end.locator==8053015 and v.status=="scored"]
    links = {"B":(c.b,c.a,c.target)}
    for k in "AC":
        rec = tetra.read(files[k],"2024-01-11",WINDOW,.4)
        paths = predict.histories(rec,predict.BUOY,Counter(),1e-10)
        status,links[k] = paired.match(c,0,paths,[h.end.time for h in paths],rec,limits["AB" if k=="A" else "BC"]/1000)
        if status!="matched":
            raise ValueError("Different assignment")
    marks = {k:a.marks+b.marks+(end,) for k,(b,a,end) in links.items()}
    return files,limits,c,links["C"],marks


def examine(files,limits,c,link,marks):
    """Use the full envelopes of supported routes, not just the closest match."""
    key = tuple(m.locator for m in marks["B"])
    gates = {v/100:(-np.inf,np.inf) for v in key}
    for k in "AD":
        limit = limits["AB" if k=="A" else "BD"]
        model = blind.Find(blind.source(files["B"]),blind.source(files[k]),set(key),limit*100)
        for part in (slice(4),slice(4,None)):
            ref = key[part]
            routes = [r.times for r in model.paths(ref,0).routes]
            if k == "A":
                routes.append(tuple(m.locator for m in marks[k][part]))
            if not routes:
                continue
            width = limits["AC" if k=="A" else "CD"]
            for i,col in zip(ref,zip(*routes)):
                lo,hi = gates[i/100]
                gates[i/100] = max(lo,min(col)/100-width), min(hi,max(col)/100+width)
        model.clear()
    peaks = witness.extra_peaks(blind.source(files["C"])[0])
    ticks = np.rint(peaks*1e5)/100
    for e in (.25,1,3):
        for mode,sign,lock in [("original",-1,True),("negative",-1,False),("nonnegative",1,False)]:
            ans = assign.solve(assign.packets(c,link,lock),ticks,limits["BC"],e,sign,gates)
            if ans:
                x,y,p,q = ans
                for i,j in zip(x,q):
                    if i in gates:
                        assert gates[i][0]-e-1e-5 <= j <= gates[i][1]+e+1e-5
                a,b = [int(np.flatnonzero(x==v/100)[0]) for v in (key[3],key[8])]
                print(e,mode,"one fit (C ticks and gap ms)",round(y[a]*100),round(y[b]*100),round(q[b]-q[a],3))
            else:
                print(e,mode,"infeasible")


def run(folder):
    files,limits,c,link,marks = packet(folder)
    examine(files,limits,c,link,marks)
