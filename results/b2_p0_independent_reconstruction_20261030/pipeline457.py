"""Serialization, posterior and decision checks; synthetic controls only."""
import hashlib, json, math
from fractions import Fraction
from pathlib import Path
from latent457 import normalise


def dump(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()

def sha(x): return hashlib.sha256(dump(x)).hexdigest()

def calculate(rows):
    """A exact arithmetic, B relative log2 arithmetic; preserve empty/zero."""
    ordered = sorted(rows, key=lambda r: r['candidate'])
    if len({tuple(x['candidate']) for x in ordered}) != len(ordered): raise ValueError('duplicate candidate')
    ap, ai = normalise([Fraction(x['a_weight']) for x in ordered])
    logs = []
    for x in ordered:
        q = Fraction(x['class_mass'])
        ll = x['log_likelihood']
        logs.append(math.log2(q.numerator)-math.log2(q.denominator)+ll if q and ll is not None else None)
    finite=[x for x in logs if x is not None]
    if finite:
        top=max(finite); z=sum(2**(x-top) for x in finite)
        bp=[0. if v is None else 2**(v-top)/z for v in logs]
        bi=next(i for i,v in enumerate(logs) if v==top)
    else: bp=bi=None
    result=[]
    for i, row in enumerate(ordered):
        a=Fraction(row['a_weight'])
        ar=1+sum(Fraction(r['a_weight'])>a for r in ordered) if a else None
        br=1+sum(v is not None and v>logs[i] for v in logs) if logs[i] is not None else None
        result.append({'candidate':row['candidate'], 'A':str(ap[i]) if ap else None,
                       'B':bp[i] if bp else None,'A_rank':ar,'B_rank':br,'log_B_weight':logs[i]})
    return {'rows':result,'A_selection':ordered[ai]['candidate'] if ai is not None else None,
            'B_selection':ordered[bi]['candidate'] if bi is not None else None}

def diagnose(scored,truth):
    result=next((x for x in scored['rows'] if x['candidate']==truth),None)
    if result is None: return {'classification':'DISCOVERY', 'gain':None}
    a=Fraction(result['A']) if result['A'] is not None else Fraction(0)
    b=result['B'] or 0.
    return {'classification':'SELECTED' if scored['B_selection']==truth else 'POSTERIOR',
            'gain':math.log2(b/float(a)) if a and b else None}

def seal(obj): return {'payload':obj,'sha256':sha(obj)}
def verify(obj):
    if sha(obj['payload']) != obj['sha256']: raise ValueError('seal mismatch')
    return obj['payload']

def check_cases(rows, expected):
    tags=[r['tag'] for r in rows]
    if len(tags)!=len(set(tags)) or set(tags)!=set(expected): raise ValueError('missing or duplicate case')


def controls():
    rows=[{'candidate':[0], 'a_weight':'2', 'class_mass':'2', 'log_likelihood':math.log2(.1)},
          {'candidate':[1], 'a_weight':'1', 'class_mass':'1', 'log_likelihood':math.log2(.9)}]
    out=calculate(rows)
    assert out['A_selection']==[0] and out['B_selection']==[1]
    assert diagnose(out,[2])['classification']=='DISCOVERY'
    assert diagnose(out,[0])['classification']=='POSTERIOR'
    assert diagnose(calculate([]),[0])['gain'] is None
    assert calculate([dict(rows[0],a_weight='0',class_mass='0')])['B_selection'] is None
    tie=[dict(rows[0],candidate=[0],a_weight='1',class_mass='1',log_likelihood=0),dict(rows[1],candidate=[1],a_weight='1',class_mass='1',log_likelihood=0)]
    assert calculate(tie)['A_selection']==[0] and calculate(tie)['B_selection']==[0]
    prose='The informative prior selects class 1 and gives it posterior 9/11; A selected class 0 with class 1 posterior 1/3.'
    envelope=seal({'input':rows,'model':{'id':'tiny'},'result':out,'report':prose})
    assert verify(envelope)['result']==out
    # Rehashing a changed component cannot reproduce the independently pinned parent digest.
    for part in ('input','model','result','report'):
        modified=json.loads(dump(envelope))
        modified['payload'][part]=None
        modified['sha256']=sha(modified['payload'])
        assert modified['sha256']!=envelope['sha256']
    for cases in ([{'tag':1}], [{'tag':1},{'tag':1}]):
        try: check_cases(cases,[1,2]); raise AssertionError('missing/duplicate passed')
        except ValueError: pass
    check_cases([{'tag':1},{'tag':2}],[1,2])
    return {'status':'PASS','report':prose,'posterior':out,'sealed_sha256':envelope['sha256'],
            'mutations':['candidate/mass','model','rank/result','report'], 'missing_duplicate':'PASS'}

if __name__=='__main__':
    p=Path(__file__).parent/'generated/pipeline_controls.json'
    p.write_text(json.dumps(controls(),indent=2,sort_keys=True)+'\n')
    print(p.read_text())
