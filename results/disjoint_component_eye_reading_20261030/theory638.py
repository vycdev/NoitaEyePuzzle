"""Report-only exact source-path/block identity decomposition."""
from run638 import *
def theory():
    clock('stage6_before');start=time.monotonic();checks=collections.Counter()
    # Exhaustive legal two-letter, two cyclic-register machines, all paired
    # length-three words, all fork pairs/common suffixes and reader labels.
    for sizes in [(2,3),(3,4),(3,5)]:
        n,m=sizes;readers=[(0,0),(1,0)];words=list(itertools.product(range(2),repeat=3))
        actions=[(a,b) for a in itertools.product(range(n),range(m)) if a[0]!=0 for b in itertools.product(range(n),range(m)) if b[1]!=0]
        for h in actions:
            for x,y in itertools.product(words,repeat=2):
                g=[0,0];f=[0,0];direct=common=unequal=identity=0
                for a,b in zip(x,y):
                    va=(readers[a][0],(g[a]+readers[a][1])%sizes[a]);vb=(readers[b][0],(f[b]+readers[b][1])%sizes[b]);reward=va==vb
                    d=[(f[j]-g[j])%sizes[j] for j in (0,1)]
                    formula=a==b and d[a]==0
                    # There is one reader in each voice; unequal letters cannot match.
                    assert reward==formula;direct+=reward;common+=a==b and d[a]==0;unequal+=a!=b and reward
                    g=[(g[j]+h[a][j])%sizes[j] for j in (0,1)];f=[(f[j]+h[b][j])%sizes[j] for j in (0,1)];checks['rewards']+=1
                assert direct==common+unequal;checks['word_pairs']+=1
            for a,b in [(0,1),(1,0)]:
                moved=sum(h[a][j]!=h[b][j] for j in (0,1))/2
                for suffix in words:
                    g=list(h[a]);f=list(h[b]);got=0
                    for c in suffix:
                        got+=(g[c]==f[c]);g=[(g[j]+h[c][j])%sizes[j] for j in (0,1)];f=[(f[j]+h[c][j])%sizes[j] for j in (0,1)]
                    expected=sum(h[a][c]==h[b][c] for c in suffix);assert got==expected;checks['fork_suffixes']+=1
                expected_average=3*(1-moved)
                actual_average=statistics.mean(sum(h[a][c]==h[b][c] for c in suffix) for suffix in words);assert actual_average==expected_average;checks['moved_fraction_checks']+=1
    # Empirical exact decomposition of every Stage4 register packet. No fitting.
    accum={};path=G/'main/packets.jsonl'
    with path.open() as f:
        for line in f:
            q=json.loads(line)
            if q['id']=='K0':continue
            k=q['key'];tot=collections.Counter();fork_moves=[]
            for x,y in itertools.combinations(q['pt'],2):
                fork=next((i for i,(a,b) in enumerate(zip(x,y)) if a!=b),min(len(x),len(y)))
                if fork==0 or fork==min(len(x),len(y)):continue
                g=[0]*len(k['voices']);h=g[:];same_path=[True]*len(g)
                a,b=x[fork],y[fork]
                fork_moves.append(sum(k['steps'][a][j]!=k['steps'][b][j] for j in k['route'])/k['A'])
                for t in range(fork,min(fork+33,len(x),len(y))):
                    a,b=x[t],y[t];j=k['route'][a];v=k['voices'][j]
                    reward=j==k['route'][b] and v['mul'][g[j]][k['read'][a]]==v['mul'][h[j]][k['read'][b]]
                    if t>fork:
                        if reward:
                            if a!=b:tot['unequal_reader']+=1
                            elif same_path[j]:tot['identity_path']+=1
                            else:tot['identity_return']+=1
                        if a==b:assert reward==(g[j]==h[j])
                        tot['exact']+=reward
                    for j,v in enumerate(k['voices']):
                        same_path[j]&=k['steps'][a][j]==k['steps'][b][j];g[j]=v['mul'][g[j]][k['steps'][a][j]];h[j]=v['mul'][h[j]][k['steps'][b][j]]
            assert tot['exact']==lag(q['S'])['S2'] and tot['exact']==tot['identity_path']+tot['identity_return']+tot['unequal_reader']
            z=accum.setdefault(q['id'],dict(groups=0,totals=collections.Counter(),moved=[]));z['groups']+=1;z['totals'].update(tot);z['moved'].extend(fork_moves)
    result={a:dict(groups=z['groups'],totals=dict(z['totals']),S2_mean=z['totals']['exact']/z['groups'],mean_fork_uniform_reader_fraction_moved=statistics.mean(z['moved'])) for a,z in accum.items()}
    save('THEORY.json',dict(status='PASS',small_exhaustive=dict(checks),main_decomposition=result,seconds=time.monotonic()-start,scope='Exact replay identity, not a fitted or heldout prediction; common suffix formula needs conditional source reader weights, not just block sizes. K0 not a product-register arm.'))
    clock('stage6_checkpoint')
if __name__=='__main__':theory()
