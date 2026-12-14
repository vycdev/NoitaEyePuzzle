"""Follow-up 1. Independent row compatibility at all lags."""
from inputs import *
from collections import Counter

def extended():
    wires=prior.w9.load_wires()
    raw=prior.eyes()
    tr={}
    for tag,B,st,f,b in configs(kind=('W','I','R','C','CI')):
        deck=tag.split('_')[0]
        if deck=='D1': deck='D'
        y=raw[f'{deck}-SD-c{st}']
        u=f'{deck}_c{st}_U'
        tr[u]=[bytes(y[i][:L]) for i in [0,6]]
        if tag.endswith(('_C','_CI')):
            # Replay the chronological compositions with independent shuffles.
            q=masks.shuffles_independent(dict(STOPS)[tag.split('_')[0]],L)
            acc=list(range(82))
            for t,row in enumerate(q):
                acc=[int(row[x]) for x in acc]
                assert acc==(f if tag.endswith('_C') else b)[t].tolist()
        pair=[]
        for i in (0,6):
            z=masks.unmask(y[i][:L],b).tolist()
            enc=[int(row[c]) for row,c in zip(f,z,strict=True)]
            assert prior.w21.enc_sd(B,enc,st,wires[i][:st])==wires[i][:st+L]
            pair.append(bytes(z))
        tr[tag]=pair
    assert len(tr)==34
    assert all(tr[k]==v for k,v in targets().items())
    return tr

def traverse(tr,src,stem):
    data=line([len(tr)])+''.join(line(pair[p]) for p in (0,1) for pair in tr.values())
    data+=''.join(k+' '+bookbuf(b) for k,b in src.items())
    logs=[]
    for mode in 'AB':
        path=G/(stem+mode+'.bin')
        t=time.perf_counter()
        log,rc=run_native([G/'rows',mode,path],data)
        tm=time.perf_counter()-t
        if rc:
            print(log[-500:])
            raise RuntimeError("CPU cap")
        raw=path.read_bytes()
        rows={}
        checked={}
        ends={}
        for ln in log.splitlines():
            if ln.startswith('end '):
                _,key,n,cpu=ln.split()
                ends[key]=float(cpu)
                assert len(src[key][2])==int(n)
                continue
            key,idx,d,*vals=ln.split()
            tag=list(tr)[int(idx)]
            record=list(map(int,vals))
            l,r,la,ra,done,both,add=record
            assert l>=la and r>=ra and done==min(2000000,l*r) and done>=both>=add
            rows[f'{key}:{tag}:{d}']=record
        assert list(ends)==list(src)
        assert len(raw)==sum((l+r)*5+b*9 for l,r,_,_,_,b,_ in rows.values())
        logs.append((rows,raw,dict(times=ends,wall=tm,sha256=sha(raw),bytes=len(raw))))
        print(stem,mode,logs[-1][-1],flush=True)
    assert logs[0][:2]==logs[1][:2]
    return dict(rows=rows,input_sha256=sha(data.encode()),runs=[r[-1] for r in logs])

def controls():
    rng=random.Random(754)
    def plain(w,tab,d):
        return bytes(tab[w[t-d] if t>=d else -1][c] for t,c in enumerate(w))
    # disjoint row permutations on 5 letters. Include shared and unequal
    # openings and forcing a contradiction only on joining identical text.
    a=5
    alphabet=bytes(range(a))
    w=bytes(rng.choices(alphabet,k=L))
    other=bytes(rng.choices(alphabet,k=L))
    table=[rng.sample(range(82),a) for _ in range(a+1)]
    tr={}
    for d in (1,2,3,4,12,39,63,64,65,79,80):
        tr[f'pl{d}']=[plain(t,table,d) for t in (w,other)]
    tr['conflict']=[plain(w,table,1),bytes((v+1)%82 for v in plain(w,table,1))]
    tr['origin']=[bytes([1]*L)]*2
    tr['same']=tr['pl1'][:1]*2
    tr['shift']=[model(t,[0,41,81,44,2],[81,81,40,0,9,81],2) for t in (w,other)]
    parts=[w,w,other,bytes(L)]
    record=traverse(tr,{'plant':(a,b''.join(parts),[0,80,160,240])},'rows_control')
    def ok(i,j,h):
        # Exhaustive finite row extension for the observed constraints by
        # grouping events, independent of the two lag scans.
        assigned={}
        for text,z in h:
            for t,c in enumerate(text):
                k=text[t-j] if t>=j else None
                assigned.setdefault(k,set()).add((c,z[t]))
        return all(len({x for x,y in row})==len(row)==len({y for x,y in row}) for row in assigned.values())
    total=0
    for name,(u,v) in tr.items():
        for d in range(1,81):
            l=[t for t in parts if ok(0,d,[(t,u)])]
            r=[t for t in parts if ok(0,d,[(t,v)])]
            pairs=sum(ok(0,d,[(x,u),(y,v)]) for x in l for y in r)
            row=record['rows'].get(f'plant:{name}:{d}',[0]*7)
            assert row[:2]==[len(l),len(r)] and pairs==row[5]
            total+=1
    assert record['rows']['plant:conflict:1'][5]==0
    assert record['rows']['plant:same:1'][5:]==[4,0]
    assert record['rows']['plant:shift:2'][6]>=2
    for d in (1,2,3,4,12,39,63,64,65,79,80):
        assert record['rows'][f'plant:pl{d}:{d}'][5]>=2
    record.pop('rows')
    return dict(**record,cells=total)

def run():
    control=controls()
    tr=extended()
    src={}
    for lang,(a,text,_) in books().items():
        for tag in [lang,lang+'ns']:
            if tag.endswith('ns'):
                text=text.replace(bytes([a-1]),b'')
                a-=1
            src[tag]=(a,text,range(len(text)-L+1))
    out=traverse(tr,src,'rows')
    cols=['E1','E4','sum1','sum4','attempts','joint','joint_sum']
    out.update(controls=control,columns=cols,menu=list(tr),aliases=aliases(tr),
               offsets={k:len(v[2]) for k,v in src.items()})
    for k in src:
        grid=[r for name,r in out['rows'].items() if name.split(':')[0]==k]
        print(k,len(grid),np.sum(grid,axis=0),np.max(grid,axis=0) if grid else [])
    save('rows',out)
if __name__=='__main__': run()
