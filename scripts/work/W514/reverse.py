"""Tree likelihood by weighted counts of acceptable offsets, leaves first."""
from law import *

def survival(text,selection):
    weights={}
    letters=np.array([w.LETTERS.index(c) for c in text])
    for j in reversed(range(9)):
        size=len(text)-lengths[j]+1
        data={u:letters[u%25:u%25+size] for u in blocks[j]}
        start=data[blocks[j][0]]
        keep=np.ones(size)
        for k in selection:
            x,y=pairs[k]
            if x in data:
                assert y in data
                keep[data[x]==data[y]]=0
        # Children at each split use the parent letter and, at a
        # three-way split, the first sibling's initial as exclusions.
        for f in set(data)&fork_cells:
            children=[b for b,p in enumerate(parents) if p and p[0]==f]
            if children:keep*=weights[children[0]][data[f]]
        if not j:return keep.mean()
        n=np.bincount(start,minlength=L)
        passed=np.bincount(start,keep,minlength=L)
        if len(parents[j])==2:
            weights[j]=(passed.sum()-passed[:,None]-passed[None,:])/(size-n[:,None]-n[None,:])
            np.fill_diagonal(weights[j],0.)
        else:
            if j+1<9 and len(parents[j+1])==2:
                weights[j]=weights[j+1]@passed/(size-n)
            else:weights[j]=(passed.sum()-passed)/(size-n)

def run():
    start=perf_counter()
    trace=t.load(OUT/'threshold.json')
    law=t.load(OUT/'law.json')
    ids=law['eligible']
    m=np.load(TMP/'law.npy')
    matrix=np.load(TMP/'joints.npy')
    groups=[t['witness'] for t in trace[:3]]
    best=t.load(OUT/'compact.json')['test_best']['ids']
    if all(a[k]//25==b[k]//25 for k in best):groups.append(best)
    outputs=[]
    for group in groups:
        def loss(choice):
            return 1-float(np.mean([survival(text,choice) for _,text in runes[24:]]))
        for k in group:
            assert abs(loss([k])-m[k])<1e-10
        for i,j in combinations(group,2):
            if i in ids and j in ids:
                assert abs(loss([i,j])-m[i]-m[j]+matrix[ids.index(i),ids.index(j)])<1e-10
        outputs.append(dict(ids=group,loss=loss(group)))
    print(outputs)
    t.save(OUT/'reverse.json',dict(records=outputs,seconds=perf_counter()-start))
if __name__=='__main__':run()
