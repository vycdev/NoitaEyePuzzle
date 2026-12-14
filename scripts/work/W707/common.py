"""Shared input checks and subprocess I/O. Run with python3 -B from repo root."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/work/W699'))
import w699lib as L
import replay2 as Q

GEN = ROOT / 'generated/work_W707'
OUT = ROOT / 'results/work/W707'
FB = ('add','addG','mul')
DM = ('R','mod')
P, G = L.P, L.G


def save(name, value):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / (name+'.json')).write_text(json.dumps(value, indent=1)+'\n')


def decks():
    # Physical removal by swap-pop, independent of in-place descending swaps.
    old = json.loads((ROOT/'results/work/W671/deck.json').read_text())
    hist = json.loads((ROOT/'results/work/W688/replay.json').read_text())['deals']['R']
    pool, tail, s, seen = list(range(83)), [], 234899046, []
    out = {}
    assert (P,G,L.S)==(2147483647,16807,s)==(old['p'],old['multiplier'],old['initial_state'])
    for k in range(1,84):
        s = Q.step(s)
        j = Q.rounded(len(pool),s)
        seen.append([s,j])
        tail.insert(0, pool[j])
        pool[j] = pool[-1]
        pool.pop()
        if k not in (9,82,83):
            continue
        B = pool+tail
        h = hist[str(k)]
        assert B==h['deck'] and s==h['stop'] and seen==h['draws']
        assert B[74:]==L.C0==old['c0_by_id']
        assert (B,s)==L.shuffle_states(k)
        assert s=={9:1465118639,82:278659395,83:1914101305}[k]
        if k==82:
            assert B==old['deck'] and s==old['state_after_shuffle']
            assert seen==[list(a) for a in zip(old['raw_draws'],old['j'])]
        out[{9:'D9',82:'D',83:'D+1'}[k]]=(B,s)
    assert out['D'][0]==out['D+1'][0]
    return out


def wires():
    natural = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
    messages = json.loads((ROOT/'data/derived/messages.json').read_bytes())['messages']
    data = [messages[k]['values'] for k in natural]
    cells = {k:{} for k in natural}
    with (ROOT/'data/derived/trigrams.csv').open() as f:
        for r in csv.DictReader(f):
            a,b,c = map(int,r['digits_base5'])
            v = 25*a+5*b+c
            i = int(r['index'])
            assert i not in cells[r['message']] and v==int(r['value'])
            cells[r['message']][i]=v
    rebuilt = [[cells[k][j] for j in range(len(cells[k]))] for k in natural]
    for rows in (data,rebuilt):
        assert [x[0] for x in rows]==L.C0
        assert all(0<=v<=82 for w in rows for v in w)
        assert all(a!=b for w in rows for a,b in zip(w,w[1:]))
        a,b = rows[:2]
        assert next(i for i in range(1,min(len(a),len(b))) if a[i]!=b[i])==25
        assert a[36]!=b[36] and a[37:50]==b[37:50] and a[50]!=b[50]
    assert data==rebuilt==L.load()
    return data, rebuilt


def zpair(rows,B,code,lo=25,hi=50):
    return [[(c if code=='label' else B.index(c))+1 for c in w[lo:hi]] for w in rows[:2]]


def job(pair,fb,h=13,p=P,g=G):
    n=len(pair[0])-h
    assert n>0 and len(pair[1])==n+h and all(0<z<p for w in pair for z in w)
    return [p,g,FB.index(fb),h,n]+pair[0]+pair[1]


def run(program,jobs):
    packet=''.join(' '.join(map(str,row))+'\n' for row in jobs)
    start=time.monotonic()
    proc=subprocess.run([str(GEN/program)],input=packet,text=True,capture_output=True,check=True)
    seconds=round(time.monotonic()-start,4)
    lines=proc.stdout.splitlines()
    assert len(lines)==len(jobs)
    return [list(map(int,line.split())) for line in lines],seconds


def unpack(vec):
    assert (len(vec)-2)%4==0
    n=(len(vec)-2)//4
    return {d:dict(before_first_update=v[0],through_endpoint=v[1:1+n],through_end=v[1+n:])
            for d,v in zip(DM,(vec[:1+2*n],vec[1+2*n:]))}
