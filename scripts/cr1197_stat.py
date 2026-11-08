"""Clean-room same-cell statistic, from prose definitions and public geometry.

No earlier column/profile implementation is imported. All indices are zero based.
The public equality graph is closed separately in every clock column.
"""
import hashlib, itertools, json, random
from cr1197_common import *

PUBLIC_PATH = ROOT/'results/famdiv2_1148_20261106/OPENINGTREE1148.json'
BIN_ENDS = [4,8,16,24,36,48]

def geometry():
    d=json.loads(PUBLIC_PATH.read_text()); names=d['names']; n=len(names)
    forks={}
    for p in d['pairwise_common_prefix']:
        a,b=names.index(p['a']),names.index(p['b'])
        forks[a,b]=p['length']
    edges=[]
    for t in range(49):
        col=[(a,b) for (a,b),f in forks.items() if t<f]
        if d['mask49'][t]:col.append((0,1))
        edges.append(col)
    return names,forks,edges

def components(n,edges):
    # Graph reachability, deliberately independent of the inherited union code.
    graph=[set() for _ in range(n)]
    for a,b in edges:graph[a].add(b);graph[b].add(a)
    labels=[None]*n
    for a in range(n):
        if labels[a] is not None:continue
        todo=[a];labels[a]=a
        while todo:
            v=todo.pop()
            for w in graph[v]:
                if labels[w] is None:labels[w]=a;todo.append(w)
    return labels

def eligible(n,forks,edges):
    cells=[]
    for t,col in enumerate(edges):
        comp=components(n,col)
        for a,b in itertools.combinations(range(n),2):
            f=forks[a,b]
            if t>f and comp[a]!=comp[b]:cells.append((a,b,t,t-f))
    return cells

def statistic(packet,names=None,forks=None,edges=None):
    if names is None:names,forks,edges=geometry()
    cells=eligible(len(names),forks,edges)
    k=0; kd=[0]*6; dd=[0]*6; clock_k=[0]*len(edges); clock_d=[0]*len(edges)
    side={s:[0,0] for s in ['same','cross']}
    subtree={s:[0,0] for s in ['A_A','A_B','B_B']}
    pairs={names[a]+'/'+names[b]:[0,0] for a,b in itertools.combinations(range(len(names)),2)}
    for a,b,t,d in cells:
        hit=int(packet[a][t]==packet[b][t]);k+=hit
        ib=next(i for i,e in enumerate(BIN_ENDS) if d<=e)
        kd[ib]+=hit;dd[ib]+=1;clock_k[t]+=hit;clock_d[t]+=1
        s='same' if names[a].startswith('east')==names[b].startswith('east') else 'cross'
        z='A_A' if b<3 else 'A_B' if a<3 else 'B_B'
        for row in [side[s],subtree[z],pairs[names[a]+'/'+names[b]]]:
            row[0]+=hit;row[1]+=1
    return dict(K=k,denominator=len(cells),Kd=kd,distance_denominators=dd,
                side=side,subtree=subtree,pairs=pairs,column_K=clock_k,column_denominators=clock_d,
                eligible_sha256=hashlib.sha256(json.dumps(cells,separators=(',',':')).encode()).hexdigest())

def legal_random_packet(rng,q=27):
    names,forks,edges=geometry();packet=[[0]*49 for _ in names]
    for t,col in enumerate(edges):
        comp=components(len(names),col);roots=sorted(set(comp))
        # Only first-fork inequalities are forced; later accidental matches are free.
        while True:
            values={r:rng.randrange(q) for r in roots}
            if all(values[comp[a]]!=values[comp[b]] for (a,b),f in forks.items() if f==t):break
        for a in range(len(names)):packet[a][t]=values[comp[a]]
    return packet

def controls():
    rng=random.Random(1197500000);matches=[]
    for i in range(100):
        p=legal_random_packet(rng);c=[[0]*49 for _ in range(9)]
        for t in range(49):
            perm=rng.sample(range(83),27)
            for a in range(9):c[a][t]=perm[p[a][t]]
        assert statistic(p)==statistic(c)
        matches.append(statistic(p)['K'])
    # Hand enumeration: pair 01=1/2, pair 02=2/5, pair 12=2/5.
    hand=[[0,1,2,3,4,5],[0,1,9,3,4,8],[0,4,2,3,7,8]]
    hf={(0,1):2,(0,2):0,(1,2):0}
    he=[[(0,1),(0,2)],[(0,1)],[],[],[(0,1)],[]]
    h=statistic(hand,['east1','west1','east2'],hf,he)
    assert (h['K'],h['denominator'])==(5,12),h
    assert list(h['pairs'].values())==[[1,2],[2,5],[2,5]],h
    values=[]
    for i in range(1000):
        p=[[rng.randrange(83) for _ in range(49)] for _ in range(9)]
        values.append(statistic(p)['K'])
    expected=statistic(p)['denominator']/83
    assert abs(sum(values)/len(values)-expected)<1
    return dict(injective_clock_exact_matches=len(matches),hand=h,
                uniform83_draws=len(values),uniform83_mean=sum(values)/len(values),
                uniform83_expected_K=expected,uniform83_range=[min(values),max(values)],
                seed=1197500000,all_pass=True)

def main():
    clock('stage1_controls')
    dump('CLEANROOM_DEFINITION1197',dict(utc=utc(),source_note_lines=['COLBEAM prose definition','COLDECAY prose definition'],
        public_geometry=pin(PUBLIC_PATH),implementation=pin(Path(__file__)),
        definition='For 0<=t<49 and unordered body pair, t strictly exceeds its public first fork; exclude pairs connected by transitive public equalities at t. Seven later forced-different E1/W1 cells remain eligible. Count same glyph. Distance=t-fork.',
        earlier_column_code_read=False,earlier_column_receipts_parsed=False))
    if not (OUT/'CONTROLS1197.json').exists():dump('CONTROLS1197',controls())
    assert json.loads((OUT/'CONTROLS1197.json').read_text())['all_pass']
    clock('stage1_eye_statistic_only')
    path=ROOT/'generated/cd1186/inputs/eye_cached.json'
    raw=path.read_bytes();d=json.loads(raw);packet=d['ciphertext']
    assert [len(x) for x in packet]==[98,102,117,101,136,123,118,119,113]
    # Keep diagnostic alternate serializations; the public959 specification pins
    # the original indent=2, sorted-object JSON bytes including its final newline.
    candidates={}
    for label,obj in [('arrays',packet),('object',dict(ciphertext=packet))]:
        for compact in [False,True]:
            b=json.dumps(obj,separators=(',',':') if compact else None).encode()
            candidates[label+('_compact' if compact else '_default')]=hashlib.sha256(b).hexdigest()
    candidates['flattened_uint8']=hashlib.sha256(bytes(x for row in packet for x in row)).hexdigest()
    expected='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
    candidates['raw_indent2_sorted_newline']=hashlib.sha256(raw).hexdigest()
    assert candidates['raw_indent2_sorted_newline']==expected,candidates
    out=statistic(packet)
    out.update(utc=utc(),framed_packet_sha256=expected,cache_sha256=hashlib.sha256(raw).hexdigest(),
               frame_hash_serializations=candidates,cache_path=str(path.relative_to(ROOT)),
               Eye_use='statistic only, no solver, no decoding, first49 cells only')
    dump('EYE_COLUMN1197',out)
    print(json.dumps({k:out[k] for k in ['K','denominator','Kd','side','subtree']}),flush=True)
    clock('stage1_complete_uncompared')
if __name__=='__main__':main()
