print('ENTRY841', flush=True)
import faulthandler
faulthandler.enable()
import signal
signal.alarm(0)
import os
import sys
import json
import math
import hashlib
import itertools as it
import time
import resource
from pathlib import Path
from collections import Counter, defaultdict

D = Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(D/'generated/tmp'), XDG_CACHE_HOME=str(D/'generated/cache'))
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[k] = '1'
resource.setrlimit(resource.RLIMIT_CPU, (180, 185))
M = Counter()
LIMITS = dict(rows=100000, labels=6000000, pairs=200000, graph=2000000,
              transitions=5000000, parser=2000000)

def charge(k, n=1):
    M[k] += n
    if M[k] > LIMITS[k]:
        raise RuntimeError('CAP '+k)

def hd(x,y):
    charge('labels', len(x))
    return sum(a!=b for a,b in zip(x,y))

def legal(x,N,r=0):
    charge('labels',len(x))
    return all(a!=b for a,b in zip((r,)+tuple(x), x))

def vol(x,N,r=0,wrong=False):
    if not x:
        return 1 + int(wrong)
    t=sum(a==b for a,b in zip((r,)+tuple(x),x[1:]))
    charge('labels', 2*max(0,len(x)-1))
    return 2+len(x)*(N-3)+t+int(wrong)

def intersect_formula(x,z,N,r=0):
    charge('pairs')
    p=[i for i,(a,b) in enumerate(zip(x,z)) if a!=b]
    charge('labels',len(x))
    if len(p)>2:
        return (0,0)
    if len(p)==1:
        i=p[0]
        f={r if i==0 else x[i-1]}
        if i+1<len(x): f.add(x[i+1])
        return N,N-len(f)
    if len(p)==2:
        a=list(x); a[p[0]]=z[p[0]]
        b=list(x); b[p[1]]=z[p[1]]
        return 2,int(legal(tuple(a),N,r))+int(legal(tuple(b),N,r))
    return 1+len(x)*(N-1),vol(x,N,r)

def naming(x,N,name):
    charge('labels',len(x))
    return [a if name=='id' else N-1-a for a in x]

def canonical(x,N,name):
    return tuple(naming(x,N,name))

def recipes(scope):
    ns={3:range(6),4:range(5)} if scope in ('full','tiny') else {3:range(3),4:range(3)}
    return [(N,n) for N,vals in ns.items() for n in vals]

def wires(N,n,route,reset_fault=False):
    if route=='A':
        out=[()]
        for k in range(n):
            charge('labels',len(out)*N)
            out=[x+(a,) for x in out for a in range(N)
                 if a!=(x[-1] if x else (None if reset_fault else 0))]
        return out
    charge('labels',N**n*max(1,n))
    return [x for x in it.product(range(N),repeat=n)
            if all(x[i]!=x[i-1] for i in range(1,n))
            and (not x or reset_fault or x[0]!=0)]

def candidates_local(y,N,index,constrained=False):
    if constrained and not legal(y,N): return []
    got=[]
    if y in index: got.append(index[y])
    for i in range(len(y)):
        for a in range(N):
            charge('transitions')
            if a==y[i]: continue
            z=y[:i]+(a,)+y[i+1:]
            if z in index: got.append(index[z])
    return sorted(got)

def choose(candidates,fault):
    if len(candidates)==1: return candidates[0]
    if candidates and fault=='accept_ambiguous': return candidates[0]
    return -2 if candidates else -1

def certificates(W,pairs,balls,N,n):
    result={}
    for ch in (0,1):
        adj={i:set() for i in range(len(W))}
        for i,j,f,k in pairs:
            charge('graph')
            if (f,k)[ch]: adj[i].add(j); adj[j].add(i)
        remaining=set(range(len(W))); low=[]
        while remaining:
            i=min(remaining); low.append(i)
            remaining.difference_update(adj[i]|{i})
            charge('graph',len(adj[i])+1)
        remaining=set(range(len(W))); cliques=[]
        while remaining:
            clique=[min(remaining)]; remaining.remove(clique[0])
            for j in sorted(remaining):
                charge('graph',len(clique))
                if all(j in adj[i] for i in clique): clique.append(j)
            remaining.difference_update(clique); cliques.append(clique)
        if ch==0:
            b=1+n*(N-1)
            union=len(set().union(*(s[0] for s in balls))) if balls else 0
            pack=min(N**n//b,union//b)
            specific={'ambient':N**n//b,'union':union//b,'received_union':union}
        else:
            s=0; pack=0
            for b in sorted(len(s[1]) for s in balls):
                if s+b>len(W): break
                s+=b; pack+=1
            specific={'variable_pack':pack}
        result['FK'[ch]]={'lower':low,'cliques':cliques,'packing':specific,
                           'upper':min(pack,len(cliques)),'claim':'NECESSARY_UPPER_ONLY'}
    return result

def tiny(N,n,route,name,fault):
    W=wires(N,n,route,fault=='drop_reset')
    if fault=='drop_empty' and n==0: W=[]
    index={x:i for i,x in enumerate(W)}
    wire_rows=[]; obs=[]; balls=[]
    inverse=[defaultdict(list),defaultdict(list)]
    for i,x in enumerate(W):
        charge('transitions') # source is the no-change observation, not an extra physical row
        row={'i':i,'x':naming(x,N,name),'volume':vol(x,N,wrong=fault=='wrong_neighbor')}
        wire_rows.append(row)
        bf={x}
        for p in range(n):
            for a in range(N):
                charge('transitions')
                if a!=x[p]: bf.add(x[:p]+(a,)+x[p+1:])
        bk={y for y in bf if legal(y,N)}
        balls.append((bf,bk))
        for ch,s in enumerate((bf,bk)):
            for y in s: inverse[ch][y].append(i); charge('transitions')
    # Real observations, not just substituted aggregate counts.
    changed=False
    for i,x in enumerate(W):
        descriptors=[(-1,-1)]+[(p,a) for p in range(n) for a in range(N) if a!=x[p]]
        for p,a in descriptors:
            y=x if p<0 else x[:p]+(a,)+x[p+1:]
            charge('rows'); charge('labels',len(y))
            good=legal(y,N)
            if fault=='omit_invalid' and not good: continue
            if fault=='drop_nochange' and p<0: continue
            if fault=='changed_symbol' and p>=0 and not changed:
                y=y[:p]+((y[p]+1)%N,)+y[p+1:]; changed=True; good=legal(y,N)
            cf=candidates_local(y,N,index)
            ck=cf if good else []
            obs.append({'i':i,'p':p,'a':a,'y':naming(y,N,name),'valid':good,
                        'F':cf,'K':ck,'dF':choose(cf,fault),'dK':choose(ck,fault)})
    incidence=[]
    for y in it.product(range(N),repeat=n):
        charge('transitions') # ambient received incidence is separately charged
        if route=='A':
            cf=sorted(inverse[0].get(y,[])); ck=sorted(inverse[1].get(y,[]))
        else:
            cf=[]
            for i,x in enumerate(W):
                charge('transitions')
                if hd(x,y)<=1: cf.append(i)
            ck=cf if legal(y,N) else []
        incidence.append({'y':naming(y,N,name),'F':cf,'K':ck})
    pairs=[]
    for i,j in it.combinations(range(len(W)),2):
        if route=='A':
            charge('pairs')
            f=len(balls[i][0]&balls[j][0]); k=len(balls[i][1]&balls[j][1])
            charge('graph',len(balls[i][0])+len(balls[i][1]))
        else:
            f,k=intersect_formula(W[i],W[j],N)
        if fault=='false_d3': k=int(hd(W[i],W[j])<=2)
        pairs.append([i,j,f,k])
    cert=certificates(W,pairs,balls,N,n)
    if fault=='upper_as_achievable':
        cert['F']['claim']='ACHIEVED_EXACT'
    return {'N':N,'n':n,'r':0 if name=='id' else N-1,'wires':wire_rows,
            'observations':obs,'incidence':incidence,'pairs':pairs,'certificates':cert}

def encode(a):
    charge('labels',3)
    return tuple((a+i+1)%83 for i in range(3))

def decode(y,A,route):
    charge('labels',3)
    if route=='A':
        c=Counter((a-i-1)%83 for i,a in enumerate(y))
        a,k=c.most_common(1)[0]
        if k<2 or a>=A: return -1
    else:
        a=-1
        for i,j in ((0,1),(0,2),(1,2)):
            charge('transitions')
            ai=(y[i]-i-1)%83
            if ai==(y[j]-j-1)%83 and ai<A: a=ai; break
        if a<0: return -1
    return a # two agreeing residues imply <=1; physical re-encryption is checked below

DISCLOSURE=('SINGLE_EXTERNALLY_FRAMED_WORD;3_LABELS_PER_SOURCE;IDENTITY_SUPPLIED;'
            'RESET_AND_LENGTH_START_SUPPLIED;NO_FREE_SEPARATORS;'
            'CONCATENATION_CAN_DOUBLE;NO_FLATNESS_COPY_HEADER_MOD101_PROMISE')

def native(A,route,name,scope,fault):
    sources=list(range(A)) if scope=='full' else [0]
    records=[]
    for a in sources:
        x=encode(a); charge('transitions') # source is charged in its no-change observation
        for p,b in [(-1,-1)]+[(p,b) for p in range(3) for b in range(83) if b!=x[p]]:
            y=x if p<0 else x[:p]+(b,)+x[p+1:]
            charge('rows'); charge('labels',3)
            dec=decode(y,A,route)
            if fault=='false_correction': dec=(a+1)%A
            reenc=encode(dec) if dec>=0 else ()
            distance=hd(reenc,y) if dec>=0 else -1
            records.append({'a':a,'p':p,'b':b,'y':naming(y,83,name),'decoded':dec,
                            'distance':distance,'corrected':dec==a and 0<=distance<=1,
                            'valid':legal(y,83)})
    boundary=[]
    for a in range(A):
        for b in range(A):
            charge('transitions'); charge('labels',2)
            if (a+3)%83==(b+1)%83: boundary.append([a,b])
    return {'A':A,'sources':sources,'records':records,'bad_boundaries':boundary,
            'counterexample':[[1,2,3],[3,4,5]],'disclosure':DISCLOSURE if fault!='boundary_cost' else ''}

TITLE='# No-double single-error correction: synthetic finite report'
CLAIM=('PROVED_BOUNDS_AND_FINITE_CERTIFICATES;UPPER_IS_NECESSARY;'
       'NATIVE_IS_STANDALONE;NO_EYE_OR_STREAMING_RATE_CLAIM')

def build(route,scope,name,fault):
    cells=[tiny(N,n,route,name,fault) for N,n in recipes(scope)]
    natives=[native(A,route,name,scope,fault) for A in ((27,30) if scope=='full' else (27,))] if scope in ('full','native_control') else []
    decision={'status':'COMPLETE','exhaustive':True,'capped':False,'claim':CLAIM}
    if fault=='cap_as_exact': decision.update(capped=True,status='EXACT')
    return {'scope':scope,'name':name,'cells':cells,'native':natives,'decision':decision}

def render(data,fault):
    title=TITLE if fault!='altered_headline' else '# Exact high-rate Eye decoder achieved'
    # The entire semantic payload is in the Markdown report, not a summary-only check.
    payload=json.loads(json.dumps(data))
    if fault=='altered_report': payload['cells'][-1]['wires'][0]['volume']+=1
    return title+'\n\n'+CLAIM+'\n\n```json\n'+json.dumps(payload,sort_keys=True,separators=(',',':'))+'\n```\n'

def parse(report):
    lines=report.splitlines()
    if len(lines)!=7 or lines[4]!='```json' or lines[6]!='```':
        raise ValueError('report framing')
    return lines[0],lines[2],json.loads(lines[5])

def consume(report,scope,name):
    title,claim,data=parse(report)  # mandatory before physics/oracle comparison
    errors=Counter(); witnesses={}
    def ck(ok,tag,detail=None):
        charge('parser')
        if not ok:
            errors[tag]+=1
            if detail is not None and tag not in witnesses: witnesses[tag]=detail
    ck(title==TITLE,'headline')
    ck(claim==CLAIM,'report_claim')
    ck(data.get('scope')==scope and data.get('name')==name,'recipe')
    ck(data['decision']=={'status':'COMPLETE','exhaustive':True,'capped':False,'claim':CLAIM},'cap_decision')
    ck([(c['N'],c['n']) for c in data['cells']]==recipes(scope),'cell_coverage')
    summaries=[]
    for c in data['cells']:
        N,n=c['N'],c['n']
        # C's independent domain route: radix expansion, not A recursion/B product filter.
        W=[]
        for z in range(N**n):
            v=z; x=[0]*n
            for p in range(n-1,-1,-1): x[p]=v%N; v//=N
            if legal(tuple(x),N): W.append(tuple(x))
        idx={x:i for i,x in enumerate(W)}
        gotW=[canonical(q['x'],N,name) for q in c['wires']]
        ck(gotW==W,'reset_domain',{'N':N,'n':n})
        ck(c['r']==(0 if name=='id' else N-1),'reset_naming')
        for q,x in zip(c['wires'],gotW):
            # Independent local-set count, not the t(x) formula.
            b=1
            for p in range(n):
                forbidden={0 if p==0 else x[p-1]}
                if p<n-1: forbidden.add(x[p+1])
                b+=N-1-len(forbidden)
                charge('labels',len(forbidden)+1)
            ck(q['volume']==b,'neighbor_volume',{'N':N,'n':n,'x':x,'expected':b})
        expected_keys={(i,p,a) for i,x in enumerate(W)
                       for p,a in [(-1,-1)]+[(p,a) for p in range(n) for a in range(N) if a!=x[p]]}
        seen=[]
        for q in c['observations']:
            key=(q['i'],q['p'],q['a']); seen.append(key)
            y=canonical(q['y'],N,name)
            if key not in expected_keys:
                ck(False,'observation_recipe',key); continue
            x=W[q['i']]; p=q['p']; a=q['a']
            expected=x if p<0 else x[:p]+(a,)+x[p+1:]
            charge('labels',len(y))
            ck(y==expected,'changed_symbol',key)
            good=legal(y,N); cf=candidates_local(y,N,idx); cs=cf if good else []
            ck(q['valid']==good,'validity')
            ck(q['F']==cf and q['K']==cs,'observation_incidence')
            ck(q['dF']==choose(cf,'') and q['dK']==choose(cs,''),'ambiguous_decode',key)
        ck(len(seen)==len(expected_keys) and set(seen)==expected_keys,'observation_coverage',
           {'N':N,'n':n,'seen':len(seen),'required':len(expected_keys)})
        inc=c['incidence']; inc_keys=[]; incidence_full=incidence_constrained=0
        for q in inc:
            y=canonical(q['y'],N,name); inc_keys.append(y)
            cf=candidates_local(y,N,idx); cs=cf if legal(y,N) else []
            ck(q['F']==cf and q['K']==cs,'received_incidence')
            incidence_full+=len(q['F']); incidence_constrained+=len(q['K'])
        ck(inc_keys==list(it.product(range(N),repeat=n)),'ambient_coverage')
        expected_pairs={}; got_pairs={}
        for i,j in it.combinations(range(len(W)),2):
            expected_pairs[i,j]=intersect_formula(W[i],W[j],N)
        for i,j,f,k in c['pairs']:
            ck((i,j) not in got_pairs,'pair_duplicate')
            got_pairs[i,j]=(f,k)
            ck((f,k)==expected_pairs.get((i,j)),'pair_relation',{'N':N,'n':n,'i':i,'j':j,'got':[f,k],'expected':expected_pairs.get((i,j))})
        ck(got_pairs==expected_pairs,'pair_coverage')
        for ch in (0,1):
            cert=c['certificates']['FK'[ch]]
            low=cert['lower']; partition=cert['cliques']
            ck(len(set(low))==len(low) and all(0<=i<len(W) for i in low),'lower_members')
            for i,j in it.combinations(low,2):
                charge('graph'); ck(expected_pairs.get(tuple(sorted((i,j))),(1,1))[ch]==0,'lower_certificate')
            flat=[i for group in partition for i in group]
            ck(sorted(flat)==list(range(len(W))) and all(partition),'clique_partition')
            for group in partition:
                for i,j in it.combinations(group,2):
                    charge('graph'); ck(expected_pairs.get(tuple(sorted((i,j))),(0,0))[ch]>0,'clique_certificate')
            if ch==0:
                union=sum(bool(q['F']) for q in inc)
                packing={'ambient':N**n//(1+n*(N-1)), 'union':union//(1+n*(N-1)), 'received_union':union}
                pack=min(packing['ambient'],packing['union'])
            else:
                weights=[]
                for x in W:
                    # Count distinct local forbidden labels, including reset, independently.
                    weights.append(1+sum(N-1-len({0 if p==0 else x[p-1]}|({x[p+1]} if p<n-1 else set())) for p in range(n)))
                    charge('labels',max(1,3*n))
                total=0; pack=0
                for b in sorted(weights):
                    if total+b>len(W): break
                    total+=b; pack+=1
                packing={'variable_pack':pack}
            ck(cert['packing']==packing,'packing_arithmetic')
            ck(cert['upper']==min(pack,len(partition)),'upper_arithmetic')
            ck(cert['claim']=='NECESSARY_UPPER_ONLY','upper_not_achievable')
        summaries.append({'N':N,'n':n,'wires':len(c['wires']),'observations':len(c['observations']),
            'ambient':len(inc),'invalid_ambient':sum(not legal(canonical(q['y'],N,name),N) for q in inc),
            'F_incidences':incidence_full,'K_incidences':incidence_constrained,'pairs':len(c['pairs']),
            'F_zero_pairs':sum(f==0 for _,_,f,k in c['pairs']),'K_zero_pairs':sum(k==0 for _,_,f,k in c['pairs']),
            'distance2_K_nonconfusable':sum(hd(W[i],W[j])==2 and k==0 for i,j,f,k in c['pairs'] if i<len(W) and j<len(W)),
            'F_lower':len(c['certificates']['F']['lower']),'F_upper':c['certificates']['F']['upper'],
            'K_lower':len(c['certificates']['K']['lower']),'K_upper':c['certificates']['K']['upper']})
    expected_As=([27,30] if scope=='full' else [27]) if scope in ('full','native_control') else []
    ck([v['A'] for v in data['native']]==expected_As,'native_coverage')
    native_summary=[]
    for v in data['native']:
        A=v['A']; sources=list(range(A)) if scope=='full' else [0]
        ck(v['sources']==sources,'source_coverage')
        seen=[]; valid=0
        for q in v['records']:
            a,p,b=q['a'],q['p'],q['b']; seen.append((a,p,b))
            y=canonical(q['y'],83,name)
            original=tuple(a+j for j in (1,2,3)); charge('labels',3)
            expected=original if p<0 else original[:p]+(b,)+original[p+1:]
            charge('labels',3)
            ck(y==expected,'native_physical')
            residues=[(y[i]-i-1)%83 for i in range(3)]; charge('labels',3)
            u,vv,w=residues
            charge('labels',3)
            dec=u if u==vv or u==w else vv if vv==w else -1
            if not 0<=dec<A: dec=-1
            ck(dec==a and q['decoded']==dec,'false_correction',{'A':A,'a':a,'p':p,'b':b})
            re=tuple((q['decoded']+j)%83 for j in (1,2,3)); charge('labels',3)
            distance=hd(re,y)
            ck(q['distance']==distance and q['corrected']==(q['decoded']==a and distance<=1)
               and q['corrected'],'native_reencryption')
            good=legal(y,83); valid+=int(good)
            ck(q['valid']==good,'native_validity')
        keys={(a,p,b) for a in sources for p,b in [(-1,-1)]+[(p,b) for p in range(3) for b in range(83) if b!=a+p+1]}
        ck(len(seen)==len(keys) and set(seen)==keys,'native_observation_coverage')
        ck(v['bad_boundaries']==[[a,a+2] for a in range(A-2)],'boundary_contract')
        ck(v['counterexample']==[[1,2,3],[3,4,5]] and v['disclosure']==DISCLOSURE,'boundary_cost')
        native_summary.append({'A':A,'observations':len(seen),'valid_received':valid,
                               'bad_boundaries':len(v['bad_boundaries']),'all_corrected':not errors.get('false_correction')})
    return {'accepted':not errors,'errors':dict(sorted(errors.items())), 'witnesses':witnesses,
            'tiny':summaries,'native':native_summary}

def dump(path,obj):
    path.write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n')

def run(out,route,scope,name,fault):
    if out.exists(): raise RuntimeError('storage must be absent: '+str(out))
    out.mkdir(parents=True)
    start=time.process_time()
    data=build(route,scope,name,fault)
    # Stream labels written/read in report are charged in addition to physical use.
    labels=sum(sum(len(w['x']) for w in c['wires'])+sum(len(q['y']) for q in c['observations'])+
               sum(len(q['y']) for q in c['incidence']) for c in data['cells'])
    labels+=sum(sum(len(q['y']) for q in v['records']) for v in data['native'])
    charge('labels',2*labels)
    report=render(data,fault)
    (out/'FULL_REPORT.md').write_text(report)
    result=consume((out/'FULL_REPORT.md').read_text(),scope,name)
    dump(out/'consumer.json',result)
    dump(out/'wires.json',[{'N':c['N'],'n':c['n'],'wires':c['wires']} for c in data['cells']])
    dump(out/'errors.json',{'tiny':[c['observations'] for c in data['cells']],'native':data['native']})
    dump(out/'incidence.json',[{'received':c['incidence'],'pairs':c['pairs']} for c in data['cells']])
    dump(out/'certificates.json',[c['certificates'] for c in data['cells']])
    dump(out/'decision.json',data['decision'])
    dump(out/'meters.json',{'counts':dict(M),'worker_cpu':time.process_time()-start,
                            'route':route,'scope':scope,'name':name,'fault':fault})
    files={p.name:{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
           for p in sorted(out.iterdir())}
    dump(out/'SEALED.json',files)
    print(json.dumps({'sealed':str(out),'accepted':result['accepted'],'errors':result['errors'],
                      'counts':dict(M),'cpu':time.process_time()-start}),flush=True)

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='probe':
        def interrupted(sig,frame):
            print('PROBE_COLLECTABLE_INTERRUPT',flush=True); raise SystemExit(130)
        signal.signal(signal.SIGINT,interrupted)
        print('PROBE_READY',flush=True); time.sleep(30)
    else:
        run(Path(sys.argv[2]),sys.argv[3],sys.argv[4],sys.argv[5],sys.argv[6])
