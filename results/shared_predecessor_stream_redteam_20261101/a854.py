"""A: chronological ordered-bin physical selector and own-subsequence inverse."""
def encode(s,m,mutant='law'):
    m.body(s,'physical')
    bins=[[[s['names'][r] for r in range(x,s['N'],aa)] for x in range(aa)] for aa in s['A']]
    p=s['p']; own=[p,p]; out=[]; path=[]
    for v,x in s['word']:
        q=own[v] if s['feedback']=='own' else p
        cell=bins[v][x]
        c=cell[(cell.index(q)+1)%len(cell)] if q in cell else cell[0]
        if mutant=='minimum': c=cell[0]
        if mutant=='shift' and v==1: c=s['names'][(s['names'].index(c)+1)%s['N']]
        out.append(c); p=c; own[v]=c; path.append([p,*own])
    return {'out':out,'path':path,'final':[p,*own]}

def inverse(s,out,m,fault=False):
    m.body(s,'inverse')
    tables=[{s['names'][r]:r%aa for r in range(s['N'])} for aa in s['A']]
    words=[[],[]]
    for (v,_),c in zip(s['word'],out):
        x=tables[v].get(c,-1)
        if fault and v==0: x=(x+1)%s['A'][v]
        words[v].append(x)
    return words

def replay(s,words,m):
    positions=[0,0]; merged=[]
    for v,_ in s['word']:
        j=positions[v]; positions[v]+=1
        merged.append([v,words[v][j]])
    t=dict(s,word=merged)
    # Separate charge category, same physical implementation.
    return encode(t,m.with_phase('replay'))
