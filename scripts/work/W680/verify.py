"""Re-derive choices, stream them to the historical implementations, regrade."""
import collections
import csv
import json
from pathlib import Path
import subprocess
import sys
import time
import numpy as np
from scipy.stats import binom

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'W672'))
import replay
OUT=Path('results/work/W680')
S=json.loads((OUT/'sample.json').read_text())
NROWS=8192

def corpus(name,extra):
    raw=Path('data/reference_texts/kalevala_'+name+'.txt').read_text()
    raw=raw.split('*** START OF ')[1].split('\n',1)[1].split('*** END OF ')[0].upper()
    alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+extra+' '
    raw=''.join(c if c in alpha else ' ' for c in raw)
    return list(map(alpha.index,' '.join(raw.split())))

def copying(r,book):
    copy=[0,24,24,2,5,5,9,20,20]
    owner=[0,0,0,0,3,3,4,6,6]
    avoid=[[],[0],[0,1],[0],[3],[3,4],[4],[6],[6,7]]
    packet=[]
    for i,depth in enumerate(copy):
        n=S['lengths'][i]
        while True:
            start=r.integers(0,len(book)-n,endpoint=True)
            window=book[start:start+n]
            if not any(window[depth]==packet[j][depth] for j in avoid[i]):
                break
        if depth:
            window[:depth]=packet[owner[i]][:depth]
        packet.append(window)
    return packet

def top_actions(rng,op,n):
    if op=='gak':
        tails=[(rng.permutation(82)+1).tolist()]
    else:
        ranks=rng.permuted(np.broadcast_to(np.arange(82,dtype=np.uint8),(83,82)),axis=-1)
        tails=[[x+(x>=s) for x in line] for s,line in enumerate(ranks.tolist())]
    instructions=[]
    for i,tail in enumerate(tails):
        a=[x for x in range(83) if x!=i]
        where={v:j for j,v in enumerate(a)}
        for j in range(81,0,-1):
            t=where[tail[j]]
            instructions.append(t)
            a[t],a[j]=a[j],a[t]
            where[a[t]]=t
        assert a==tail
    it=iter(instructions)
    destinations=replay.moves(op,lambda size:next(it))
    assert next(it,None) is None
    return {'actions':[replay.scatter(replay.ALL,d) for d in destinations[1:n+1]]}

def shared_actions(rng,op,n):
    sites=rng.permutation(83).tolist()
    read=sites[:n]
    img=rng.permutation(sorted(sites[n:])).tolist()
    rest=rng.permutation(sorted(set(range(83))-set(img[:n]))).tolist()
    attempts=[]
    if op=='swap1_50':
        # The old location of the card read is outside R. A rejected
        # transposition must put it back within R.
        for site in read:
            trials=[]
            if rng.integers(2):
                bad=sorted(sites[n:])[rest.index(site)]
                while True:
                    i=int(rng.integers(83))
                    temp=list(range(83))
                    temp.remove(i)
                    j=temp[rng.integers(82)]
                    trials.append((i,j))
                    if not ((i==bad and j in read) or (j==bad and i in read)):
                        break
            attempts.append(trials)
    return dict(sites=sites,img=img,rest=rest,swaps=attempts)

def grade(data):
    orig=json.loads((OUT/'primary.json').read_text())
    groups=list(data)
    scores=[]
    assert len(groups)==8
    for name in groups+['avoidance']:
        c=orig['paired'][name] if name!='avoidance' else orig['avoidance']
        if name=='avoidance':
            data[name]=np.loadtxt(OUT/'avoidance.csv',delimiter=',',skiprows=1,dtype=int)
        x,y=np.array(data[name]).T
        assert x.size==1024
        z=x-y
        for key,v in zip(['D','control','delta'],[x,y,z]):
            assert c[key]['central95']==np.quantile(v,[.025,.975],method='inverted_cdf').tolist()
            assert c[key]['median']==np.median(v) and c[key]['mean']==np.mean(v)
        assert [c[k] for k in ['negative','ties','positive']]==[sum(z<0),sum(z==0),sum(z>0)]
        p=binom.sf(sum(z<0)-1,sum(z!=0),.5)
        assert np.isclose(p,c['sign_p'],rtol=1e-10,atol=0.)
        scores.append(p)
    order=np.argsort(scores[:8])
    adj=np.minimum(1,np.maximum.accumulate(np.sort(scores[:8])*np.arange(8,0,-1)))
    for i,j in enumerate(order):
        c=orig['paired'][groups[j]]
        assert abs(c['holm']-adj[i])<1e-12
        assert not c['meets_cell'] and adj[i]>.01 and c['D']['central95'][0]>78
    assert orig['explains']==[]

def run():
    t=time.monotonic()
    books=[corpus('english_pg5186',''),corpus('finnish_pg7000','ÅÄÖ')]
    groups=collections.defaultdict(list)
    rejected=0
    with subprocess.Popen(['node',str(HERE/'verify.cjs')],stdin=subprocess.PIPE,text=True) as proc:
        with (OUT/'pairs.csv').open() as f:
            for index,row in enumerate(csv.DictReader(f)):
                op=row['mechanism']
                fi=['gak','pos','shared_1','swap1_50'].index(op)
                li=['EN','FI'].index(row['language'])
                number=int(row['replicate'])
                assert index==(2*fi+li)*1024+number
                rng=np.random.default_rng([680,0,fi,li,number])
                text=copying(rng,books[li])
                n=[27,30][li]
                choices=(top_actions if fi<2 else shared_actions)(rng,op,n)
                rejected+=sum(max(0,len(v)-1) for v in choices.get('swaps',[]))
                control=rng.permutation(S['D'][:74]).tolist()+S['deal']
                groups[op+'_'+row['language']].append((int(row['D']),int(row['control'])))
                proc.stdin.write(json.dumps(dict(text=text,choices=choices,control=control,index=index))+'\n')
        proc.stdin.close()
        assert proc.wait()==0
    grade(groups)
    result=dict(pairs=NROWS,wire_labels=NROWS*2*sum(S['lengths']),passed=True,
                rejected_transpositions=rejected,books=list(map(len,books)),
                seconds=round(time.monotonic()-t,3))
    (OUT/'verified.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)

if __name__=='__main__':
    run()
