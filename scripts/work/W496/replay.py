"""Independent card paths, grading by explicit equality edges and NumPy."""
import subprocess
from collections import Counter
import numpy as np
from study import ROOT, OUT, t, packet, Random, perf_counter, CELLS, combinations

BIN = ROOT/'generated/work_W496/replay'
edges = np.array(list(combinations(CELLS,2)),dtype=np.int16)
edge_id = np.zeros((225,225),dtype=int)
edge_id[tuple(edges.T)] = np.arange(len(edges))
edge_id += edge_id.T.copy()


def read(index):
    p,key = packet(index)
    return evaluate(p,key)


def evaluate(p,key,audit=False,with_ids=False):
    base = p['menu'][key['index']]
    source = np.frombuffer(''.join(x[:25] for x in key['words']).encode(),np.uint8)
    values = list(base)+list(p['reset'])+t.flatten(p['wires'])+t.flatten(p['depths'])
    result = subprocess.check_output([BIN]+(['audit'] if audit else []),input=' '.join(map(str,values)).encode())
    k = 0
    passed = []
    ids_passed = []
    stages = Counter()
    for i in range(3404):
        code = result[k]
        k+=1
        if i:
            for name in ['pair','pair_size','pair_legal'][:code]:
                stages[name]+=1
        if code==3:
            ids_passed.append(i-1)
            mat = np.frombuffer(result,np.uint8,234,k).reshape(9,26)
            k+=234
            passed.append(mat[:,1:].ravel())
            if i==0:
                assert mat[:,0].tolist()==key['heads']
                assert np.array_equal([key['bank'][t.w.LETTERS.index(chr(x))] for x in source],passed[-1])
    assert len(result)==k
    # In a matching partition, each site maps to one character and vice versa.
    rows = np.array(passed[1:],dtype=np.uint8).reshape(-1,225)
    def unique(a):
        return 1+np.sum(np.diff(np.sort(a,axis=1),axis=1)!=0,axis=1)
    pairs = unique(rows.astype(int)*256+source)
    keep = (unique(rows)==pairs)&(pairs==len(set(source)))
    stages['legal'] = int(keep.sum())
    if with_ids:
        return stages,source,rows,keep,ids_passed[1:]
    return stages,source,rows[~keep]


def matrix(source,rows):
    # Compress interchangeable partitions by naming each site with its first clock index.
    names = np.full((len(rows),83),255,dtype=np.uint8)
    rid = np.arange(len(rows))[:,None]
    np.minimum.at(names,(rid,rows),np.arange(225,dtype=np.uint8))
    groups,freq = np.unique(names[rid,rows],axis=0,return_counts=True)
    a,b = edges.T
    eq = source[a]==source[b]
    return (groups[:,a]==groups[:,b])!=eq, freq, eq


def ids(s):
    return [edge_id[i,j] for i,j in combinations(s,2)]


def score(m,w,s):
    return int(w[m[:,ids(s)].any(axis=1)].sum())


def choose(m,w,n):
    scores = sum(m[i:i+128].T@w[i:i+128] for i in range(0,len(w),128))
    s = edges[scores.argmax()].tolist()
    trace = [0,0,int(scores.max())]
    for k in range(2,n):
        alive = ~m[:,ids(s)].any(axis=1)
        gain = np.zeros((alive.sum(),225),dtype=bool)
        for i in s:
            gain |= m[np.ix_(alive,edge_id[i])]
        val = gain.T@w[alive]
        val[s]=-1
        s.append(int(val.argmax()))
        trace.append(score(m,w,s))
    return s,trace


def run(train):
    start=perf_counter()
    d=t.load(OUT/('train.json' if train else 'test.json'))
    s=d['selected']
    mats,weights=[],[]
    nulls=np.zeros(999,dtype=int)
    rng=Random(496)
    alts=[]
    for _ in range(999):
        alts.append(sum((rng.sample(range(25*i,25*i+25),sum(x//25==i for x in s))
                         for i in range(9)),[]))
    for r in d['records']:
        st,src,rows=read(r['index'])
        assert st==Counter(r['stages']) and len(rows)==r['D']
        m,w,eq=matrix(src,rows)
        assert score(m,w,s)==r['kills']
        # Every single flipped relation rejects the plant. Count competing matches.
        errors=m[:,ids(s)].sum(axis=1)
        assert np.array_equal(eq[ids(s)],np.array([a==b for a,b in
                                                   combinations(r['chart'],2)]))
        if not train:
            nulls+=np.array([score(m,w,a) for a in alts])
        print(r['rune'],len(w),int(w[errors==1].sum()),flush=True)
        mats.append(m)
        weights.append(w)
    m=np.concatenate(mats)
    w=np.concatenate(weights)
    if train:
        assert choose(m,w,12)==(s,d['trace'])
    else:
        assert nulls.tolist()==d['nulls']
    errors=m[:,ids(s)].sum(axis=1)
    stats=dict(seconds=perf_counter()-start,patterns=len(w),total=int(w.sum()),
               one_flip_hits=int(w[errors==1].sum()),kills=score(m,w,s))
    print(stats)
    t.save(OUT/('replay_train.json' if train else 'replay_test.json'),stats)


if __name__=='__main__':
    import sys
    run(sys.argv[1]=='train')
