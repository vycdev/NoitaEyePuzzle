"""Reconstruct the masks from one public array and a published historical delta."""
from inverse import preimages
from positions import ref,R,G,P,TARGETS,json,hashlib,subprocess,csv,collections
from pathlib import Path
import os,ast,random
DIR=Path('results/eye_placement_trace_20261025')
def masks():
    info=json.loads((DIR/'MAP_AND_COMMUNITY.json').read_text())
    b=(G/'lymmsbinoculars.py').read_bytes()
    assert hashlib.sha256(b.replace(b'\n',b'\r\n')).hexdigest()==info['original_tool']['sha256']
    [arr]=[ast.literal_eval(st.value.args[0]) for st in ast.parse(b).body
           if isinstance(st,ast.Assign) and getattr(st.targets[0],'id',None)=='map_ng']
    base=sum(arr,[])
    for archive in info['archives']:
        m=base.copy()
        for delta in archive['original_mask_differences']:
            idx=70*delta['y']+delta['x']
            assert m[idx]==delta['original_mask']
            m[idx]=delta['reconstruction']
        assert hashlib.sha256(bytes(m)).hexdigest()==archive['mask_sha256']
        yield m

def locations(w,mask):
    z=w^0xe4bc7e0
    s=ref.step(z if z<P else z//2)
    result={}
    for k in range(5):
        for _ in range(1000):
            s=ref.step(s);i=int(s*ref.SCALE*70)
            s=ref.step(s);j=int(s*ref.SCALE*48)
            if mask[j*70+i]:
                for b in range(1+(k<4)):
                    result[2*k+b]=(35840*(-1)**b+512*i-17920+48,512*j-7168+64)
                break
    return result

def run(name,ranges,controls=False):
    a,b=list(masks())
    targets=TARGETS[:10]
    raw=preimages(targets)
    inputs=' '.join(str(x+2*y) for x,y in zip(a,b))+'\n'+str(len(raw))+'\n'+' '.join(map(str,sorted(raw)))+'\n'
    inputs+=''.join('%s %s\n'%r for r in ranges)
    path=G/(name+'.log')
    with path.open('w') as f:
        subprocess.run([G/'coupled'],input=inputs,stdout=f,text=True,check=True,timeout=2700)
    actual=collections.defaultdict(dict)
    hits=[];done=[]
    for ln in path.read_text().splitlines():
        cmd,*vs=ln.split()
        if cmd=='done':
            done.append([*map(int,vs[:-1]),float(vs[-1])])
            continue
        w,x,y,m0,m1,g=map(int,vs)
        for group,idx in enumerate([m0,m1]):
            if idx!=-1:
                assert idx not in actual[w,group]
                actual[w,group][idx]=x,y
        r=ref.seed_state(w,x,y)
        assert r==ref.seed_map(g)*pow(16807,1+w%4,P)%P
        if not controls:
            for d in range(10):
                s=pow(16807,d,P)*r%P
                if s in targets:
                    hits.append([targets.index(s),w,x,y,m0,m1,r,d])
    assert [tuple(r[:2]) for r in done]==ranges
    for (w,group),data in actual.items():
        loc=locations(w,[a,b][group])
        assert all(loc[k]==v for k,v in data.items())
        if controls: assert loc==data
    if controls:
        with (DIR/'EXAMPLE_LOCATIONS.csv').open() as f:
            examples=list(csv.DictReader(f))
        for row in examples:
            assert actual[int(row['seed']),int(row['build']=='current')][int(row['id'])]==(int(row['x']),int(row['y']))
        assert len(actual)==len(ranges)*2
        print(len(examples),'published placements matched')
    totals=[sum(r[i] for r in done) for i in range(2,7)]
    counts=[]
    for q in range(10):
        counts.append(len({(w,idx) for tid,w,x,y,m0,m1,s,d in hits if tid==q for idx in (m0,m1) if idx!=-1}))
    print(name,len(done),totals,counts,flush=True)
    stats=dict(totals=totals,fields=['attempts','calls','positions','absent','seconds'],rows=done,
               hits=hits,hit_fields=['target_id','world','x','y','oct_id','current_id','state','d'],world_slot_counts=counts,
               sha256=hashlib.sha256(path.read_bytes()).hexdigest(),bytes=path.stat().st_size)
    (R/(name+'.json')).write_text(json.dumps(stats,separators=(',',':'))+'\n')
    return totals[-1]

def main():
    rng=random.Random(674)
    worlds=[0,1,P,123,1249563923,1907636255,2147483648,239847392,4294967295]+[rng.getrandbits(32) for _ in range(200)]
    run('placement_controls',[(w,w+1) for w in worlds],True)
    pilot=run('coupled_pilot',[(0,2**20)])
    top=2**32 if not os.getenv('W674_REPLAY') and pilot*4096<2400 else 2**30
    print('top',top,flush=True)
    run('coupled',[(2**20,2**24)]+[(lo,lo+2**24) for lo in range(2**24,top,2**24)])

if __name__=='__main__': main()
