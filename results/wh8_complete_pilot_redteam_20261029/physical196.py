#!/usr/bin/env python3
"""Spec-first independent gather/scatter machines and finite checks, step 196."""
import itertools, json, sys, time, hashlib
from pathlib import Path
ROOT=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/wh2_sparse_handoff_20261029/generated')
OUT=Path(__file__).parent/'generated'

def run(k, tokens, cipher=None, scatter=False):
    n=len(k['deck']); deck=k['deck'][:]; ref=deck[:]; loc=[0]*n
    for p,f in enumerate(deck): loc[f]=p
    wh=k['id']!='TB3'; prev=-1; wl=0; last_reset=-8; last=None; faces=[]; guards=0; ticks=[]; swaps=[]
    targets=sorted([p for p in k.get('guard_order',[]) if p in k.get('F',[])][:8]) if wh else []
    if k['id']=='WH8': assert targets==k['restore_sites']
    for t, supplied in enumerate(tokens):
        bank=k['read'][:]
        if wh and last is not None:
            where=next((i for i,p in enumerate(bank) if (loc[last]==p if scatter else deck[p]==last)),None)
            if where is not None:
                b=set(bank); q=next(p for p in k['guard_order'] if p not in b and (loc[last]!=p if scatter else deck[p]!=last))
                bank[where]=q; guards+=1
        if scatter:
            inverse_bank={p:a for a,p in enumerate(bank)}
            face=next(f for f in range(n) if loc[f]==bank[supplied]) if cipher is None else cipher[t]
            a=inverse_bank[loc[face]]
        else:
            face=deck[bank[supplied]] if cipher is None else cipher[t]
            a=next(i for i,p in enumerate(bank) if deck[p]==face)
        assert a==supplied
        faces.append(face)
        act=k['actions'][a]
        if scatter:
            invact=[0]*n
            for p,q in enumerate(act): invact[q]=p
            loc=[invact[p] for p in loc]
        else: deck=[deck[q] for q in act]
        ref=[ref[q] for q in k['S']]
        if wh and a==k['space']:
            if prev==k['parities'][0] and wl%2==k['parities'][1] and t+1-last_reset>=8:
                ticks.append(t+1); last_reset=t+1
                if k['id']=='WH2':
                    if scatter:
                        for p,f in enumerate(ref): loc[f]=p
                    else: deck=ref[:]
                else:
                    for p in targets:
                        if scatter:
                            q=loc[ref[p]]; f=next(f for f in range(n) if loc[f]==p)
                            loc[f],loc[ref[p]]=q,p
                        else:
                            q=deck.index(ref[p]); deck[p],deck[q]=deck[q],deck[p]
                        swaps.append((t+1,p,q))
                    assert all((loc[ref[p]]==p if scatter else deck[p]==ref[p]) for p in targets)
            prev=wl%2; wl=0
        elif wh: wl+=1
        last=face
    return faces, {'guards':guards,'handoffs':len(ticks),'restoration_swaps':sum(p!=q for _,p,q in swaps)},ticks,swaps

def fixtures():
    # Exhaust all ternary token strings through length 8 with noncommuting actions.
    k={'id':'WH8','deck':list(range(6)),'read':[0,1,2], 'actions':[[1,2,0,3,4,5],[0,2,3,1,4,5],[1,0,2,3,4,5]],'S':[0,1,2,3,4,5], 'space':2,'guard_order':list(range(6)), 'F':list(range(6)), 'restore_sites':list(range(6)), 'parities':[0,0]}
    count=0
    for length in range(9):
        for text in itertools.product(range(3),repeat=length):
            a=run(k,text); b=run(k,text,scatter=True); assert a==b
            assert run(k,text,cipher=a[0],scatter=True)==a
            count+=1
    # Two restored sites compete through the same moving inverse chain and unselected site.
    d=[2,0,3,1]; r=list(range(4)); swaps=[]
    for p in (0,1):
        q=d.index(r[p]); d[p],d[q]=d[q],d[p]; swaps.append((p,q))
    assert d[:2]==r[:2] and swaps==[(0,1),(1,3)] and d!=r
    # Naively reusing pre-swap inverse fails on this example.
    d=[1,0,2,3]; initial=[d.index(v) for v in r]
    for p in (0,1): q=initial[r[p]]; d[p],d[q]=d[q],d[p]
    assert d[:2]!=r[:2]
    return {'ternary_words':count,'moving_chain':swaps,'stale_inverse_corrupts':True}

def main():
    groups=int(sys.argv[1]); packets=[json.loads(s) for s in open(ROOT/'pilot_packets.jsonl')]; start=time.monotonic(); results=[]
    for x in packets[:groups*3]:
        for text,cipher,trace in zip(x['pt'],x['S'],x['trace']):
            a=run(x['key'],text); b=run(x['key'],text,cipher,True)
            assert a==b and a[0]==cipher,(x['trial'],x['id'])
            assert a[1]==trace,(x['trial'],x['id'],a[1],trace)
        results.append({'trial':x['trial'],'id':x['id'],'messages':9,'characters':sum(map(len,x['pt']))})
    obj={'fixtures':fixtures(),'packets':results,'elapsed_seconds':time.monotonic()-start}
    (OUT/f'physical_{groups}.json').write_text(json.dumps(obj,indent=2)+'\n')
    print(json.dumps({'groups':groups,'packets':len(results),'elapsed':obj['elapsed_seconds']}))
if __name__=='__main__': main()
