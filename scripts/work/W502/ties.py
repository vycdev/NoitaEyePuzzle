"""Identify which occurrences are consumed first. Test existence of a legal tied order."""
from margins import *
from splits import dictionary

def initial(rows):
    return tuple(tuple(tuple(bytes([t]) for t in row[a:b]) for a,b in rs)
                 for row,rs in zip(rows,RUNS))

def options(state):
    counts=defaultdict(Counter)
    for j,parts in enumerate(state[:6]):
        for run in parts:
            last={}
            for i,pair in enumerate(zip(run,run[1:])):
                if last.get(pair)!=i-1:
                    counts[pair][j]+=1
                    last[pair]=i
    valid={pair:sum(c.values()) for pair,c in counts.items() if len(c)>=2}
    best=max(valid.values(),default=0)
    return [pair for pair,n in valid.items() if n==best]

def apply(state,pair):
    out=[]
    counts=[]
    for parts in state:
        group=[]
        n=0
        for seq in parts:
            result=[]
            i=0
            while i<len(seq):
                if seq[i:i+2]==pair:
                    result.append(b''.join(pair))
                    n+=1
                    i+=2
                else:
                    result.append(seq[i])
                    i+=1
            group.append(tuple(result))
        out.append(tuple(group))
        counts.append(n)
    return tuple(out),counts

def witness(rows,targets):
    seen=set()
    def descend(state,path,d):
        if len(seen)>=100000: raise OverflowError
        signature=(state,d,len(path))
        if signature in seen: return
        seen.add(signature)
        choices=options(state) if len(path)<16 else []
        if not choices: return path if d>=3 else None
        for pair in sorted(choices,key=lambda p:(b''.join(p) not in targets,p)):
            after,counts=apply(state,pair)
            hit=b''.join(pair) in targets and sum(n>0 for n in counts[6:])>=2
            found=descend(after,path+[pair],d+hit)
            if found: return found
    try: result=descend(initial(rows),[],0)
    except OverflowError: return 'UNKNOWN',len(seen)
    return result,len(seen)

def replay_path(rows,path,targets,sites,original=None):
    # Separate implementation. IDs are matched by searching fixed-width bytes.
    words=[bytes([i]) for i in BASE]
    starts=[[a for a,b in group] for group in RUNS]
    chunks=[[row[a:b] for a,b in group] for row,group in zip(rows,RUNS)]
    first={}
    codes=[]
    d=0
    for step,(x,y) in enumerate(path):
        candidates=defaultdict(list)
        for group in chunks[:6]:
            present={run[i:i+2] for run in group for i in range(len(run)-1)}
            for pair in present:
                candidates[pair].append(sum(run.count(pair) for run in group))
        best=max(sum(c) for c in candidates.values() if len(c)>=2)
        pair=bytes([words.index(x),words.index(y)])
        assert len(candidates[pair])>=2 and sum(candidates[pair])==best
        replacement=bytes([len(words)])
        codes.append(pair)
        freq=[0]*9
        for j,group in enumerate(chunks):
            for k,run in enumerate(group):
                at=run.find(pair)
                while at>=0:
                    i=starts[j][k]+sum(len(words[t]) for t in run[:at])
                    for u in range(i,i+len(x+y)):
                        first.setdefault((j,u),(step,i,list(x+y)))
                    freq[j]+=1
                    at=run.find(pair,at+2)
                group[k]=run.replace(pair,replacement)
        if original is not None:
            assert original[step]==[*pair,*freq]
        d+=x+y in targets and sum(n>0 for n in freq[6:])>=2
        words.append(x+y)
    if len(path)<16:
        count=Counter()
        for group in chunks[:6]:
            count.update({r[k:k+2] for r in group for k in range(len(r)-1)})
        assert max(count.values(),default=0)<2
    for j,group in enumerate(chunks):
        for run,(a,b) in zip(group,RUNS[j]):
            for k in reversed(range(len(path))):
                run=run.replace(bytes([83+k]),codes[k])
            assert run==rows[j][a:b]
    conflicts=[]
    for j,tagged in enumerate(sites):
        for i,w in tagged:
            earliest=min((first[j,u] for u in [i,i+1] if (j,u) in first),default=None)
            if earliest is None or earliest[1]!=i or earliest[2]!=list(w):
                conflicts.append([j,i,w,earliest])
    return conflicts,d

def main():
    start=time.monotonic()
    _,rows=load()
    pool,_=inventories(rows)
    allrec=json.loads((OUT/'margins.json').read_text())
    out=[]
    for arm in ['margin3','margin4']:
        for i,rec in enumerate(allrec[arm]):
            q,chosen,sites,tries=sample(rows,pool,int(arm[-1]),rng(arm,i))
            assert json.loads(json.dumps([chosen,sites,tries]))==[rec[t] for t in ('chosen','sites','tries')]
            targets=set(map(bytes,chosen))
            words=list(map(lambda t:bytes([t]),BASE))
            path=[]
            for x,y,*_ in rec['trace']:
                path.append((words[x],words[y]))
                words.append(words[x]+words[y])
            losses,d=replay_path(q,path,targets,sites,rec['trace'])
            assert d==rec['transferred']
            details=dict(case=arm+'.'+str(i),losses=losses,d=d)
            if not rec['call']:
                w,n=witness(q,targets)
                details['states']=n
                if isinstance(w,list):
                    _,value=replay_path(q,w,targets,sites)
                    assert value>=3
                    details.update(recovered=value,witness=[[list(x),list(y)] for x,y in w])
                else: details.update(witness=w)
                print(details['case'],n,details.get('recovered'),losses,flush=True)
            out.append(details)
    assert not dictionary(rows,RUNS)[1]
    result=dict(records=out,seconds=time.monotonic()-start)
    save('ties.json',result)
    print(result['seconds'])

if __name__=='__main__': main()
