"""Follow-up 3. Exact capacity and finite affine checks."""
from model import *
import subprocess
import decision as D
from itertools import combinations
from collections import Counter

def oracle(single,rows):
    # Store every realized subset of small missing sets after applying each
    # affine permutation, deleting singletons directly. No representative.
    seen={}
    best=-1
    for a,b,holes in rows:
        possible=set()
        for u in UNITS:
            xs=[u*x for x in holes]
            for t in range(82):
                sub=sorted({(x+t)%82 for x in xs}-single)
                for k in range(max(1,best+1),len(sub)+1):
                    possible.update(combinations(sub,k))
        for sub in possible:
            if any(math.gcd(a*d-b*c,82)==1 for c,d in seen.get(sub,())):
                best=max(best,len(sub))
            seen.setdefault(sub,[]).append((a,b))
    return best

def control():
    r=rng('holes')
    cases=[]
    for i in range(16):
        n=2+i%4
        x=r.sample(range(82),n)
        y=[(35*v+9)%82 for v in x]
        rows=[(2,41,x),(4,41,x),(41,2,y),(1,1,r.sample(range(82),n))]
        if i%4==2: rows[2]=(1,41,y)
        if i%4==3: rows[2]=(41,2,r.sample(range(82),n+1))
        cases.append((set(r.sample(range(82),[0,5,68,80][i//4])),rows))
    cases.extend([(set(range(82))-{0,1},[(2,41,[0,41]),(41,2,[0,41])]),
                  (set(),[(2,41,[1,7,9]),(4,41,[1,7,9])])])
    answer=[oracle(s,b) for s,b in cases]
    assert answer[-2:]==[1,-1]
    packet=[]
    for single,bank in cases:
        packet.append(str(len(bank)))
        for a,b,x in [(0,0,single)]+bank:
            packet.append(' '.join(map(str,[a,b,len(x),*x])))
    data=subprocess.check_output([G/'holes','test'],input='\n'.join(packet).encode())
    assert answer==list(map(int,data.split()))
    # Cross-check minimum against the unrestricted choice of affine offsets
    # in tiny.py including nontrivial singular and odd-end cases.
    import tiny
    small=[tiny.tiny(m) for m in (6,10)]
    assert small==json.loads((R/'controls.json').read_bytes(),object_hook=lambda d:{
        (int(k) if k.isdigit() else k):v for k,v in d.items()})['tiny']
    save('hole_check.json',dict(affine=answer,child_s=D.child()))

def solve(zs):
    blob='\n'.join(' '.join(map(str,[len(z)]+z)) for z in zs)
    out=subprocess.check_output([G/'holes'],input=blob.encode()).split()
    hist=list(map(int,out[3:]))
    assert sum(hist)==847224
    return dict(minimum=int(out[0]),holes=hist),np.array(list(map(float,out[1:3])))

def totals(kind):
    first,second,third=[json.loads((R/(prefix+kind+'.json')).read_bytes())
                        for prefix in ('','single_','phase_')]
    return (np.array(first['native_cpu_s'])+first['timing']['cpu_s']+second['cpu_s']+
            np.array(second['join_cpu_s'])+np.array(second['scan_cpu_s'])+
            third['cpu_s']+np.array(third['phase_cpu_s']))

def campaign(kind):
    start=time.perf_counter()
    prev=totals(kind)
    limit=1800 if kind=='eyes' else 600
    results={}
    timing=np.zeros(2)
    for tag,msgs,order,perm in packets(kind):
        cases={}
        for cell in CELLS:
            B=[cell.deck[i] for i in order]+cell.deck[74:]
            zs,bars=trace(cell,B,msgs)
            if bars:
                cases[cell.tag]=None
                continue
            result,cpu=solve(zs)
            timing+=cpu
            cases[cell.tag]=result
            if max(prev+timing)+time.process_time()>limit-3: raise TimeoutError
        results[tag]=cases
        print(tag,Counter(c['minimum'] for c in cases.values() if c),timing,
              'total',prev+timing+time.process_time(),flush=True)
    save('hole_'+kind+'.json',dict(trials=results,hole_cpu_s=timing.tolist(),child_s=D.child(),**timed(start)))

if __name__=='__main__':
    if sys.argv[1]=='control': control()
    else:
        assert sys.argv[1] in ('eyes','comparisons')
        campaign(sys.argv[1])
