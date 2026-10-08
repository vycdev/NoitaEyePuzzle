"""Frozen synthetic controls; uses only deterministic generated data."""
import itertools, json, random, hashlib, platform, time
from pathlib import Path
from prefix_coordinate_dfs import AXES, search, transform, flatten, decode_all, literal_bruteforce

HERE=Path(__file__).resolve().parent
menu=json.loads((HERE/'frozen_menu.json').read_text())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def make_tiny():
    return [[(v//25,(v//5)%5,v%5) for i in range(L) for v in [(17*b+29*i+7*b*i+i*i)%125]] for b,L in enumerate(menu['tiny']['body_lengths'])]

def make_positive(seed,width,codebook_size=30):
    rng=random.Random(seed); lengths=menu['full_size_body_lengths']; n=sum(lengths)
    nb=n//width; alphabet=rng.sample(range(125),codebook_size)
    outputs=alphabet+[rng.choice(alphabet) for _ in range(nb*width-codebook_size)]
    rng.shuffle(outputs)
    stream=[rng.randrange(5) for _ in range(3*n)]
    for k in range(nb):
        g=3*width*k
        for j,v in enumerate(outputs[k*width:(k+1)*width]):
            a,b,c=v//25,(v//5)%5,v%5
            stream[g+j]=a; stream[g+width+j]=b; stream[g+2*width+j]=c
    # random planted body order and original-token axes
    order=list(range(8)); rng.shuffle(order)
    axes=[rng.randrange(6) for _ in range(8)]
    bodies=[None]*8; pos=0
    for bi in order:
        transformed=[tuple(stream[q:q+3]) for q in range(pos,pos+3*lengths[bi],3)]; pos+=3*lengths[bi]
        original=[]
        for tok in transformed:
            row=[0,0,0]
            for slot,src in enumerate(AXES[axes[bi]]): row[src]=tok[slot]
            original.append(tuple(row))
        bodies[bi]=original
    # Independent encoder check, reconstructing the planted transformed prefix.
    rebuilt=[]
    for bi in order: rebuilt.extend(flatten(transform(bodies[bi],AXES[axes[bi]])))
    got=decode_all(rebuilt,width)
    assert got==outputs
    # Prefix-union verification along planted path.
    pref=[]; decoded=set(); triples=[]
    for g in range(0,3*n,3*width):
        if g+3*width>3*n: break
        for j in range(width): triples.append((g+j,g+width+j,g+2*width+j))
    cur=0; prefix_support_sizes=[]
    for bi in order:
        pref.extend(flatten(transform(bodies[bi],AXES[axes[bi]])))
        while cur<len(triples) and triples[cur][2]<len(pref):
            q0,q1,q2=triples[cur]; decoded.add(pref[q0]*25+pref[q1]*5+pref[q2]); cur+=1
        prefix_support_sizes.append(len(decoded))
    assert max(prefix_support_sizes,default=0)<=30
    return bodies, {"planted_order":order,"planted_axes":axes,"prefix_support_sizes":prefix_support_sizes,"encoder_roundtrip":True,"outputs_support":len(set(outputs))}

def make_null(seed):
    rng=random.Random(seed); lengths=menu['full_size_body_lengths']
    vals=[rng.randrange(125) for _ in range(sum(lengths))]; bodies=[]; p=0
    for L in lengths:
        b=[]
        for v in vals[p:p+L]: b.append((v//25,(v//5)%5,v%5))
        bodies.append(b); p+=L
    return bodies

def main():
    frozen=json.loads((HERE/'STARTED.json').read_text())
    assert frozen["source_sha256"]==sha(HERE/'prefix_coordinate_dfs.py')
    assert frozen["menu_sha256"]==sha(HERE/'frozen_menu.json')
    assert frozen["controls_sha256"]==sha(HERE/'run_controls.py')
    assert frozen["design_sha256"]==sha(HERE/'DESIGN.md')
    result={"pins":frozen,"tiny":[],"full_positive":[],"iid_null":[]}
    tiny=make_tiny()
    for B in menu['tiny']['widths']:
        t=time.monotonic(); best,path,exists=literal_bruteforce(tiny,B,menu['tiny']['cap'])
        got=search(tiny,B,menu['tiny']['cap'],100000,30)
        assert got['status']!='CAPPED_UNKNOWN'
        assert (got['status']=='FULL_COORDINATE_WITNESS')==exists
        if exists:
            w=got['witness']; d=[]
            for bi,ai in zip(w['order'],w['axes']): d.extend(flatten(transform(tiny[bi],AXES[ai])))
            assert sorted(set(decode_all(d,B)))==w['support'] and len(w['support'])<=6
        result['tiny'].append({"width":B,"brute_min_support":best,"brute_exists_under_cap":exists,"dfs":got,"checked":True,"brute_seconds":time.monotonic()-t})
    for c in menu['positive_controls']:
        bodies,planted=make_positive(c['seed'],c['width'],c['output_codebook_size'])
        got=search(bodies,c['width'],menu['cap'],menu['node_cap_per_case'],menu['time_cap_seconds_per_case'])
        assert got['status']!='EXCLUDED_UNDER_CAP'
        result['full_positive'].append({"name":c['name'],"width":c['width'],"planted":planted,"dfs":got})
    for c in menu['iid_null_controls']:
        bodies=make_null(c['seed']); widths=[]
        for B in menu['full_size_widths']:
            widths.append({"width":B,"dfs":search(bodies,B,menu['cap'],menu['node_cap_per_case'],menu['time_cap_seconds_per_case'])})
        result['iid_null'].append({"name":c['name'],"seed":c['seed'],"widths":widths})
    (HERE/'CONTROL_RESULTS.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({"pins":frozen,"tiny":[(x['width'],x['brute_min_support'],x['dfs']['status']) for x in result['tiny']],"positive":[(x['name'],x['dfs']['status'],x['dfs']['stats']['nodes'],x['dfs']['elapsed_seconds']) for x in result['full_positive']],"nulls":[(x['name'],[(y['width'],y['dfs']['status'],y['dfs']['stats']['nodes']) for y in x['widths']]) for x in result['iid_null']]},indent=2))

if __name__=='__main__': main()
