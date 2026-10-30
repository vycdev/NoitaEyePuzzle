"""Packet-level audit using independently expressed passage, graph and card formulas."""
import collections,itertools,math, pathlib,json,time
import numpy as np
from scipy.stats import rankdata
from run import D,G,P,FEATURES,read,write

def passages(seq):
    cuts=[max([0]+[next((k for k,(x,y) in enumerate(zip(seq[i],seq[j])) if x!=y),min(len(seq[i]),len(seq[j]))) for j in range(i)]) for i in range(9)]
    result=[]
    for i,j in itertools.combinations(range(9),2):
        a,b=seq[i],seq[j]
        for delta in range(1-len(a),len(b)):
            low=max(cuts[i],cuts[j]-delta,0,-delta); high=min(len(a),len(b)-delta)
            if high-low<24:continue
            last=-1
            for start in range(low,high):
                fw={};bw={};equals=0;end=start
                while end<high:
                    x,y=a[end],b[end+delta]
                    if (x in fw and fw[x]!=y) or (y in bw and bw[y]!=x): break
                    fw[x]=y;bw[y]=x;equals+=x==y;end+=1
                length=end-start
                if end!=last and length>=24 and 4*equals<=length and length-len(fw)>=3:
                    result.append({'i':i,'j':j,'start':start,'end':end,'other_start':start+delta,'other_end':end+delta,'offset':delta,'length':length,'strength':length-len(fw),'distinct':len(fw),'literal_equalities':equals,'arrows':[list(x) for x in sorted(fw.items())]})
                last=end
    return result

def graph(seq, paths):
    exceptions={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
    maps=[dict(p['arrows']) for p in paths]; edges=[]; offsets=collections.defaultdict(set); noncommuting=0
    special=lambda p:(p['i'],p['j'],p['start'],p['other_start'],p['length']) in exceptions
    for i,p in enumerate(paths):
        f=maps[i]; offsets[p['i'],p['j']].add(p['offset'])
        for j in range(i):
            if special(p) and special(paths[j]):continue
            g=maps[j]
            noncommuting+=sum(f[g[x]]!=g[f[x]] for x in f.keys() & g.keys() if g[x] in f and f[x] in g)
        edges.append((p['i'],p['j'],p['start'],p['end'],p['offset'],f,2*i))
        edges.append((p['j'],p['i'],p['other_start'],p['other_end'],-p['offset'],{v:k for k,v in f.items()},2*i+1))
    adjacency=collections.defaultdict(list)
    for e in edges:adjacency[e[0]].append(e)
    best=bad=0
    for e in edges:
        for f in adjacency[e[1]]:
            if f[1]==e[0]:continue
            for g in adjacency[f[1]]:
                if g[1]!=e[0] or e[4]+f[4]+g[4]!=0:continue
                lo=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]); hi=min(e[3],f[3]-e[4],g[3]-e[4]-f[4])
                labels=set(seq[e[0]][lo:hi]) if lo<hi else set()
                failures=sum(g[5][f[5][e[5][x]]]!=x for x in labels); bad+=failures
                if not failures:best=max(best,len(labels))
    closures=0
    def walk(root,at,visited,offset,lo,hi,first,last,depth):
        nonlocal closures
        for e in adjacency[at]:
            if closures>=69:return
            if e[6]==last^1:continue
            lower=max(lo,e[2]-offset); upper=min(hi,e[3]-offset)
            if lower>=upper:continue
            if e[1]==root:
                if depth+1<=8 and offset+e[4]==0 and first<(e[6]^1):closures+=1
            elif depth+1<8 and e[1]>root and e[1] not in visited:
                walk(root,e[1],visited|{e[1]},offset+e[4],lower,upper,first,e[6],depth+1)
    for root in range(9):
        for e in adjacency[root]:
            if closures>=69:break
            if e[1]>root:walk(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
    return {'passages':len(paths),'extras':sum(not special(p) for p in paths),'closures':closures,'noncommuting':noncommuting,'triangle_agreements':best,'triangle_failures':bad,'closure_status':'AT_LEAST' if closures>=69 else 'EXACT','max_offsets':max((len(x) for x in offsets.values()),default=0)}

def measurements(seq,paths):
    opening=[24,24,24,5,9,5,20,20,20]; masks=[set(range(n)) for n in opening]; combined=[x.copy() for x in masks]
    for p in paths:
        combined[p['i']].update(range(p['start'],p['end']));combined[p['j']].update(range(p['other_start'],p['other_end']))
    def matrix(mask):
        h=np.zeros((9,83),dtype=np.int64)
        for i,s in enumerate(seq):
            for j,v in enumerate(s):
                if j not in mask[i]:h[i,v]+=1
        return h
    H={}; mats=[]
    for name,mask in [('flatness',[set() for _ in seq]),('b',masks),('bc',combined)]:
        h=matrix(mask);mats.append(h);counts=h.sum(axis=0);n=int(counts.sum());H[name]=(83*int(counts@counts)-n*n)/n if n else None
        a=rankdata(h[::2].sum(axis=0));b=rankdata(h[1::2].sum(axis=0));a-=a.mean();b-=b.mean();den=np.linalg.norm(a)*np.linalg.norm(b)
        H[{'flatness':'EW_raw','b':'EW_b','bc':'EW_bc'}[name]]=float(a@b/den) if den else None
    for name,mask in [('T_b',masks),('T_bc',combined)]:
        c=collections.Counter((s[j],s[j+1]) for i,s in enumerate(seq) for j in range(len(s)-1) if j not in mask[i] and j+1 not in mask[i]);n=sum(c.values());H[name]=(6806*sum(v*v for v in c.values())-n*n)/n if n else None
    h=mats[1];ns=h.sum(axis=1);center=h-ns[:,None]/83;H['C6']=float(83*((center.sum(axis=0)**2).sum()-(center**2).sum())/ns.sum())
    hits=[0]*64;opp=[0]*64;first=[0]*64;risk=[0]*64;onsets=[]
    for a,b in itertools.combinations(seq,2):
        limit=min(len(a),len(b));d=next((i for i in range(limit) if a[i]!=b[i]),limit)
        if d==0 or d==limit:continue
        events=[a[k]==b[k] for k in range(d+1,min(d+65,limit))]; onset=next((i for i,x in enumerate(events) if x),None)
        if onset is not None:first[onset]+=1
        if onset is not None and onset<32:onsets.append(onset+1)
        for i,x in enumerate(events):hits[i]+=x;opp[i]+=1;risk[i]+=onset is None or i<=onset
    bins=[(0,4),(4,8),(8,16),(16,32),(32,64)];c=[sum(hits[a:b]) for a,b in bins];o=[sum(opp[a:b]) for a,b in bins]; n=sum(c[:4])
    ratio=lambda a,b:a/b if b else ('INF' if a else None)
    H['F_early']=c[0]/n if n else None;H['F_late']=c[3]/n if n else None
    if n and all(o[:4]):
        x=np.array([2.5,6.5,12.5,24.5]);w=np.array(o[:4]);y=np.log((np.array(c[:4])+.5)/w);xm=np.average(x,weights=w);ym=np.average(y,weights=w);H['slope']=float(np.sum(w*(x-xm)*(y-ym))/np.sum(w*(x-xm)**2))
    else:H['slope']=None
    H['E8']=ratio(c[0]+c[1],n);H['P8']=ratio(sum(x<=8 for x in onsets),len(onsets));a=ratio(sum(first[:4]),sum(risk[:4])) or 0;b=ratio(sum(first[4:8]),sum(risk[4:8])) or 0;H['first_event_H']=ratio(b,a);H['rise']=ratio(c[1]/o[1] if o[1] else 0,c[0]/o[0] if o[0] else 0)
    return H,{'S2':n,'counts':c,'bin_opportunities':o,'lag_counts':hits,'opportunities':opp,'first_counts':first,'risk_counts':risk}

def physical(key,values,decode=False):
    deck=key['deck'][:]; queue=[None]*key['d'];history=[];last=None;output=[];guards=selected=0; n=len(deck); alphabet=len(key['read'])
    for v in values:
        shift=0 if key['kind']=='K0' else sum(history) if key['kind']=='LF4' else sum(a+1 for a in queue if a is not None)
        sites=[]
        for a in range(alphabet):
            site=2*((a+shift)%(n//2)) if key['kind']=='RAIL' else key['read'][(shift-a if key['kind']=='LF4' else shift+a)%alphabet]
            if key['guard'] and last is not None and deck[site]==last:site=key['spare'];guards+=1
            sites.append(site)
        if decode:
            symbol=sites.index(deck.index(v)); cipher=v;output.append(symbol)
        else:
            symbol=v;cipher=deck[sites[symbol]];output.append(cipher)
        selected+=bool(key['guard'] and sites[symbol]==key['spare'])
        old=symbol if not key['d'] else queue.pop(0)
        action=key['S'] if old is None else key['actions'][old]
        deck=[deck[i] for i in action]
        if key['d']:queue.append(symbol)
        if key['kind']=='LF4':history=(history+[symbol])[-3:]
        last=cipher
    return output,guards,selected

def audit():
    start=time.monotonic();rows=list(read(P/'rows.jsonl')); index={(r['id'],r['trial']):r for r in rows}; bybook=collections.defaultdict(list)
    for r in rows:
        if r['id']=='R_6_3' and r['trial']<644201000:bybook[r['language'],str(r['book']['id'])].append(r['trial'])
    chosen=[]
    for lang in ('en','fi'):
        keys=sorted(k for k in bybook if k[0]==lang)
        for i in range(4):
            key=keys[i%len(keys)];chosen.append(next(t for t in bybook[key] if t not in chosen))
    full=set(chosen)
    for lang in ('en','fi'):
        keys=sorted((k for k in bybook if k[0]==lang),key=lambda k:(any(t in chosen for t in bybook[k]),k))
        for i in range(4):
            key=keys[i%len(keys)];chosen.append(next(t for t in bybook[key] if t not in chosen))
    assert len(chosen)==len(set(chosen))==16
    parents={}; receipt=[]; packets=[]
    for p in read(P/'packets.jsonl'):
        if p['trial'] not in chosen or (p['trial'] not in full and p['id']!='R_6_3'):continue
        r=index[p['id'],p['trial']]; H=passages(p['S']);assert H==p['H'],(p['id'],p['trial'],'passages')
        floors=graph(p['S'],H)
        for name,value in floors.items():assert r[name]==value,(p['id'],p['trial'],name,r[name],value)
        values,aux=measurements(p['S'],H)
        for name in FEATURES:
            a,b=values[name],r[name]
            assert (math.isclose(a,b,rel_tol=2e-10,abs_tol=2e-9) if type(a) in (int,float) and type(b) in (int,float) else a==b),(p['id'],p['trial'],name,a,b)
        for name,value in aux.items():assert r[name]==value,(p['id'],p['trial'],name)
        if not p['control']:
            if 'tapes' in p['key']:
                for tape,action in zip(p['key']['tapes'],p['key']['actions']):
                    q=list(range(len(action)))
                    for x,y in tape:q[x],q[y]=q[y],q[x]
                    assert [p['key']['S'][i] for i in q]==action
            gs=ss=0
            for plain,cipher in zip(p['pt'],p['S']):
                encoded,g,s=physical(p['key'],plain);decoded,_,_=physical(p['key'],cipher,True);assert encoded==cipher and decoded==plain;gs+=g;ss+=s
            assert (gs,ss)==(p['guards'],p['selected_guards'])
            if p['id']=='R_6_3':parents[p['trial']]=p
        else:
            parent=parents[p['trial']];perm=p['null_receipt']['P'];assert sorted(perm)==list(range(83))
            for i,(s,orig) in enumerate(zip(p['S'],parent['S'])):
                assert collections.Counter(s)==collections.Counter(orig) and all(a!=b for a,b in zip(s,s[1:]))
                ends=[next((k for k,(a,b) in enumerate(zip(orig,other)) if a!=b),min(len(orig),len(other))) for j,other in enumerate(parent['S']) if j!=i];end=max(ends);assert s[:end+1]==orig[:end+1]
            for path in parent['H']:
                for i,offset in ((path['i'],path['start']),(path['j'],path['other_start'])):
                    assert all(p['S'][i][j]==perm[parent['S'][i][j]] for j in range(offset,offset+path['length']))
        receipt.append({'trial':p['trial'],'arm':p['id'],'language':p['language'],'book':p['book']['id'],'passages':len(H)})
        if p['trial'] in full:packets.append(p)
    assert len(receipt)==64 and len(packets)==56 and len({(x['language'],x['book']) for x in receipt})==9
    jobs=[x for x in json.loads((P/'jobs.json').read_text()) if x['trial'] in full];write(G/'replay_jobs.json',jobs)
    (G/'expected.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in packets))
    write(D/'AUDIT.json',{'status':'PASS','trials':chosen,'full_blocks':sorted(full),'packets':receipt,'seconds':time.monotonic()-start,'method':'independent passage discovery, graph floors, H and lag arithmetic, physical codec, protected null constraints'})
    print('audit PASS',len(receipt),time.monotonic()-start,flush=True)
if __name__=='__main__':audit()
