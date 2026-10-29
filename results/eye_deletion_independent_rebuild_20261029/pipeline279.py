#!/usr/bin/env python3
import hashlib, json, os, random, sys, time
from pathlib import Path
import rebuild as r
import verify279 as v
P=Path(__file__).resolve().parent
G=P/'generated'
def dump(path,obj):
    data=json.dumps(obj,sort_keys=True,separators=(',',':')).encode();path.write_bytes(data)
    return {'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)}
def finalizer(path,bodies):
    if not path.exists():return 'INCOMPLETE'
    try: data=json.loads(path.read_bytes())
    except (ValueError,OSError):return 'INCOMPLETE'
    return 'PASS' if v.verify(bodies,data) else 'DISCREPANCY'
def render(rows):
    t=['| removed | all | b | bc | subset bc | T_b | T_bc | subset T_bc | EW | C6 |', '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    def f(v):
        if v is None:return 'missing'
        try:return '%.12g'%float(r.Fraction(v))
        except (ValueError,TypeError,ZeroDivisionError):return str(v)
    for row in rows:
        st=row['stats'];t.append('| '+' | '.join(map(str,[row['removed'] or 'full',*[f(st[k]['flat']) for k in ('all','b','bc','subset_bc')],*[f(st[k]['transition_flat']) for k in ('b','bc','subset_bc')],f(row['EW']),f(row['C6'])]))+' |')
    t+=['','| removed | retained characters all/b/bc/subset | transitions all/b/bc/subset | counts | opportunities | S2 | E8 | marginals | Lmax/N4/N8/RF |', '|---|---|---|---|---|---|---|---|---|']
    for row in rows:
        st=row['stats'];lag=row['lag'];ch='/'.join(str(st[k]['characters']) for k in ('all','b','bc','subset_bc')); tr='/'.join(str(st[k]['transitions']) for k in ('all','b','bc','subset_bc'))
        t.append('| '+' | '.join(map(str,[row['removed'] or 'full',ch,tr,lag['counts'],lag['opportunities'],lag['S2'],lag['E8'],lag['marginals'],[lag['Lmax'],lag['N4'],lag['N8'],lag['RF']]]))+' |')
    t+=['','| removed | detector cuts | induced | rerun | mask difference |', '|---|---|---:|---:|---:|']
    for row in rows:
        t.append('| '+' | '.join(map(str,[row['removed'] or 'full',row['cuts'],len(row['induced']),len(row['passages']),row['masks']['bc']!=row['masks']['subset_bc']]))+' |')
    return '\n'.join(t)+'\n'

def pilot():
    random.seed(279000000);lens=[98,102,117,101,136,123,118,119,113]
    b=[[random.randrange(83) for _ in range(n)] for n in lens];seq=[random.randrange(30) for _ in range(30)]
    b[0][50:80]=seq;b[2][60:90]=[(x+40)%83 for x in seq]
    b[0][:25]=[0]*24+[1];b[1][:25]=[0]*24+[2];b[1][36:49]=b[0][36:49]
    t=time.monotonic();rows=r.build(b);path=G/'pipeline_pilot.json';pin=dump(path,rows)
    assert finalizer(path,b)=='PASS' and finalizer(G/'no_such_file.json',b)=='INCOMPLETE'
    assert rows[0]['lag']['Lmax']>=13 and set(rows[3]['masks']['bc']['0'])-set(rows[3]['masks']['subset_bc']['0'])
    broken=[x[:] for x in b]
    for k in range(36,49):broken[1][k]=(b[0][k]+1)%83
    assert r.pairs([broken[0],broken[1]],[0,1])['Lmax']<13
    (G/'pilot_report.md').write_text(render(rows))
    dt=time.monotonic()-t
    return {'status':'PASS','runtime_seconds':dt,'forecast_seconds':3*dt+1200,'pin':pin}
if __name__=='__main__':
    if sys.argv[1]=='pilot':print(json.dumps(pilot()))
    elif sys.argv[1]=='target':
        src=P.parent.parent/'data/derived/messages.json'; blob=src.read_bytes(); digest=hashlib.sha256(blob).hexdigest()
        assert digest=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
        raw=json.loads(blob);b=[raw['messages'][name]['values'][1:] for name in ('east1','west1','east2','west2','east3','west3','east4','west4','east5')]
        assert list(map(len,b))==[98,102,117,101,136,123,118,119,113]
        rows=r.build(b);pin=dump(G/'closed_sufficient.json',rows)
        # Seal before historical data are touched.
        status=finalizer(G/'closed_sufficient.json',b)
        receipt={'status':status,'target_sha256':digest,'input_bytes':len(blob),'sets':len(rows),'closed':pin}
        dump(P/'SEAL.json',receipt)
        print(json.dumps(receipt));assert status=='PASS'
