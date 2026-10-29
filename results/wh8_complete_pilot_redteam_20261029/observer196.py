#!/usr/bin/env python3
"""Independent implementation of frozen passage, graph, triangle and scalar conventions."""
import collections, itertools, math
OPEN=[24,24,24,5,9,5,20,20,20]
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
TH={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}

def detector(S):
    cuts=[]
    for i,x in enumerate(S):
        lengths=[]
        for y in S[:i]:
            t=0
            while t<min(len(x),len(y)) and x[t]==y[t]: t+=1
            lengths.append(t)
        cuts.append(max(lengths,default=0))
    hits=[]
    for i,x in enumerate(S):
      for j in range(i+1,len(S)):
       y=S[j]
       for off in range(1-len(x),len(y)):
        lo=max(cuts[i],cuts[j]-off,0,-off); hi=min(len(x),len(y)-off)
        if hi-lo<24:continue
        f={};inv={}; freq=collections.Counter(); e=lo; last=-1; eq=0
        for s in range(lo,hi):
            while e<hi:
                a,b=x[e],y[e+off]
                if (a in f and f[a]!=b) or (b in inv and inv[b]!=a): break
                f[a]=b;inv[b]=a;freq[a]+=1;eq+=a==b;e+=1
            length=e-s
            if e>last and length>=24 and 4*eq<=length and length-len(f)>=3:
                hits.append(dict(i=i,j=j,start=s,end=e,other_start=s+off,other_end=e+off,offset=off,length=length,strength=length-len(f),distinct=len(f),literal_equalities=eq,arrows=[[a,f[a]] for a in sorted(f)]))
            last=max(last,e)
            a,b=x[s],y[s+off];freq[a]-=1;eq-=a==b
            if not freq[a]: del freq[a];del f[a];del inv[b]
    return cuts,hits

def isae(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE

def directed(H):
    out=[]
    for k,h in enumerate(H):
        f=dict(h['arrows']); rev={v:k for k,v in f.items()}
        out.extend([(h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*k),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],rev,2*k+1)])
    return out

def triangles(S,H):
    E=directed(H); adj=collections.defaultdict(list)
    for e in E:adj[e[0]].append(e)
    best=bad=0; cert=None; witnesses=[]
    for e in E:
      a,b,lo,hi,d,f,c=e
      for z in adj[b]:
       if z[1]==a:continue
       low=max(lo,z[2]-d); high=min(hi,z[3]-d)
       if low>=high:continue
       for w in adj[z[1]]:
        if w[1]!=a or d+z[4]+w[4]!=0:continue
        l=max(low,w[2]-d-z[4]); r=min(high,w[3]-d-z[4])
        if l>=r:continue
        labels=set(S[a][l:r]); ar=[]
        for x in sorted(labels):
            try: y=f[x];v=z[5][y];v=w[5][v]
            except KeyError: continue
            ar.append([x,y,v])
        fail=sum(x!=v for x,_,v in ar); agree=len(ar)-fail; bad+=fail
        q={'codes':[c,z[6],w[6]],'overlap':[l,r],'agree':agree,'fail':fail,'labels':ar,'root':a}
        witnesses.append(q)
        if not fail and agree>best:best=agree;cert=q
    return best,bad,cert,witnesses

def closures(H,limit=69):
    E=directed(H);adj=collections.defaultdict(list)
    for e in E:adj[e[0]].append(e)
    count=0
    def dfs(root,node,seen,offset,lo,hi,first,last,depth):
        nonlocal count
        for e in adj[node]:
            if e[6]==(last^1):continue
            l=max(lo,e[2]-offset);r=min(hi,e[3]-offset)
            if l>=r:continue
            nd=depth+1;off=offset+e[4]
            if e[1]==root:
                if 2<=nd<=8 and off==0 and first<(e[6]^1): count+=1
            elif nd<8 and e[1]>root and e[1] not in seen:
                dfs(root,e[1],seen|{e[1]},off,l,r,first,e[6],nd)
            if count>=limit:return
    for root in range(9):
      for e in adj[root]:
        if e[1]>root:dfs(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
        if count>=limit:return count,'AT_LEAST'
    return count,'EXACT'

def scalars(S,H):
    repeats=[set() for _ in S]
    for h in H:
        repeats[h['i']].update(range(h['start'],h['end']));repeats[h['j']].update(range(h['other_start'],h['other_end']))
    bm=[set(range(n)) for n in OPEN]; cm=[a|b for a,b in zip(bm,repeats)]
    def flat(v,bins):
        c=collections.Counter(v);n=sum(c.values());return (bins*sum(z*z for z in c.values())-n*n)/n
    def values(mask):return [x for i,s in enumerate(S) for t,x in enumerate(s) if t not in mask[i]]
    def pairs(mask):return [(s[t],s[t+1]) for i,s in enumerate(S) for t in range(len(s)-1) if t not in mask[i] and t+1 not in mask[i]]
    def ranks(v):
        order=sorted(range(len(v)),key=v.__getitem__);o=[0]*len(v);i=0
        while i<len(v):
            j=i+1
            while j<len(v) and v[order[j]]==v[order[i]]:j+=1
            for k in order[i:j]:o[k]=(i+j-1)/2
            i=j
        return o
    east=collections.Counter(x for i,s in enumerate(S) if i%2==0 for t,x in enumerate(s) if t not in bm[i]);west=collections.Counter(x for i,s in enumerate(S) if i%2 for t,x in enumerate(s) if t not in bm[i]);a=ranks([east[x] for x in range(83)]);b=ranks([west[x] for x in range(83)]); am=sum(a)/83;bm0=sum(b)/83
    rho=math.fsum((x-am)*(y-bm0) for x,y in zip(a,b))/math.sqrt(math.fsum((x-am)**2 for x in a)*math.fsum((y-bm0)**2 for y in b))
    return {'flatness':flat(itertools.chain.from_iterable(S),83),'b':flat(values(bm),83),'bc':flat(values(cm),83),'T_b':flat(pairs(bm),83*82),'T_bc':flat(pairs(cm),83*82),'EW_b':rho,'doubles':sum(a==b for s in S for a,b in zip(s,s[1:]))}

def structure(S,H):
    offsets=collections.defaultdict(set)
    for h in H:offsets[h['i'],h['j']].add(h['offset'])
    maps=[dict(h['arrows']) for h in H];nc=0
    for i,f in enumerate(maps):
        for j,g in enumerate(maps[:i]):
            if isae(H[i]) and isae(H[j]):continue
            for x in f.keys() & g.keys():
                u=g.get(f[x]);v=f.get(g[x])
                if u is not None and v is not None:nc+=u!=v
    cl,status=closures(H);tri,fail,cert,witnesses=triangles(S,H)
    out={'passages':len(H),'extras':sum(not isae(h) for h in H),'max_offsets':max(map(len,offsets.values()),default=0),'closures':cl,'closure_status':status,'noncommuting':nc,'triangle_agreements':tri,'triangle_failures':fail}
    out['hits']={k:out[k]>=v and (k!='triangle_agreements' or fail==0) for k,v in TH.items()};out['joint']=all(out['hits'].values())
    return out,cert,witnesses

def numeric(S):
    import statistics
    counts=[0]*64;opp=[0]*64;lengths=[];whole=[];onsets=[]
    for i,a in enumerate(S):
      for b in S[i+1:]:
        end=min(len(a),len(b)); d=0
        while d<end and a[d]==b[d]: d+=1
        if not 0<d<end:continue
        here=[];run=0
        for k in range(1,min(65,end-d)):
            opp[k-1]+=1; match=a[d+k]==b[d+k];counts[k-1]+=match
            if match:run+=1;here.append(k)
            elif run:lengths.append(run);run=0
        if run:lengths.append(run)
        early=[k for k in here if k<=32]
        if early:onsets.append(early[0])
        run=best=0
        for t in range(d+1,end):
            run=run+1 if a[t]==b[t] else 0;best=max(best,run)
        whole.append(best)
    edges=[0,4,8,16,32,64];c=[sum(counts[edges[i]:edges[i+1]]) for i in range(5)];o=[sum(opp[edges[i]:edges[i+1]]) for i in range(5)];total=sum(c[:4]);e8=sum(c[:2])/total if total else None
    weights=[o[0]*14/31,*o[1:4]];den=sum(weights)
    D=max(0.,2*66*sum((v/total)*math.log((v/total)/(w/den)) for v,w in zip(c[:4],weights) if v)) if total and den else 1000000.
    marginal=[None]*4; diag=[None]*4
    if total and all(o[:4]):
        y=[math.log((v+.5)/w) for v,w in zip(c[:4],o[:4])]
        def slope(x):
            xm=sum(w*v for w,v in zip(o,x))/sum(o[:4]);ym=sum(w*v for w,v in zip(o,y))/sum(o[:4]);return sum(w*(v-xm)*(z-ym) for w,v,z in zip(o,x,y))/sum(w*(v-xm)**2 for w,v in zip(o,x))
        plateau=sum(c[1:4])/sum(o[1:4]);near=sum(c[1:3])/sum(o[1:3]);early=(c[0]/o[0])/plateau if plateau else None;flat=(c[3]/o[3])/near if near else None;ratio=early/flat if early is not None and flat else (math.inf if early and flat==0 else None)
        marginal=[c[0]/total,c[3]/total,slope([2.5,6.5,12.5,24.5]),ratio]
        diag=[(c[0]/o[0])/(total/sum(o[:4])),(c[3]/o[3])/(total/sum(o[:4])),slope([0,1,2,3]),ratio]
    cs=[collections.Counter(s[n:]) for s,n in zip(S,OPEN)];ns=[len(s)-n for s,n in zip(S,OPEN)];N=sum(ns)
    C6=math.fsum(83/N*2*math.fsum((cs[i][v]-ns[i]/83)*(cs[j][v]-ns[j]/83) for v in range(83)) for i in range(9) for j in range(i+1,9))
    totalrun=sum(lengths)
    return {'S2':total,'E8':e8,'P8':sum(x<=8 for x in onsets)/len(onsets) if onsets else None,'median_onset':statistics.median(onsets) if onsets else None,'pairs_with_returns':len(onsets),'lag_counts':counts,'opportunities':opp,'bins':c,'bin_opportunities':o,'C6':C6,'D66':D,'marginals155':dict(zip(['count_fraction_early','count_fraction_late','midpoint_log_rate_slope','early_over_flat_ratio'],marginal)),'diagnostics171':dict(zip(['rate_ratio_early','rate_ratio_late','index_log_rate_slope','early_over_flat_ratio'],diag)),'runs164':{'Lmax':max(lengths,default=0),'N4':sum(x>=4 for x in lengths),'N8':sum(x>=8 for x in lengths),'RF':sum(x for x in lengths if x>=2)/totalrun if totalrun else None,'whole_overlap_longest':max(whole,default=0),'whole_overlap_pairs_ge8':sum(x>=8 for x in whole)}}

def score(S,H):
    out=scalars(S,H); struct,cert,witnesses=structure(S,H);out.update(struct);out.update(numeric(S))
    out['corner']=out['b']>=110.904 and out['S2']<=66
    out['triple']=out['corner'] and out['C6']>=32.5091324
    out['onset_corner']=out['triple'] and out['E8'] is not None and out['E8']<=.227
    out['onset_exact_15_66_sensitivity']=out['triple'] and out['E8'] is not None and out['E8']<=15/66
    return out,cert,witnesses
