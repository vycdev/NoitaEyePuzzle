"""Finite two-by-two training ablation and all scheduled held-out loss subsets."""
from evaluate import *
from math import comb

@lru_cache(None)
def checked_pass(fr):
    sums=Counter({0:1})
    delta=0
    for f,r in fr:
        delta+=f-r
        updated=Counter()
        for d,w in sums.items():
            updated[d+f-r]+=w
            updated[d+r-f]+=w
        sums=updated
    rank=sum(w for d,w in sums.items() if d>=delta)
    assert rank==observed_rank(fr)
    return passes(fr)

def run(prefix,fitfile):
    key=load(G/(prefix+'key.json'))
    flat=load(G/('dense.json' if prefix else 'flat.json'))
    data={tuple(t[:3]):(seq,fit) for t,seq,fit in zip(key['index'],flat,load(G/fitfile)) if t[3]=='plant'}
    matrix=defaultdict(Counter)
    details={}
    for tag,rec in key['records'].items():
        dose=tag.split('.')[1] if prefix else '06'
        oracle=[{rec['names'][c+str(i)] for i in range(3)} for c in 'AB']
        for mode in ('reset','stagger'):
            group=mode+'.'+dose
            arrays=[]
            for profile,s in [('clean',1),('omit',2)]:
                seq,fit=data[tag,mode,profile]
                fr=tuple(tuple(v) for v in support(seq,oracle))
                visible=set.union(*oracle)<=set(x for i in TRAIN for x in seq[i][24:])
                matched=[]
                for j in (1,2):
                    f=fit[j]
                    if f is None:
                        matrix[group][profile+str(j)+'_unknown']+=1
                        matched.append(False)
                        continue
                    ok=oracle==[set(f['roles'][:3]),set(f['roles'][3:])]
                    matrix[group][profile+str(j)]+=ok
                    matched.append(ok)
                    if ok:assert checked_pass(fr)==f['call']
                arrays.append((fr,visible,matched[s-1]))
            passed=[0]*7
            for bits in product([0,1],repeat=6):
                fr=tuple(arrays[b][0][i] for i,b in enumerate(bits))
                passed[sum(bits)]+=checked_pass(fr)
            details[tag+'.'+mode]=dict(oracle=passed,clean=arrays[0][1:],omit=arrays[1][1:])
            for k,n in enumerate(passed):
                matrix[group]['oracle'+str(k)]+=n
                for name,(_,vis,exact) in zip(('clean','omit'),arrays):
                    matrix[group][name+'_visible'+str(k)]+=n*vis
                    matrix[group][name+'_exact'+str(k)]+=n*exact
    return matrix,details

def main():
    start=time.monotonic()
    matrix,details=run('','fits.json')
    m,d=run('dense_','dense_fit.json')
    matrix.update(m);details.update(d)
    for group,row in sorted(matrix.items()):
        print(group, [row[k] for k in ['clean1','clean2','omit1','omit2']])
        for prefix in ['oracle','clean_exact','omit_exact']:
            print(prefix,[round(row[prefix+str(k)]/comb(6,k),2) for k in range(7)])
    (R/'ablate.json').write_text(json.dumps(dict(seconds=time.monotonic()-start,matrix=matrix,details=details),
                                              separators=(',',':'),sort_keys=True)+'\n')
if __name__=='__main__':main()
