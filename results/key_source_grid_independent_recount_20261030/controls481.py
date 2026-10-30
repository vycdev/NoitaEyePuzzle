#!/usr/bin/env python3
"""Pre-freeze arithmetic and serialized-control checks, using artificial data only."""
import copy, json, pathlib, tempfile
import recount481 as r

def rows():
    out=[]
    for i in range(10):
        for j,d in enumerate([1,.5,.25,.125,.0625]):
            for k in range(16):
                out.append(dict(stage=f'cal_{i}_{j}',trial=i*100+k,language=('en' if k%2==0 else 'fi'),key=f'OR{4-i//2}',path=('SUF' if i%2==0 else 'FULL'),dose=d,null=False,S2=67,E8=.5,events=[0]*64,risk=[1]*64,hits={'x':True},joint=True,corner=False))
    return out

def check():
    r.selftest(); base=rows(); obs,chosen=r.select(base)
    assert len(obs)==50 and len(chosen)==10 and [x['candidate'] for x in chosen[:3]]==[0,1,2]
    assert all(x['dose']==.0625 for x in chosen)
    alt=copy.deepcopy(base)
    for x in alt: x['E8']=123; x['events']=[999]*64; x['hits']={'arbitrary':False}
    assert r.select(alt)==(obs,chosen)
    changed=copy.deepcopy(base)
    for x in changed:
        if x['stage']=='cal_0_4': x['S2']=100
    assert r.select(changed)[1][0]['dose']==.125
    split=copy.deepcopy(base)
    for x in split:
        if x['stage'].startswith('cal_0_'): x['S2']=40 if x['trial']<8 else 94
    assert all(x['candidate']!=0 for x in r.select(split)[1])
    for mutation in ('missing','duplicate','dose','order'):
        x=copy.deepcopy(base)
        if mutation=='missing': x.pop(0)
        if mutation=='duplicate': x[0]=copy.deepcopy(x[1])
        if mutation=='dose': x[16]['dose']=.3
        if mutation=='order': x[16],x[17]=x[17],x[16]
        try: r.select(x)
        except (AssertionError,IndexError): pass
        else: raise AssertionError(mutation)
    for candidate in range(10):
        assert all(x['dose']>0 for x in obs if x['candidate']==candidate)
    assert not .33<=.3250536864710093<=.60 and .33<=.34<=.60
    # A complete serialized artificial stage is rebuilt from the input, not from its report.
    with tempfile.TemporaryDirectory() as p:
        p=pathlib.Path(p); (p/'rows.json').write_text(json.dumps(base)); a=r.select(json.loads((p/'rows.json').read_text()))
        (p/'summary.json').write_text(json.dumps(a,sort_keys=True)); first=(p/'summary.json').read_bytes()
        (p/'summary.json').unlink(); b=r.select(json.loads((p/'rows.json').read_text())); (p/'summary.json').write_text(json.dumps(b,sort_keys=True))
        assert first==(p/'summary.json').read_bytes()
        altered=json.loads(first); altered[0][0]['median']=999
        assert altered!=json.loads((p/'summary.json').read_text())
    print('artificial controls PASS')
if __name__=='__main__': check()
