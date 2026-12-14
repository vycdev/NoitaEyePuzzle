"""Run from repository root with python3 -B. Compile position.cpp first."""
from pathlib import Path
import os, collections, csv, json, random, sys, time, subprocess, hashlib
sys.path.insert(0,'scripts')
import noita_native_rng as ref
from sources import R,G

P=ref.M
TARGET=234899046
rng=random.Random(67420261214)
TARGETS=[TARGET]+[rng.randrange(1,P) for _ in range(999)]
TEMPLES=[(a['x'],a['y']) for a in json.loads((G/'temple-locations.json').read_text())]
with open('results/eye_placement_trace_20261025/EXAMPLE_LOCATIONS.csv') as f:
    EYES=[(int(a['x']),int(a['y'])) for a in sorted(csv.DictReader(f),key=lambda a:a['id'])
          if a['build']=='current' and a['seed']=='1249563923']
B=[(0,0),(1,2)]+TEMPLES+EYES
assert len(set(B))==len(B)==18

def controls():
    t0=time.monotonic()
    v=json.loads(Path('results/native_rng_source_20261016/CONTROL.json').read_text())['checks']
    rows=[r for r in v if r['kind'] in ('published_state','published_draws')]
    rand=random.Random(674)
    pts=[(r['ws'],r['x'],r['y']) for r in rows]+[(rand.getrandbits(32),rand.randint(-55000,55000),rand.randint(-20000,20000)) for _ in range(10000)]
    for w in [0,1,P-1,P,P+1,2*P,2*P+1]:
        for dx in [-2,-1,0,1,2]:
            pts.append((w,dx-((w^0x93262e6f)&4095),-842))
    payload=''.join('%s %s %s\n'%pt for pt in pts)
    got=subprocess.check_output([G/'position','vectors'],input=payload,text=True).splitlines()
    assert len(got)==len(pts)
    for i,((w,x,y),line) in enumerate(zip(pts,got)):
        g,s,*draws=map(int,line.split())
        rr=ref.NativeRng(w,x,y)
        assert s==rr.state
        if i<len(rows):
            assert rows[i]['expected']==(s if rows[i]['kind']=='published_state' else draws)
    planted=[]
    for i,d in enumerate([0,9,10]):
        pt=pts[30+i]
        s=ref.seed_state(*pt)
        planted.append(s*pow(16807,d,P)%P)
    for mode in ['small','large']:
        tests=[(i,x,y,w,w+1) for i,(w,x,y) in enumerate(pts[30:33])]
        out=run('test',tests,planted,mode,write=False)
        assert sorted((h[0],h[1],h[-1]) for h in out['hits'])==[(0,0,0),(1,1,9)]
    result=dict(published_rows=len(rows),state_checks=len(got),checks='pass',planted=[0,9],rejected=[10],seconds=time.monotonic()-t0)
    print(result,flush=True)
    (R/'controls.json').write_text(json.dumps(result,indent=2)+'\n')

def run(name,rows,targets,mode,write=True,length=10):
    t0=time.monotonic()
    inputs=f'{len(targets)} {length}\n'+' '.join(map(str,targets))+'\n'+''.join(' '.join(map(str,r))+'\n' for r in rows)
    out=G/(name+'.log')
    with out.open('w') as f:
        subprocess.run([G/'position',mode],input=inputs,text=True,stdout=f,check=True)
    elapsed=time.monotonic()-t0
    hits=[];done=[]
    count=collections.Counter()
    for line in out.read_text().splitlines():
        kind,*fields=line.split()
        vals=list(map(int,fields))
        if kind=='hit':
            tag,q,w,x,y,s,d=vals
            assert ref.seed_state(w,x,y)==s
            for _ in range(d): s=ref.step(s)
            assert s==targets[q] and 0<=d<length
            hits.append(vals)
        else:
            assert kind=='row'
            tag,x,y,lo,hi,checksum=vals
            count[tag]+=hi-lo
            done.append(tuple(vals[:-1]))
    assert done==rows
    counts=[0]*len(targets)
    for h in hits: counts[h[1]]+=1
    n=sum(count.values())
    result=dict(name=name,inputs=n,by_tag=dict(count),distance_count=length,upper=min(1,length*n/(P-1)),
                targets=targets,hit_fields=['tag','target_id','world','x','y','state','d'],hits=hits,counts=counts,
                null_any=sum(c>0 for c in counts[1:]),p_any=(1+sum((c>0)>=(counts[0]>0) for c in counts[1:]))/len(targets),
                log_bytes=out.stat().st_size,log_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),seconds=elapsed)
    if write:
        (R/(name+'.json')).write_text(json.dumps(result,separators=(',',':'))+'\n')
        print(name,n,elapsed,counts[:10],result['null_any'],flush=True)
    return result

def main():
    controls()
    a=[(0,x,y,0,4096) for x in range(-16,17) for y in range(-16,17)]
    a.extend((1,x,y,0,65536) for x,y in TEMPLES)
    for i in range(70):
        for j in range(48):
            a.append((2,i,j,0,256))
            for side in (-1,1):
                a.append((3+int(side>0),side*35840+512*i-17920+48,512*j-7168+64,0,256))
    run('primary',a,TARGETS,'large')
    pilot=run('pilot',[(0,0,0,0,2**24)],TARGETS[:10],'small')
    full=not os.getenv('W674_REPLAY') and pilot['seconds']*256*len(B)<2100
    run('broad',[(i,x,y,0,2**32 if full else 2**24) for i,(x,y) in enumerate(B)],TARGETS[:10],'small')

if __name__=='__main__': main()
