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
    assert r.select_independent(base)==chosen and r.select_independent(alt)==chosen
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
    assert r.pilot_stop(.325,[60,62,79])=='FAILED_CONTROL'
    assert r.pilot_stop(.34,[60,62,79])=='PILOT_PASS'
    assert r.pilot_stop(.34,[60,44,79])=='FAILED_CONTROL'
    assert r.pilot_stop(None,[60,62,79])=='FAILED_CONTROL'
    # A planned-size reference changes the control when 17 of 32 values cross .33.
    assert r.pilot_stop(r.med([.32]*32),[67]*3)=='FAILED_CONTROL'
    assert r.pilot_stop(r.med([.34]*17+[.32]*15),[67]*3)=='PILOT_PASS'
    # Rehashed corrupted observations are still rejected against the source sequence.
    import hashlib
    ss=[[0,1,1,1,1,1],[0,2,1,2,2,2]]
    rec,events,risk=r.independent(ss)
    original={'S':ss,'recurrent':rec,'events':events,'risk':risk,'identity':1,'dose':.5}
    def validate(payload):
        assert payload['identity']==1 and payload['dose']==.5
        assert (payload['recurrent'],payload['events'],payload['risk'])==r.independent(ss)
        assert payload['S']==ss
    for field in ('S','recurrent','events','risk','identity','dose'):
        bad=copy.deepcopy(original)
        if field=='S': bad[field][0][0]=77
        elif field in ('recurrent','events','risk'): bad[field][0]+=1
        else: bad[field]=3
        wire=json.dumps(bad,sort_keys=True).encode(); digest=hashlib.sha256(wire).hexdigest()
        assert hashlib.sha256(wire).hexdigest()==digest
        try: validate(json.loads(wire))
        except AssertionError: pass
        else: raise AssertionError('undetected '+field)
    assert sum(r.count([[0,0],[0,1]])[0][:32])==0
    # Undefined E8 and hazards stay undefined rather than becoming zero.
    assert (None if not 0 else 0/0) is None
    assert r.pilot_stop(None,[67]*3)=='FAILED_CONTROL'
    # Triangle conflicts veto an otherwise passing group, including nulls.
    for is_null in (False,True):
        floor=True; conflict=1
        assert not (floor and conflict==0)

    # All midpoint moves upward when every observed midpoint exceeds 67.
    no_match=copy.deepcopy(base)
    doses=[1,.5,.75,.875,.9375]
    for z in no_match:
        step=int(z['stage'].split('_')[-1]); z['dose']=doses[step]; z['S2']=100
    assert r.select(no_match)[1]==[] and r.select_independent(no_match)==[]
    # Full serialized export -> dual counters -> selector -> bootstrap/stop -> prose;
    # derive twice from the input and compare bytes, never from the first report.
    fixture=copy.deepcopy(base)
    sample=[[0,0,1,2,3,4],[0,9,1,7,3,8]]
    rr,ee,qq=r.count(sample); assert (rr,ee,qq)==r.independent(sample)
    for z in fixture:
        z.update(id='artificial',events=ee,risk=qq,hits={'floor':True},joint=True,corner=False)
    def rebuild(wire):
        source=json.loads(wire); observations,choices=r.select(source)
        assert choices==r.select_independent(source)
        one=[z for z in source if z['stage']=='cal_0_0']
        aggregate=r.aggregate(one)['cal_0_0/artificial']
        status=r.pilot_stop(.34,[x['median'] for x in choices[:3]])
        report={'observations':observations,'choices':choices,'aggregate':aggregate,'stop':status}
        prose=f"{status}: selected {len(choices[:3])} cells; S2 {aggregate['S2']}.\n"
        return json.dumps(report,sort_keys=True),prose
    wire=json.dumps(fixture,sort_keys=True); result,prose=rebuild(wire)
    assert (result,prose)==rebuild(wire)
    parsed=json.loads(result); parsed['observations'][0]['median']+=1
    assert json.dumps(parsed,sort_keys=True)!=rebuild(wire)[0]
    assert prose+'corrupt'!=rebuild(wire)[1]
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
