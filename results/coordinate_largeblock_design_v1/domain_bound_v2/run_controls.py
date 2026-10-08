"""Frozen synthetic-only exhaustive and calibration controls."""
import itertools,json,random,hashlib,platform,time
from pathlib import Path
from domain_bound_coordinate_dfs import AXES,SIDE_SCHEDULE,transform,flat,literal_decode,search,domain_lower_bound

HERE=Path(__file__).resolve().parent
MENU=json.loads((HERE/'frozen_menu.json').read_text())
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def digits(v): return (v//25,(v//5)%5,v%5)

def tiny_bodies():
    return [[digits((17*b+29*i+7*b*i+i*i)%125) for i in range(L)] for b,L in enumerate(MENU['tiny']['body_lengths'])]

def brute_tiny(bodies,width):
    best=126; terminals=0
    for order in itertools.permutations(range(len(bodies))):
        for axes in itertools.product(range(6),repeat=len(bodies)):
            stream=[]
            for bi,ai in zip(order,axes):
                # Independent literal transform, stream assembly and block loops.
                for token in bodies[bi]:
                    stream.extend([token[AXES[ai][0]],token[AXES[ai][1]],token[AXES[ai][2]]])
            support=set()
            for block in range(len(stream)//(3*width)):
                start=block*3*width
                for col in range(width): support.add(stream[start+col]*25+stream[start+width+col]*5+stream[start+2*width+col])
            best=min(best,len(support)); terminals+=1
    return best,terminals

def audit_all_tiny_prefixes(bodies,width):
    """Check every DFS prefix against the exact minimum over all its completions."""
    n=sum(map(len,bodies)); total=3*n; triples=[]
    for g in range(0,total,3*width):
        if g+3*width>total: break
        for j in range(width): triples.append((g+j,g+width+j,g+2*width+j))
    minimums={}
    for order in itertools.permutations(range(len(bodies))):
        for axes in itertools.product(range(6),repeat=len(bodies)):
            stream=[]
            for bi in order: stream.extend(flat(transform(bodies[bi],AXES[axes[bi]])))
            full_support=len(set(literal_decode(stream,width)))
            left_i=0; right_i=len(order)-1; path=[]
            for depth,side in enumerate(SIDE_SCHEDULE[:len(bodies)]):
                if side=='L': bi=order[left_i]; left_i+=1
                else: bi=order[right_i]; right_i-=1
                path.append((bi,axes[bi]))
                key=tuple(path); minimums[key]=min(minimums.get(key,126),full_support)
    minimums[()]=min(minimums.values())
    checks=0; strict=0; max_gap=0
    for key,min_completion in minimums.items():
        digits=[-1]*total; left=0; right=total; decoded=0; support=0
        for depth,(bi,ai) in enumerate(key):
            seq=flat(transform(bodies[bi],AXES[ai])); side=SIDE_SCHEDULE[depth]
            if side=='L': nl=left+len(seq); nr=right; start=left
            else: nl=left; nr=right-len(seq); start=nr
            digits[start:start+len(seq)]=seq
            for ti,(q0,q1,q2) in enumerate(triples):
                bit=1<<ti
                if decoded&bit: continue
                if all(q<nl or q>=nr for q in (q0,q1,q2)):
                    support|=1<<(25*digits[q0]+5*digits[q1]+digits[q2]); decoded|=bit
            left,right=nl,nr
        lb=domain_lower_bound(triples,digits,left,right,decoded,support)
        assert lb<=min_completion,(width,key,lb,min_completion)
        checks+=1; strict+=lb<min_completion; max_gap=max(max_gap,min_completion-lb)
    return {'prefix_states_checked':checks,'strictly_below_completion_min':strict,'max_slack':max_gap,'sound':True}

def positive(seed,width):
    rng=random.Random(seed); lengths=MENU['body_lengths']; n=sum(lengths); blocks=n//width
    codebook=rng.sample(range(125),MENU['positive_codebook_size'])
    outputs=codebook+[rng.choice(codebook) for _ in range(blocks*width-len(codebook))]; rng.shuffle(outputs)
    stream=[rng.randrange(5) for _ in range(3*n)]
    for k in range(blocks):
        g=3*width*k
        for j,v in enumerate(outputs[k*width:(k+1)*width]):
            stream[g+j]=v//25; stream[g+width+j]=(v//5)%5; stream[g+2*width+j]=v%5
    order=list(range(8)); rng.shuffle(order); axes=[rng.randrange(6) for _ in range(8)]
    bodies=[None]*8; pos=0
    for bi in order:
        transformed=[tuple(stream[q:q+3]) for q in range(pos,pos+3*lengths[bi],3)]; pos+=3*lengths[bi]
        original=[]
        for token in transformed:
            row=[0,0,0]
            for slot,src in enumerate(AXES[axes[bi]]): row[src]=token[slot]
            original.append(tuple(row))
        bodies[bi]=original
    rebuilt=[]
    for bi in order: rebuilt.extend(flat(transform(bodies[bi],AXES[axes[bi]])))
    assert literal_decode(rebuilt,width)==outputs
    return bodies,{'planted_order':order,'planted_axes_by_body':axes,'codebook':codebook,'roundtrip':True}

def null(seed):
    rng=random.Random(seed); vals=[rng.randrange(125) for _ in range(sum(MENU['body_lengths']))]; out=[]; p=0
    for L in MENU['body_lengths']:
        out.append([digits(v) for v in vals[p:p+L]]); p+=L
    return out

def verify_witness(bodies,width,w):
    stream=[]
    for bi in w['order']: stream.extend(flat(transform(bodies[bi],AXES[w['axes_by_body'][bi]])))
    support=sorted(set(literal_decode(stream,width)))
    return support==w['support'] and len(support)<=30

def main():
    pins={'source_sha256':sha(HERE/'domain_bound_coordinate_dfs.py'),'controls_sha256':sha(HERE/'run_controls.py'),
          'menu_sha256':sha(HERE/'frozen_menu.json'),'design_sha256':sha(HERE/'DESIGN.md'),
          'python':platform.python_version(),'frozen_before_controls':True}
    assert json.loads((HERE/'STARTED.json').read_text())==pins
    result={'pins':pins,'tiny':[],'tiny_prefix_audit':[],'positives':[],'nulls':[]}
    tb=tiny_bodies()
    for B in MENU['tiny']['widths']:
        result['tiny_prefix_audit'].append({'width':B,**audit_all_tiny_prefixes(tb,B)})
        t=time.monotonic(); best,terminals=brute_tiny(tb,B)
        all_result=search(tb,B,cap=125,node_cap=100000,time_cap=30,enumerate_all=True)
        assert terminals==31104==all_result['stats']['terminals'] and all_result['exhaustive']
        assert best==all_result['minimum_support_seen']
        under=search(tb,B,cap=best,node_cap=100000,time_cap=30)
        over=search(tb,B,cap=best-1,node_cap=100000,time_cap=30)
        assert under['status']=='FULL_COORDINATE_WITNESS' and len(under['witness']['support'])==best
        assert over['status']=='EXCLUDED_UNDER_CAP' and over['exhaustive']
        assert verify_witness(tb,B,under['witness'])
        result['tiny'].append({'width':B,'brute_min_support':best,'brute_terminals':terminals,
            'dfs_min_support':all_result['minimum_support_seen'],'dfs_terminals':all_result['stats']['terminals'],
            'at_min':under,'below_min':over,'seconds':time.monotonic()-t})
    for c in MENU['positive_controls']:
        bodies,planted=positive(c['seed'],c['width'])
        got=search(bodies,c['width'],30,MENU['node_cap_per_case'],MENU['time_cap_seconds_per_case'])
        assert got['status']!='EXCLUDED_UNDER_CAP'
        if got['witness']: assert verify_witness(bodies,c['width'],got['witness'])
        result['positives'].append({'width':c['width'],'seed':c['seed'],'planted':planted,'search':got})
    for seed in MENU['iid_null_seeds']:
        bodies=null(seed); runs=[]
        for B in MENU['full_widths']:
            runs.append({'width':B,'search':search(bodies,B,30,MENU['node_cap_per_case'],MENU['time_cap_seconds_per_case'])})
        result['nulls'].append({'seed':seed,'runs':runs})
    (HERE/'CONTROL_RESULTS.json').write_text(json.dumps(result,indent=2)+'\n')
    summary={'pins':pins,'tiny':[(x['width'],x['brute_min_support'],x['dfs_terminals']) for x in result['tiny']],
        'tiny_prefix_audit':result['tiny_prefix_audit'],
        'positives':[(x['width'],x['search']['status'],x['search']['stats']['nodes'],x['search']['elapsed_seconds']) for x in result['positives']],
        'nulls':[(x['seed'],[(y['width'],y['search']['status'],y['search']['stats']['nodes']) for y in x['runs']]) for x in result['nulls']]}
    print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
