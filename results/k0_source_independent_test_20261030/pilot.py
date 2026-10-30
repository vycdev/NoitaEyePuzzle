import collections
import itertools
import json
import random
import re
import subprocess
import sys
import time
from common import *
from scorer import *

LENGTHS=[98,102,117,101,136,123,118,119,113]
PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
SOURCES=['en','fi','iid','markov2','heavy']
BOOKS=None

def rng(*tags):
    return random.Random(int.from_bytes(hashlib.sha256(json.dumps([379000000,*tags],separators=(',',':')).encode()).digest(),'big'))

def lcp(x,y):
    return next((i for i,(a,b) in enumerate(zip(x,y)) if a!=b),min(len(x),len(y)))

def tree(S):return [lcp(x,y) for i,x in enumerate(S) for y in S[i+1:]]

def frame(pt,A,r):
    pair=[[0]*9 for _ in range(9)];z=0
    for i in range(9):
        for j in range(i+1,9):pair[i][j]=pair[j][i]=PREFIX[z];z+=1
    for t in range(25):
        done=set()
        for i in range(9):
            if i in done:continue
            parent=[j for j in range(9) if j==i or pair[i][j]>=t];done.update(parent)
            children=[];used=set()
            for j in parent:
                if j in used:continue
                child=[k for k in parent if k==j or pair[j][k]>t];used.update(child);children.append(child)
            letters=set()
            for child in children:
                a=pt[child[0]][t]
                if a in letters:a=r.choice([a for a in range(A) if a not in letters])
                letters.add(a)
                for j in child:pt[j][t]=a
    assert tree(pt)==PREFIX
    return pt

def books():
    global BOOKS
    if BOOKS is not None:return BOOKS
    spec=json.loads((ROOT/'results/fingerprint_catalogue_20261029/PROTOCOL.json').read_text())['source']['books'];BOOKS=[]
    for b in spec:
        p=ROOT/b['path'];assert pin(p)['sha256']==b['sha256']
        text=p.read_text();m=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',text,re.I)
        if m:text=text[m.end():]
        m=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',text,re.I)
        if m:text=text[:m.start()]
        alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÄÖÅ' if b['language']=='fi' else '')+' '
        text=re.sub('[^'+alphabet.strip()+']+',' ',text.upper()).strip()
        BOOKS.append(dict(**b,alphabet=alphabet,tokens=[alphabet.index(x) for x in text]))
    return BOOKS

def source(law,trial,ordinal):
    if law=='heavy':return None,None
    r=rng('source',law,trial);A=30 if law=='fi' or (law in ('iid','markov2') and ordinal%2) else 27
    if law in ('en','fi'):
        pool=[b for b in books() if b['language']==law];b=pool[ordinal%len(pool)]
        pt=[]
        for n in LENGTHS:
            start=r.randrange(len(b['tokens'])-n);pt.append(b['tokens'][start:start+n])
    elif law=='iid':pt=[[r.randrange(A) for _ in range(n)] for n in LENGTHS]
    else:
        # A fresh random order-2 table per group; concentrated independent Dirichlet rows.
        table=[r.choices(range(A),weights=[r.gammavariate(.25,1) for _ in range(A)],k=256) for _ in range(A*A)]
        pair=[[0]*9 for _ in range(9)];z=0
        for i in range(9):
            for j in range(i+1,9):pair[i][j]=pair[j][i]=PREFIX[z];z+=1
        pt=[[] for _ in range(9)]
        for t in range(max(LENGTHS)):
            active=[i for i in range(9) if t<LENGTHS[i]];done=set()
            for i in active:
                if i in done:continue
                parent=[j for j in active if j==i or pair[i][j]>=t];done.update(parent)
                children=[];used=set()
                for j in parent:
                    if j in used:continue
                    child=[k for k in parent if k==j or pair[j][k]>t];used.update(child);children.append(child)
                h=pt[i];row=table[h[-2]*A+h[-1]] if t>=2 else list(range(A))
                for attempt in range(10000):
                    letters=[r.choice(row) for _ in children]
                    if len(set(letters))==len(letters):break
                else:raise RuntimeError('Markov fork rejection cap')
                for child,a in zip(children,letters):
                    for j in child:pt[j].append(a)
        assert tree(pt)==PREFIX
        return pt,A
    return frame(pt,A,r),A

def scatter_codec(key,seq,decode=False):
    # Independent card-location update, unlike the inherited gather engine.
    n=len(key['deck']);read=key['read'];A=len(read);spare=min(set(range(n))-set(read))
    pos=[0]*n
    for site,face in enumerate(key['deck']):pos[face]=site
    inv=[]
    for u in key['actions']:
        ui=[0]*n
        for site,old in enumerate(u):ui[old]=site
        inv.append(ui)
    out=[];history=[];last=None;guards=0
    for v in seq:
        chart=list(range(n))
        if key['H']:
            for a in range(A):chart[read[(sum(history)-a)%A]]=read[a]
        loc=[chart[p] for p in pos]
        if last is not None and loc[last] in read:
            other=loc.index(spare);loc[last],loc[other]=loc[other],loc[last];guards+=1
        if decode:a=read.index(loc[v]);face=v
        else:a=v;face=loc.index(read[a])
        assert face!=last
        out.append(a if decode else face);last=face
        pos=[inv[a][p] for p in pos]
        if key['H']:history=(history+[a])[-key['H']:]
    return out,guards

def validate_packet(q):
    assert len(q['S'])==len(q['pt'])==9
    assert list(map(len,q['S']))==LENGTHS and tree(q['S'])==tree(q['pt'])==PREFIX
    k=q['key'];assert sorted(k['deck'])==list(range(83));read=k['read'];assert len(set(read))==len(read)
    for a,u in enumerate(k['actions']):
        assert sorted(u)==list(range(83)) and all(u[p]!=read[a] for p in read)
    ticks=0
    for pt,c,tr in zip(q['pt'],q['S'],q['trace']):
        enc,g=scatter_codec(k,pt);dec,g2=scatter_codec(k,c,True)
        assert enc==c and dec==pt and g==g2==tr['guards']
        assert all(x!=y for x,y in zip(c,c[1:]));ticks+=len(c)
    return ticks

def run_worker(name,jobs):
    src=G/(name+'_jobs.json');dst=G/(name+'_packets.jsonl')
    with src.open('x') as f:json.dump(jobs,f);f.write('\n')
    with (G/(name+'.log')).open('x') as log:
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'worker.cjs'),str(src),str(dst),str(time.time()+1800)],stdout=log,stderr=log,check=True,timeout=1800,env={**os.environ,'NOITA_DATA_ROOT':str(ROOT),'EDIT_NAMESPACE':'271000000','TMPDIR':str(G/'tmp'),'XDG_CACHE_HOME':str(G/'cache')})
    return dst

def parse_packets(path,phase):
    records=[];ticks=0;missing=0
    with path.open() as f:
        for line in f:
            q=json.loads(line);ticks+=validate_packet(q);v=score(q['S']);missing+=any(x is None for x in v)
            records.append({k:q[k] for k in ('trial','source','prior','family','phase')}|dict(values=v,source_hash=q['source_hash'],key_hash=q['key_hash']))
    out=G/(phase+'_scores.json')
    with out.open('x') as f:json.dump(records,f);f.write('\n')
    return records,dict(packets=len(records),independent_encode_decode_ticks=2*ticks,missing_third_face=missing,packets_pin=pin(path),scores_pin=pin(out))

def interval(k,n):
    from scipy.stats import beta
    return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]

def finish(cal,ev):
    calibration=[[r['values'][j] for r in cal if r['values'][j] is not None] for j in range(3)]
    regions=[region(v) for v in calibration]
    candidates=[]
    for j in range(3):
        cells=[];contrasts=[]
        for s in SOURCES:
            for prior in (4,8):
                rows=[r for r in ev if r['family']=='K0' and r['source']==s and r['prior']==prior]
                valid=[r['values'][j] for r in rows if r['values'][j] is not None];accepted=sum(not outside(v,regions[j]) for v in valid)
                cells.append(dict(source=s,prior=prior,n=len(valid),accepted=accepted,rate=accepted/len(valid),exact_95_interval=interval(accepted,len(valid))))
        for fam in ('LF4','LF3','TB3'):
            for s in ('en','fi'):
                rows=[r for r in ev if r['family']==fam and r['source']==s]
                valid=[r['values'][j] for r in rows if r['values'][j] is not None];rejected=sum(outside(v,regions[j]) for v in valid)
                contrasts.append(dict(family=fam,source=s,n=len(valid),rejected=rejected,rate=rejected/len(valid),exact_95_interval=interval(rejected,len(valid))))
        pooled=[]
        for fam in ('LF4','LF3','TB3'):
            rows=[x for x in contrasts if x['family']==fam];n=sum(x['n'] for x in rows);k=sum(x['rejected'] for x in rows)
            pooled.append(dict(family=fam,n=n,rejected=k,rate=k/n,exact_95_interval=interval(k,n)))
        power=max(x['rate'] for x in pooled);spread=max(x['rate'] for x in cells)-min(x['rate'] for x in cells)
        candidates.append(dict(name=f'T{j+1}',region=regions[j],pivotality_spread=spread,pivotality_pass=spread<=.10,power=power,power_pass=power>=.80,cells=cells,contrasts=contrasts,pooled_contrasts=pooled))
    selected=[c['name'] for c in candidates if c['pivotality_pass'] and c['power_pass']][:2]
    result=dict(verdict=final_verdict(candidates),candidates=candidates,selected=selected,Eye_read=False,calibration_n=len(cal),evaluation_n=len(ev),abstentions=sum(any(v is None for v in r['values']) for r in cal+ev))
    return result

def rehearsal():
    clock('stage2 serialized rehearsal before any fresh group')
    # Physical carrier, fixed arrays and artificial tokens, no source/key draw.
    A=27;D=list(range(83));S=[(i+A)%83 for i in range(83)]
    fixture_key=dict(deck=D,read=list(range(A)),S=S,actions=[S]*A,regionF=list(range(41)),regionN=list(range(41,83)))
    pt=frame([[(t*t+i*7)%A for t in range(n)] for i,n in enumerate(LENGTHS)],A,rng('artificial-framing'))
    jobs=[dict(trial=379000000+i,source='artificial',A=A,pt=pt,prior=8,fixture_key=fixture_key,family=f,phase='rehearsal') for i,f in enumerate(('K0','LF4','LF3','TB3'))]
    tag=sys.argv[2] if len(sys.argv)>2 else 'rehearsal'
    packet_path=run_worker(tag,jobs);records,audit=parse_packets(packet_path,tag)
    # End-to-end serialized scoring/region/finalizer/report, including each verdict.
    checks=[]
    fixtures=[([],None,None,None,'NO_PIVOT'),([dict(pivotality_spread=.25,power=1)],None,None,None,'NOT_PIVOTAL'),([dict(pivotality_spread=0,power=0)],None,None,None,'UNPOWERED'),([dict(pivotality_spread=0,power=1)],None,None,None,'SELECTED'),([dict(pivotality_spread=0,power=1)],[0],[50],[[i for i in range(100)]],'K0_CONSISTENT'),([dict(pivotality_spread=0,power=1)],[0],[200],[[i for i in range(100)]],'K0_REJECTED')]
    for i,(cs,sel,v,ca,expected) in enumerate(fixtures):
        p=G/f'{tag}_branch_{i}.json';p.write_text(json.dumps(dict(candidates=cs,selected=sel,values=v,calibration=ca)))
        q=json.loads(p.read_text());actual=final_verdict(**q);assert actual==expected
        result=dict(verdict=actual,selected=[],candidates=[]);report=render(result)
        p=G/f'{tag}_branch_{i}_report.txt';p.write_text(report);assert p.read_text().startswith('Verdict: '+expected)
        checks.append(expected)
    # Every ordering rank and label-orbit count; all 83*82*81 injections.
    ranks=collections.Counter()
    for triple in itertools.permutations(range(83),3):ranks[score([list(triple)])[2]]+=1
    assert len(set(ranks.values()))==1 and sum(ranks.values())==83*82*81
    assert region([0,1]*160)==[0.,1.] and region(list(range(6))*64)==[0.,5.]
    assert final_verdict([dict(pivotality_spread=0,power=1)],selected=[0,1],values=[200,50],calibration=[list(range(100))]*2)=='K0_REJECTED'
    # Actual whole-cell aggregation/finalization/report, using explicit scalar
    # instrument carriers. These are not physical family-power measurements.
    aggregate_branches=[]
    for mode in ('UNPOWERED','NOT_PIVOTAL','SELECTED'):
        ca=[dict(values=[40,0,2] if mode=='NOT_PIVOTAL' else [i%83,i%2,i%6]) for i in range(320)]
        ev=[]
        for law in SOURCES:
            for prior in (4,8):
                for i in range(8):
                    v=[40,0,2]
                    if mode=='NOT_PIVOTAL' and law=='en' and prior==4:v=[50,1,3]
                    ev.append(dict(family='K0',source=law,prior=prior,values=v))
        for fam in ('LF4','LF3','TB3'):
            for law in ('en','fi'):
                for i in range(8):ev.append(dict(family=fam,source=law,prior=8,values=[200,0,2] if mode=='SELECTED' else [40,0,2]))
        path=G/f'{tag}_aggregate_{mode}.json';path.write_text(json.dumps(dict(cal=ca,ev=ev)))
        x=json.loads(path.read_text());z=finish(**x);assert z['verdict']==mode
        rendered=render(z);path=G/f'{tag}_aggregate_{mode}.txt';path.write_text(rendered);assert path.read_text()==rendered
        aggregate_branches.append(mode)
    # Semantic corruption is rejected by the actual validator, including rehashed data.
    q=json.loads(packet_path.read_text().splitlines()[0]);bad=json.loads(json.dumps(q));bad['S'][0][3]=bad['S'][0][2]
    try:validate_packet(bad)
    except (AssertionError,ValueError):pass
    else:raise AssertionError('semantic corruption accepted')
    save(tag.upper()+'_REHEARSAL.json',dict(status='PASS',physical=audit,verdict_branches=checks,whole_cell_aggregate_branches=aggregate_branches,label_injections=sum(ranks.values()),T3_rank_counts=dict(ranks),rehashed_corruption_rejected=True))
    clock('stage2 rehearsal checkpoint')

def plans(phase,base,n):
    jobs=[];ordinal=0
    for s in SOURCES:
        for prior in (4,8):
            for t in range(n):
                trial=base+ordinal;ordinal+=1
                # Exact heavy source book indexing, balanced EN/FI in every cell.
                if s=='heavy':
                    target=t%2
                    while int(trial%9>=3)!=target:trial+=10000
                    # Preserve disjoint trial IDs despite the book selector.
                    trial+=1000000*(t+1)
                    while int(trial%9>=3)!=target:trial+=10000
                pt,A=source(s,trial,t);jobs.append(dict(phase=phase,trial=trial,source=s,prior=prior,family='K0',pt=pt,A=A))
    if phase=='evaluation':
        for fam in ('LF4','LF3','TB3'):
            for s in ('en','fi'):
                for t in range(8):
                    trial=379300000+ordinal;ordinal+=1;pt,A=source(s,trial,t)
                    jobs.append(dict(phase=phase,trial=trial,source=s,prior=8 if fam!='TB3' else 16,family=fam,pt=pt,A=A))
    assert len({q['trial'] for q in jobs})==len(jobs)
    return jobs

def main():
    if sys.argv[1]=='rehearsal':rehearsal();return
    clock('stage2 fresh pooled calibration before')
    for q in json.loads((O/'PILOT_SEAL.json').read_text())['files']:assert pin(ROOT/q['path'])==q
    cal_path=run_worker('calibration',plans('calibration',379100000,32));cal,ca=parse_packets(cal_path,'calibration')
    frozen_regions=[region([r['values'][j] for r in cal if r['values'][j] is not None]) for j in range(3)]
    save('REGIONS_FROZEN.json',dict(regions=frozen_regions,calibration=ca,code_seal=pin(O/'PILOT_SEAL.json')))
    clock('stage2 calibration checkpoint; regions frozen before evaluation')
    ev_path=run_worker('evaluation',plans('evaluation',379200000,8));ev,ea=parse_packets(ev_path,'evaluation')
    assert not ({r['trial'] for r in cal}&{r['trial'] for r in ev})
    result=finish(cal,ev);assert [c['region'] for c in result['candidates']]==frozen_regions
    save('PILOT.json',result);save('PILOT_AUDIT.json',dict(calibration=ca,evaluation=ea,regions_sealed_before_evaluation=True,disjoint_trials=True))
    with (O/'PILOT_SUMMARY.txt').open('x') as f:f.write(render(result))
    clock('stage2 checkpoint; mandatory stop if no selected statistic')
    print(render(result),flush=True)

if __name__=='__main__':main()
