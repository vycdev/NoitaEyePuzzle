"""Narrow synthetic diagnostic: all-prefix tiny bound audit + four endpoint runs."""
import itertools,json,random,hashlib,platform
from pathlib import Path
from domain_bound_coordinate_dfs import AXES,SIDE_SCHEDULE,transform,flat,literal_decode,search,domain_lower_bound

HERE=Path(__file__).resolve().parent; MENU=json.loads((HERE/'frozen_menu.json').read_text())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def digits(v): return (v//25,(v//5)%5,v%5)
def tiny_bodies(): return [[digits((17*b+29*i+7*b*i+i*i)%125) for i in range(L)] for b,L in enumerate(MENU['tiny']['body_lengths'])]

def audit_all_prefixes(bodies,width):
    n=sum(map(len,bodies)); total=3*n; triples=[]
    for g in range(0,total,3*width):
        if g+3*width>total: break
        for j in range(width): triples.append((g+j,g+width+j,g+2*width+j))
    mins={}
    for order in itertools.permutations(range(len(bodies))):
        for axes in itertools.product(range(6),repeat=len(bodies)):
            stream=[]
            for bi in order: stream.extend(flat(transform(bodies[bi],AXES[axes[bi]])))
            full_min=len(set(literal_decode(stream,width)))
            li=0;ri=len(order)-1; path=[]
            for depth,side in enumerate(SIDE_SCHEDULE[:len(bodies)]):
                if side=='L': bi=order[li];li+=1
                else: bi=order[ri];ri-=1
                path.append((bi,axes[bi])); key=tuple(path)
                mins[key]=min(mins.get(key,126),full_min)
    mins[()]=min(mins.values())
    checked=0; slack_max=0; strict=0
    for path,mincomp in mins.items():
        digits_at=[-1]*total; left=0; right=total; decoded=0; support=0
        for depth,(bi,ai) in enumerate(path):
            seq=flat(transform(bodies[bi],AXES[ai])); side=SIDE_SCHEDULE[depth]
            if side=='L': nl=left+len(seq);nr=right;start=left
            else: nl=left;nr=right-len(seq);start=nr
            digits_at[start:start+len(seq)]=seq
            for ti,(q0,q1,q2) in enumerate(triples):
                bit=1<<ti
                if decoded&bit: continue
                if all(q<nl or q>=nr for q in (q0,q1,q2)):
                    support|=1<<(25*digits_at[q0]+5*digits_at[q1]+digits_at[q2]);decoded|=bit
            left,right=nl,nr
        lb=domain_lower_bound(triples,digits_at,left,right,decoded,support)
        assert lb<=mincomp,(width,path,lb,mincomp)
        checked+=1;strict+=lb<mincomp;slack_max=max(slack_max,mincomp-lb)
    return {'prefix_states_checked':checked,'strictly_below_exact_completion_min':strict,'maximum_slack':slack_max,'sound':True}

def positive(seed,width):
    rng=random.Random(seed); lengths=MENU['body_lengths']; n=sum(lengths); nb=n//width
    code=rng.sample(range(125),MENU['positive_codebook_size']); outputs=code+[rng.choice(code) for _ in range(nb*width-len(code))];rng.shuffle(outputs)
    stream=[rng.randrange(5) for _ in range(3*n)]
    for k in range(nb):
        g=3*width*k
        for j,v in enumerate(outputs[k*width:(k+1)*width]):stream[g+j]=v//25;stream[g+width+j]=(v//5)%5;stream[g+2*width+j]=v%5
    order=list(range(8));rng.shuffle(order);axes=[rng.randrange(6) for _ in range(8)];bodies=[None]*8;pos=0
    for bi in order:
        toks=[tuple(stream[q:q+3]) for q in range(pos,pos+3*lengths[bi],3)];pos+=3*lengths[bi]
        original=[]
        for tok in toks:
            row=[0,0,0]
            for slot,src in enumerate(AXES[axes[bi]]):row[src]=tok[slot]
            original.append(tuple(row))
        bodies[bi]=original
    rebuilt=[]
    for bi in order:rebuilt.extend(flat(transform(bodies[bi],AXES[axes[bi]])))
    assert literal_decode(rebuilt,width)==outputs
    return bodies,{'order':order,'axes_by_body':axes,'roundtrip':True,'planted_support':len(set(outputs))}

def null(seed):
    rng=random.Random(seed); vals=[rng.randrange(125) for _ in range(sum(MENU['body_lengths']))];out=[];p=0
    for L in MENU['body_lengths']:out.append([digits(v) for v in vals[p:p+L]]);p+=L
    return out

def main():
    pins={'source_sha256':sha(HERE/'domain_bound_coordinate_dfs.py'),'menu_sha256':sha(HERE/'frozen_menu.json'),
          'controls_sha256':sha(HERE/'run_pilot.py'),'python':platform.python_version(),'frozen_before_pilot':True}
    assert json.loads((HERE/'STARTED.json').read_text())==pins
    tiny=tiny_bodies(); audit=[{'width':B,**audit_all_prefixes(tiny,B)} for B in MENU['tiny']['widths']]
    positives=[]; nulls=[]
    for B in MENU['pilot_widths']:
        posbody,planted=positive(MENU['positive_seeds'][str(B)],B)
        ps=search(posbody,B,30,MENU['node_cap_per_case'],MENU['time_cap_seconds_per_case'])
        assert ps['status']!='EXCLUDED_UNDER_CAP'
        nullbody=null(MENU['null_seed'])
        ns=search(nullbody,B,30,MENU['node_cap_per_case'],MENU['time_cap_seconds_per_case'])
        positives.append({'width':B,'planted':planted,'search':ps})
        nulls.append({'width':B,'seed':MENU['null_seed'],'search':ns})
    out={'pins':pins,'tiny_prefix_audit':audit,'positives':positives,'matched_nulls':nulls}
    (HERE/'PILOT_RESULTS.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({'pins':pins,'audit':audit,'positives':[(x['width'],x['search']['status'],x['search']['stats']) for x in positives],
        'nulls':[(x['width'],x['search']['status'],x['search']['stats']) for x in nulls]},indent=2))
if __name__=='__main__':main()
