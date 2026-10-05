import itertools, json, random, hashlib, math, time
from functools import lru_cache
from pathlib import Path

SEED=2026100521
N=83

def rot(mask,d,L):
    return ((mask<<d)|(mask>>(L-d)))&((1<<L)-1) if L else 0

def ceil_moment(I,M):
    den=I+2*M
    return (I*I+den-1)//den if I and den else 0

def cycle_floors(times, dcount):
    labels=sorted(times)
    n=len(labels)
    heavy=sorted(labels,key=lambda x:(-len(times[x]),x))[:min(dcount,n)]
    light=[x for x in labels if x not in heavy]
    k=len(heavy); full=(1<<k)-1
    old=[[None]*(full+1) for _ in range(n+1)]
    new=[[None]*(full+1) for _ in range(n+1)]
    for L in range(1,n+1):
        supports={x:{t%L for t in times[x]} for x in labels}
        size={x:len(supports[x]) for x in labels}
        pair={}
        for i,x in enumerate(labels):
            for y in labels[i+1:]:
                best=0
                for d in range(1,L):
                    shifted={(r+d)%L for r in supports[y]}
                    v=len(supports[x]&shifted)
                    if v>best: best=v
                pair[x,y]=best
        def ov(x,y): return pair.get((x,y),pair.get((y,x),0))
        light_sizes=sorted(size[x] for x in light)
        light_pair=sorted((ov(x,y) for i,x in enumerate(light) for y in light[i+1:]),reverse=True)
        for mask in range(full+1):
            H=[heavy[i] for i in range(k) if mask>>i&1]
            m=L-len(H)
            if m<0 or m>len(light): continue
            I_H=sum(size[x] for x in H)
            M_H=sum(ov(x,y) for i,x in enumerate(H) for y in H[i+1:])
            base=max(max([size[x] for x in H]+[0]),ceil_moment(I_H,M_H),light_sizes[m-1] if m else 0)
            cross=sorted((sum(ov(h,x) for h in H) for x in light),reverse=True)
            M_upper=M_H+sum(cross[:m])+sum(light_pair[:m*(m-1)//2])
            I_min=I_H+sum(light_sizes[:m])
            enhanced=max(base,ceil_moment(I_min,M_upper))
            if not (0<=base<=enhanced<=L): raise AssertionError(('bad floor',L,mask,base,enhanced))
            old[L][mask]=base;new[L][mask]=enhanced
    return old,new,heavy,light

def partition(table,k):
    n=len(table)-1; full=(1<<k)-1; inf=n+1
    dp=[[inf]*(full+1) for _ in range(n+1)]; prev={}; dp[0][0]=0
    for covered in range(n):
        for used,val in enumerate(dp[covered]):
            if val==inf: continue
            avail=full^used; sub=avail
            while True:
                mask=used|sub
                for L in range(max(1,sub.bit_count()),n-covered+1):
                    cost=table[L][sub]
                    if cost is None: continue
                    cand=val+cost
                    if cand<dp[covered+L][mask]:
                        dp[covered+L][mask]=cand;prev[covered+L,mask]=(covered,used,L,sub,cost)
                if sub==0: break
                sub=(sub-1)&avail
    if dp[n][full]==inf: raise AssertionError('no relaxed assignment')
    path=[]; key=(n,full)
    while key!=(0,0):
        covered,used,L,sub,cost=prev[key];path.append([L,sub,cost]);key=(covered,used)
    return dp[n][full],list(reversed(path))

def exact_cycle(block,times):
    L=len(block);best=L
    for tail in itertools.permutations(range(1,L)):
        addresses=(0,*tail)
        needed={(t-a)%L for x,a in zip(block,addresses) for t in times[x]}
        best=min(best,len(needed))
    return best

def exact_partition(times):
    labels=sorted(times);n=len(labels);cost={}
    for mask in range(1,1<<n):
        block=[labels[i] for i in range(n) if mask>>i&1]
        cost[mask]=exact_cycle(block,times)
    dp=[0]+[n+1]*((1<<n)-1)
    for mask in range(1,1<<n):
        bit=mask&-mask;sub=mask
        while sub:
            if sub&bit: dp[mask]=min(dp[mask],cost[sub]+dp[mask^sub])
            sub=(sub-1)&mask
    return dp[-1]

def step(deck, selected, base, hold):
    out=deck[selected]; d=deck.copy();d[selected],d[hold]=d[hold],d[selected]
    moved=[None]*len(d)
    for old,card in enumerate(d):moved[base[old]]=card
    return out,moved

def encrypt(stream,base,hold,initial):
    deck=initial.copy();out=[]
    for q in stream:
        c,deck=step(deck,q,base,hold);out.append(c)
    return out,deck

def mk_base(rng,hold):
    domain=[x for x in range(N) if x!=hold];image=domain.copy();rng.shuffle(image)
    B=list(range(N))
    for x,y in zip(domain,image):B[x]=y
    B[hold]=hold
    return B

def synthetic_physical(rng):
    hold=17; base=mk_base(rng,hold); initial=list(range(N));rng.shuffle(initial)
    if initial[hold]==42:
        other=(hold+1)%N;initial[hold],initial[other]=initial[other],initial[hold]
    # Force first emitted card c=42 by choosing its unique initial position.
    a=initial.index(42)
    if a==hold: raise AssertionError('emitted card at held position impossible')
    support={a}; support.update(rng.sample([x for x in range(N) if x not in (a,hold)],26))
    lens=[115,115,114,114,114,114,114,114]
    streams=[[a]+[rng.choice(sorted(support)) for _ in range(L-1)] for L in lens]
    full=[]; reset=[]
    for body in streams:
        out,post=encrypt(body,base,hold,initial);full.append(out)
        _,E=step(initial,a,base,hold);reset.append(E)
    if any(x!=42 for body in full for x in body[:1]) or len({tuple(x) for x in reset})!=1:raise AssertionError('common prefix/reset failed')
    E=reset[0]; Bnorm=[None]*N
    for p in range(N): Bnorm[E[p]]=E[base[p]]
    hnorm=E[hold]; Pnorm={E[x] for x in support}
    if hnorm!=42 or Bnorm[42]!=42 or 42 in Pnorm or len(Pnorm)!=27: raise AssertionError('gauge conditions')
    norm_plain=[[E[q] for q in body[1:]] for body in streams]
    suffix=[body[1:] for body in full]
    for ptxt,cipher in zip(norm_plain,suffix):
        got,_=encrypt(ptxt,Bnorm,42,list(range(N)))
        if got!=cipher: raise AssertionError('normalized suffix differs')
    # Independently strip B^t in the hold-only frame. The excluded symbol is
    # the frame position c, not the ciphertext card value c.
    times={x:set() for x in range(N) if x!=42}
    extracted=[]
    for body in suffix:
        frame=list(range(N)); positions=[]
        for t,card in enumerate(body):
            x=frame.index(card)
            if x==42: raise AssertionError('frame selected held position')
            positions.append(x);times[x].add(t)
            frame[x],frame[42]=frame[42],frame[x]
        extracted.append(positions)
    if sum(map(len,suffix))!=906: raise AssertionError('suffix total')
    for body_i,positions in enumerate(extracted):
        for t,x in enumerate(positions):
            q=norm_plain[body_i][t]
            # q is the selected position in the full normalized cipher;
            # stripping B^t maps it to x.
            y=x
            for _ in range(t): y=Bnorm[y]
            if y!=q: raise AssertionError(('frame recurrence mismatch',body_i,t,x,y,q))
    return {'hold':hold,'prefix_card':42,'support_size':len(support),'body_lengths':lens,'full_events':sum(lens),'suffix_events':sum(map(len,suffix)),'normalized_labels':len(times),'empty_labels':sum(not v for v in times.values()),'ciphertext_value_c_reappeared':any(42 in body for body in suffix),'normalized_reset':'identity','ciphertext_suffix_match':True,'all_82_labels_included':len(times)==82}

def run():
    rng=random.Random(SEED); tiny=[]
    for n in range(2,8):
      for j in range(6):
        times={x:{t for t in range(10) if rng.randrange(3)==0} for x in range(n)}
        old,new,heavy,light=cycle_floors(times,2)
        b,_=partition(old,len(heavy));e,_=partition(new,len(heavy)); exact=exact_partition(times)
        if not b<=e<=exact: raise AssertionError((n,j,b,e,exact))
        tiny.append({'n':n,'replicate':j,'baseline':b,'enhanced':e,'exact':exact})
    physical=synthetic_physical(rng)
    return {'status':'PASS','seed':SEED,'tiny_cases':tiny,'physical_plant':physical}

if __name__=='__main__':
    started=time.monotonic(); result=run();elapsed=time.monotonic()-started
    if elapsed>60: raise TimeoutError('synthetic budget >60s')
    result['elapsed_seconds']=elapsed
    p=Path(__file__).parent/'synthetic_result.json'; raw=(json.dumps(result,indent=2)+'\n').encode('utf-8');p.write_bytes(raw)
    print(json.dumps({'status':'PASS','tiny_cases':len(result['tiny_cases']),'plant':result['physical_plant'],'elapsed':elapsed}))

