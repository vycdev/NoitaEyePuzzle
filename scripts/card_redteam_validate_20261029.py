"""Second small routine: direct expected-bin scalars, array compositions, cycle set."""
import collections, hashlib, itertools, json, math, random, time
from pathlib import Path
import card_redteam_20261029 as C
import os
os.environ.update(C.env())

def second(packet):
    import numpy as np
    from scipy.stats import spearmanr
    S,H=packet['S'],packet['H'];opening=[24,24,24,5,9,5,20,20,20]
    b=[[j<opening[i] for j in range(len(s))] for i,s in enumerate(S)];bc=[s.copy() for s in b]
    for h in H:
        for d in range(h['length']):bc[h['i']][h['start']+d]=True;bc[h['j']][h['other_start']+d]=True
    def counts(mask,trans=False):
        result=np.zeros((83,83) if trans else 83,dtype=np.int64)
        for i,s in enumerate(S):
            if trans:
                for t in range(1,len(s)):
                    if not mask[i][t] and not mask[i][t-1]:result[s[t-1],s[t]]+=1
            else:
                for t,x in enumerate(s):
                    if not mask[i][t]:result[x]+=1
        return result[np.where(~np.eye(83,dtype=bool))] if trans else result
    def pearson(c):
        expected=int(c.sum())/len(c)
        return math.fsum((int(x)-expected)**2/expected for x in c)
    east=np.zeros(83,dtype=int);west=east.copy()
    for i,s in enumerate(S):
        for t,x in enumerate(s):
            if t>=opening[i]:(east if i in [0,2,4,6,8] else west)[x]+=1
    z={'flatness':pearson(counts([[False]*len(s) for s in S])),'b':pearson(counts(b)),'bc':pearson(counts(bc)),'T_b':pearson(counts(b,True)),'T_bc':pearson(counts(bc,True)),'EW_b':float(spearmanr(east,west).statistic),'doubles':sum(s[j]==s[j-1] for s in S for j in range(1,len(s)))}
    # Independent fixed-coordinate membership and compositional arrays.
    excluded={(6,67,7,70,34),(7,33,8,32,33),(7,67,8,65,33),(1,28,2,33,28),(6,67,8,68,30)}
    named=[];maps=[];offsets=collections.defaultdict(set);edges=[];adj=collections.defaultdict(list)
    for n,h in enumerate(H):
        named.append((h['i'],h['start'],h['j'],h['other_start'],h['length']) in excluded)
        f=[-1]*84;g=[-1]*84
        for a,b in h['arrows']:f[a]=b;g[b]=a
        maps.append(f);offsets[h['i'],h['j']].add(h['other_start']-h['start'])
        for source,target,start,other,mapping,code in [(h['i'],h['j'],h['start'],h['other_start'],f,2*n),(h['j'],h['i'],h['other_start'],h['start'],g,2*n+1)]:
            edges.append((source,target,start,start+h['length'],other-start,mapping,code));adj[source].append(code)
    bad=0
    for i,f in enumerate(maps):
        for j,g in enumerate(maps[:i]):
            if named[i] and named[j]:continue
            for x in range(83):
                fg=f[g[x]];gf=g[f[x]]
                bad+=fg>=0 and gf>=0 and fg!=gf
    z.update(passages=len(H),extras=len(H)-sum(named),max_offsets=max([len(s) for s in offsets.values()],default=0),noncommuting=bad)
    # Triangles via edge products; check every timed source coordinate directly,
    # collapsing repeated source labels only after checking its three emissions.
    tri=0;fails=0
    for a in edges:
        for bi in adj[a[1]]:
            b=edges[bi]
            if b[1]==a[0]:continue
            for ci in adj[b[1]]:
                c=edges[ci]
                if c[1]!=a[0] or a[4]+b[4]+c[4]:continue
                lo=max(a[2],b[2]-a[4],c[2]-a[4]-b[4]);hi=min(a[3],b[3]-a[4],c[3]-a[4]-b[4])
                ok=set();no=set()
                for t in range(lo,hi):
                    x=S[a[0]][t];u=c[5][b[5][a[5][x]]]
                    (ok if x==u else no).add(x)
                fails+=len(no)
                if not no:tri=max(tri,len(ok))
    z.update(triangle_agreements=tri,triangle_failures=fails)
    seen=set();deadline=time.monotonic()+30
    def canon(seq):
        inv=[n^1 for n in reversed(seq)]
        return min(tuple(w[k:]+w[:k]) for w in [seq,inv] for k in range(len(w)))
    def visit(root,node,nodes,seq,offset,lo,hi):
        if time.monotonic()>deadline:raise RuntimeError('second routine cap')
        for ei in adj[node]:
            e=edges[ei]
            if seq and (seq[-1]^1)==ei:continue
            l=max(lo,e[2]-offset);r=min(hi,e[3]-offset)
            if l>=r:continue
            off=offset+e[4];path=seq+[ei]
            if e[1]==root:
                if len(path)>=2 and off==0:seen.add(canon(path))
            elif e[1] not in nodes and len(path)<8:visit(root,e[1],nodes|{e[1]},path,off,l,r)
            if len(seen)>=69:return
    for root in range(9):
        visit(root,root,{root},[],0,0,len(S[root]))
        if len(seen)>=69:break
    z['closures']=len(seen)
    return z

def physical(packet):
    S,pt,k=packet['S'],packet['pt'],packet['key'];n=0
    for msg,text in zip(S,pt):
        if packet['id']!='T_v2':
            # Follow physical cards' positions, rather than copying the deck.
            where=[0]*83
            for site,label in enumerate(k['deck']):where[label]=site
            inv=[]
            for perm in k['actions']:
                back=[0]*83
                for newsite,oldsite in enumerate(perm):back[oldsite]=newsite
                inv.append(back)
            for a,y in zip(text,msg):
                if k['family']=='near_class':assert where[y]==k['read'][a]
                where=[inv[a][oldsite] for oldsite in where]
                if k['family']!='near_class':assert where[y]==0
                n+=1
        else:
            # Sparse two-voice energy by explicitly adding every cyclic distance.
            v=[{'p':k['notes'][i],'age':i,'amp':1} for i in range(2)];h=k['initial'];prev=None
            for tick,(a,y) in enumerate(zip(text,msg)):
                energy=dict.fromkeys(range(83),0)
                for voice in v:
                    for displacement in range(-41,42):energy[(voice['p']+displacement)%83]+=(41-abs(displacement))*(1+voice['amp'])
                contacts=sorted(k['priority'],key=lambda x:-energy[x]);pool=[k['lab'][(x+h)%83] for x in contacts];pool=[x for x in pool if x!=prev]
                assert pool.index(y)==a
                for voice in v:voice['age']+=1
                release=a==k['A']-1
                target=max(range(2),key=lambda i:(v[i]['age'],-i)) if release else tick%2
                v[target]={'p':k['notes'][a],'age':0,'amp':0 if release else 1+a%7};h=(h+k['steps'][a])%83;prev=y;n+=1
    return n

def run():
    C.checkpoint('stage4_validation_before')
    source='fresh' if (C.GEN/'fresh_packets.jsonl').exists() else 'pilot'
    with (C.GEN/(source+'_packets.jsonl')).open() as f:packets=[json.loads(line) for line in f]
    # Fixed seeded random packet sample, independent of every measured outcome.
    selection=random.Random(20261029404).sample(range(len(packets)),16)
    diffs=[];checks=0;chars=0
    for index in selection:
        p=packets[index];a,_=C.score(p);b=second(p);chars+=physical(p)
        for k,v in b.items():
            expected=min(69,a[k]) if k=='closures' else a[k]
            if abs(expected-v)>1e-9:diffs.append({'packet_index':index,'id':p['id'],'trial':p['trial'],'item':k,'first':expected,'second':v})
            checks+=1
    C.save('VALIDATION.json',{'verdict':'REPLICATED' if not diffs else 'DISCREPANCY','sample_source':source,'random_seed':20261029404,'packet_indices':selection,'packets':16,'card_item_comparisons':checks,'differences':diffs,'independent_physical_or_tracker_replays_characters':chars,'second_method':'Direct expected-bin scalar sum/scipy Spearman; array compositions; full rotation/inverse cycle set; explicit time-position triangles; card-path or sparse-energy encoder replay'})
    C.checkpoint('stage4_validation_after')
    if diffs:raise RuntimeError('validation mismatch')
if __name__=='__main__':run()
