"""Literal-projection census of small pools admissible in a complete partition."""
from datetime import datetime, timezone
from fractions import Fraction
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re
import time

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/recency_complement_root_v1'
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4']
LENGTHS=[98,102,117,101,136,123,118,119]
CAP=55


def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(p):return {'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p.read_bytes())}
def save(out,name,obj):
    with (out/name).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(obj,f,indent=2);f.write('\n')


def legal(bodies, subset, invert=False):
    selected=set(subset)
    for body in bodies:
        prev=None
        for a in body:
            if (a in selected) != invert:
                if prev==a:return False
                prev=a
    return True


def returns(bodies):
    rows=[]
    for bi,body in enumerate(bodies):
        last={}
        for right,a in enumerate(body):
            if a in last:
                left=last[a]
                rows.append((bi,left,right,a,sorted(set(body[left+1:right]))))
            last[a]=right
    return rows


def closure(n,bodies):
    parent=list(range(n))
    def root(a):
        while parent[a]!=a:a=parent[a]
        return a
    rows=returns(bodies)
    if any(not r[4] for r in rows):return {'status':'IMPOSSIBLE_ADJACENT_REPEAT'}
    changed=True;log=[]
    while changed:
        changed=False
        for bi,left,right,a,gap in rows:
            roots={root(x) for x in gap}
            if len(roots)==1:
                target=roots.pop();old=root(a)
                if old!=target:
                    log.append({'body_index':bi,'left':left,'right':right,'label':a,
                                'interior_labels':gap,'merging_roots':[old,target]})
                    parent[max(old,target)]=min(old,target);changed=True
    comps={}
    for a in range(n):comps.setdefault(root(a),[]).append(a)
    return {'status':'COMPLETE','returns':len(rows),'components':list(comps.values()),'merges':log}


def scan(n,bodies):
    start=time.monotonic();dig=hashlib.sha256();count=0
    original={str(k):[] for k in (1,2,3)}
    eligible={str(k):[] for k in (1,2,3)}
    low=[4]*n
    for k in (1,2,3):
        for subset in itertools.combinations(range(n),k):
            if time.monotonic()-start>=CAP:return {'status':'UNKNOWN_TIME_CAP','tested':count}
            yes=legal(bodies,subset)
            qualifies=yes and legal(bodies,subset,invert=True)
            dig.update(bytes([k,*subset,int(yes),int(qualifies)]));count+=1
            if yes:original[str(k)].append(list(subset))
            if qualifies:
                eligible[str(k)].append(list(subset))
                for a in subset:low[a]=min(low[a],k)
    total=sum((Fraction(1,x) for x in low),Fraction())
    return {'status':'COMPLETE','tested':count,'verdict_stream_sha256':dig.hexdigest(),
            'original_legal_pools':original,'eligible_pools':eligible,
            'original_counts':{k:len(v) for k,v in original.items()},
            'eligible_counts':{k:len(v) for k,v in eligible.items()},
            'L':low,'L_histogram':{str(x):low.count(x) for x in range(1,5)},
            'reciprocal_sum':str(total),'observed_class_upper_bound':total.numerator//total.denominator,
            'forced_equality':closure(n,bodies),'elapsed_seconds':time.monotonic()-start}


def partitions(items):
    if not items:yield ();return
    head,*tail=items
    for part in partitions(tail):
        yield ((head,),)+part
        for i,block in enumerate(part):yield part[:i]+((head,)+block,)+part[i+1:]


def controls():
    out=OUT/'controls';out.mkdir(parents=True,exist_ok=True)
    source=pin(Path(__file__))
    save(out,'STARTED.json',{'source':source,'scope':'synthetic only'})
    checks=partition_checks=0
    for length in range(7):
        for w in itertools.product(range(3),repeat=length):
            gaps=returns([w])
            c=closure(3,[w])
            for mask in range(8):
                chosen={x for x in range(3) if mask>>x&1}
                for inv in (False,True):
                    pool=set(range(3))-chosen if inv else chosen
                    expected=all(a not in pool or any(x in pool for x in g) for _,_,_,a,g in gaps)
                    assert legal([w],chosen,inv)==expected
                    checks+=1
            for part in partitions([0,1,2]):
                if all(legal([w],s) for s in part):
                    assert c['status']=='COMPLETE'
                    owner={a:i for i,s in enumerate(part) for a in s}
                    assert all(len({owner[a] for a in group})==1 for group in c['components'])
                    assert all(legal([w],s,True) for s in part)
                    partition_checks+=1
    assert not legal([[0,0]],[0]) and legal([[0],[0]],[0])
    assert closure(4,[[1,2,1],[0,1,2,0]])['components']==[[0,1,2],[3]]
    body=[x for a in range(0,80,2) for x in (a,a+1,a,a+1)]+[80,81,82]
    plant=scan(83,[body,list(reversed(body))])
    assert plant['status']=='COMPLETE' and plant['tested']==95367
    assert plant['L']==[2]*80+[1]*3 and plant['observed_class_upper_bound']==43
    save(out,'result.json',{'status':'PASS','source':source,'projection_gap_checks':checks,
         'legal_partition_checks':partition_checks,'full83_plant':plant})
    print(json.dumps({'status':'PASS','projection_gap_checks':checks,'partition_checks':partition_checks}))


def actual():
    out=OUT/'actual';out.mkdir(parents=True,exist_ok=True)
    brief=ROOT/'scratch/luna_breadth_brief_v3.md'
    hits=re.findall(r'^SHA256:\s*([a-f0-9]{64})$',brief.read_text(encoding='utf-8'),re.M)
    assert hits==['f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa']
    source=pin(Path(__file__));ctrl=OUT/'controls/result.json'
    record=json.loads(ctrl.read_bytes());assert record['status']=='PASS' and record['source']==source
    save(out,'STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),'source':source,
        'control':pin(ctrl),'brief':pin(brief),'expected_input_sha256':hits[0],
        'menu':{'labels':83,'sizes':[1,2,3],'candidates':95367,'cap_seconds':CAP,
                'record':'bytes([size,*subset,int(legalS),int(legalS and legalComplement)])',
                'order':'size then lexicographic subset','forced_equality':'least fixed point of monochromatic return-gap unions'},
        'scope':'Reused first eight bodies; markers omitted; no private/raw/ninth input.'})
    save(out,'EXECUTION_STARTED.json',{'source':source,'before_input_access':True})
    raw=(ROOT/'scratch/luna_first_eight_input_v1.json').read_bytes();assert sha(raw)==hits[0]
    rows=json.loads(raw)['body_rows'];assert [x[0] for x in rows]==NAMES
    bodies=[x[1] for x in rows];assert [len(b) for b in bodies]==LENGTHS
    assert sorted(set(itertools.chain.from_iterable(bodies)))==list(range(83))
    result=scan(83,bodies);result.update(source=source,input_sha256=hits[0],body_names=NAMES,body_lengths=LENGTHS)
    save(out,'result.json',result)
    save(out,'COMPLETION.json',{'status':result['status'],'result':pin(out/'result.json')})
    print(json.dumps({k:v for k,v in result.items() if k not in ('original_legal_pools','eligible_pools','L','forced_equality')}))
    print(json.dumps({'forced_components':len(result.get('forced_equality',{}).get('components',[]))}))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=('controls','actual'))
    {'controls':controls,'actual':actual}[p.parse_args().mode]()
