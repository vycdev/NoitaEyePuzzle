"""Independent notes-first fingerprint counters. Historical computation is not imported."""
from __future__ import annotations
import argparse, collections, datetime as dt, hashlib, itertools, json, math, os
from pathlib import Path
import subprocess, time
for _thread_variable in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:
    os.environ[_thread_variable]='1'
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/card_redteam_20261029'
GEN=OUT/'generated'
OPEN=[24,24,24,5,9,5,20,20,20]
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
SCALARS={'flatness':155.447,'b':110.904,'bc':92.269,'T_b':7116.509,'T_bc':6863.093,'EW_b':.088}
THRESHOLDS={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def save(name,x):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def checkpoint(stage):
    b=json.loads((OUT/'CLOCK_BASE.json').read_text());now=dt.datetime.now(dt.timezone.utc)
    charged=max((now-dt.datetime.fromisoformat(b['start_utc'])).total_seconds(),time.monotonic()-b['monotonic']+b['initial_charge'])
    q={'stage':stage,'utc':now.isoformat(),'charged_seconds':charged}
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
    print(json.dumps(q),flush=True)
    if charged>10800:raise RuntimeError('owner time cap exceeded')
    return charged

def env():
    e=os.environ.copy()
    for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:e[k]='1'
    for k,s in [('TMPDIR','tmp'),('XDG_CACHE_HOME','cache'),('PYTHONPYCACHEPREFIX','pycache')]:
        p=GEN/s;p.mkdir(parents=True,exist_ok=True);e[k]=str(p)
    e['PYTHONDONTWRITEBYTECODE']='1';e['NOITA_DATA_ROOT']=os.environ.get('NOITA_DATA_ROOT','/Users/vycdev/code/NoitaEyePuzzle')
    return e

def quantile(xs,p):
    s=sorted(xs);return s[max(0,math.ceil(p*len(s))-1)]

def flat(values,bins):
    c=collections.Counter(values);n=sum(c.values())
    return (bins*sum(x*x for x in c.values())-n*n)/n if n else None

def midranks(v):
    result=[0.]*len(v);order=sorted(range(len(v)),key=v.__getitem__);at=0
    while at<len(v):
        end=at+1
        while end<len(v) and v[order[end]]==v[order[at]]:end+=1
        for j in order[at:end]:result[j]=(at+end-1)/2
        at=end
    return result

def rho(x,y):
    a,b=midranks(x),midranks(y);am=sum(a)/len(a);bm=sum(b)/len(b)
    return math.fsum((u-am)*(v-bm) for u,v in zip(a,b))/math.sqrt(math.fsum((u-am)**2 for u in a)*math.fsum((v-bm)**2 for v in b))

def scalars(S,H):
    repeat=[set() for _ in S]
    for h in H:
        repeat[h['i']].update(range(h['start'],h['end']))
        repeat[h['j']].update(range(h['other_start'],h['other_end']))
    b=[set(range(OPEN[i])) for i in range(len(S))];bc=[x|y for x,y in zip(b,repeat)]
    def kept(mask):return [x for i,s in enumerate(S) for t,x in enumerate(s) if t not in mask[i]]
    def pairs(mask):return [(s[t],s[t+1]) for i,s in enumerate(S) for t in range(len(s)-1) if t not in mask[i] and t+1 not in mask[i]]
    east=collections.Counter(x for i,s in enumerate(S) if i%2==0 for t,x in enumerate(s) if t not in b[i])
    west=collections.Counter(x for i,s in enumerate(S) if i%2 for t,x in enumerate(s) if t not in b[i])
    p,q=pairs(b),pairs(bc)
    out={'flatness':flat(itertools.chain.from_iterable(S),83),'b':flat(kept(b),83),'bc':flat(kept(bc),83),'T_b':flat(p,83*82),'T_bc':flat(q,83*82),'EW_b':rho([east[x] for x in range(83)],[west[x] for x in range(83)]),'doubles':sum(a==b for s in S for a,b in zip(s,s[1:]))}
    return out,{'all_positions':sum(map(len,S)),'b_positions':len(kept(b)),'bc_positions':len(kept(bc)),'b_pairs':len(p),'bc_pairs':len(q),'repeat_positions':sum(map(len,repeat))}

def exact_ae(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE

def directed(H):
    edges=[]
    for k,h in enumerate(H):
        f=dict(h['arrows']);rev={y:x for x,y in f.items()}
        edges.extend([(h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*k),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],rev,2*k+1)])
    return edges

def noncommuting(H):
    maps=[dict(h['arrows']) for h in H];n=0;opportunities=0
    for i,f in enumerate(maps):
        for j in range(i):
            if exact_ae(H[i]) and exact_ae(H[j]):continue
            g=maps[j]
            for x in f.keys()&g.keys():
                u=g.get(f[x]);v=f.get(g[x])
                if u is not None and v is not None:opportunities+=1;n+=u!=v
    return n,opportunities

def triangles(S,H):
    es=directed(H);adj=collections.defaultdict(list)
    for e in es:adj[e[0]].append(e)
    best=0;bad=0;cert=None;cae=None
    # Each orientation/root is deliberately checked; max support is orientation invariant.
    for e in es:
        a,b,lo,hi,d,f,c=e
        for z in adj[b]:
            if z[1]==a:continue
            low=max(lo,z[2]-d);high=min(hi,z[3]-d)
            if low>=high:continue
            for w in adj[z[1]]:
                if w[1]!=a or d+z[4]+w[4]!=0:continue
                l=max(low,w[2]-d-z[4]);r=min(high,w[3]-d-z[4])
                if l>=r:continue
                labels=set(S[a][l:r]);agree=fail=0
                for x in labels:
                    y=f[x];v=z[5][y];out=w[5][v];agree+=out==x;fail+=out!=x
                bad+=fail
                q={'codes':[c,z[6],w[6]],'overlap':[l,r],'agree':agree,'fail':fail}
                if fail==0 and agree>best:best=agree;cert=q
                # Explicit A (E4->W4), C (W4->E5), E^-1.
                if (a,b,z[1])==(6,7,8) and all(exact_ae(H[code//2]) for code in q['codes']) and (e[2],z[2],w[2])==(67,67,68):cae=q
    return best,bad,cert,cae

def closures(S,H,limit=69,seconds=10):
    es=directed(H);adj=collections.defaultdict(list)
    for e in es:adj[e[0]].append(e)
    count=nodes=0;start=time.monotonic();capped=False
    # A unique smallest message is the root. Of its two orientations, keep the
    # one with first directed code < inverse last code; no relation-string set.
    def dfs(root,at,seen,offset,lo,hi,first,last,depth):
        nonlocal count,nodes,capped
        nodes+=1
        if nodes%16384==0 and time.monotonic()-start>seconds:capped=True;return
        for e in adj[at]:
            a,b,s,t,d,f,code=e
            if code==(last^1):continue
            l=max(lo,s-offset);r=min(hi,t-offset)
            if l>=r:continue
            nd=depth+1;off=offset+d
            if b==root:
                if nd>=2 and nd<=8 and off==0 and first<(code^1):
                    count+=1
                    if limit and count>=limit:return
            elif nd<8 and b>root and not (seen>>b)&1:
                dfs(root,b,seen|(1<<b),off,l,r,first,code,nd)
            if capped or (limit and count>=limit):return
    for root in range(len(S)):
        for e in adj[root]:
            if e[1]<=root:continue
            dfs(root,e[1],(1<<root)|(1<<e[1]),e[4],e[2],e[3],e[6],e[6],1)
            if capped or (limit and count>=limit):return count,('UNKNOWN' if capped else 'AT_LEAST'),nodes
    return count,('UNKNOWN' if capped else 'EXACT'),nodes

def score(packet,exact=False):
    S,H=packet['S'],packet['H'];out,masks=scalars(S,H)
    offsets=collections.defaultdict(set)
    for h in H:offsets[h['i'],h['j']].add(h['offset'])
    nc,opp=noncommuting(H);tri,fail,cert,cae=triangles(S,H);cl,status,nodes=closures(S,H,0 if exact else 69)
    out.update(passages=len(H),extras=sum(not exact_ae(h) for h in H),max_offsets=max(map(len,offsets.values()),default=0),closures=cl,closure_status=status,noncommuting=nc,triangle_agreements=tri,triangle_failures=fail)
    hits={k:(None if k=='closures' and status=='UNKNOWN' and out[k]<v else out[k]>=v) for k,v in THRESHOLDS.items()}
    hits['triangle_agreements']=hits['triangle_agreements'] and fail==0
    out['hits']=hits;out['joint']=False if False in hits.values() else None if None in hits.values() else True
    return out,{'masks':masks,'noncommuting_opportunities':opp,'triangle':cert,'C_after_A_equals_E':cae,'closure_nodes':nodes}

def summarize(rows):
    n=len(rows);summary={'n':n,'scalars':{},'structure':{},'joint':[sum(x['joint'] is True for x in rows),sum(x['joint'] is not False for x in rows)],'doubles':sum(x['doubles'] for x in rows)}
    for k,v in SCALARS.items():
        vals=[x[k] for x in rows];lo=quantile(vals,.025);hi=quantile(vals,.975)
        summary['scalars'][k]={'central95':[lo,hi],'central50':[quantile(vals,.25),quantile(vals,.75)],'median':quantile(vals,.5),'eye':v,'pass':lo<=v<=hi,'le':sum(x<=v for x in vals),'ge':sum(x>=v for x in vals)}
    need=math.ceil(.1*n)
    for k in THRESHOLDS:
        low=sum(x['hits'][k] is True for x in rows);high=sum(x['hits'][k] is not False for x in rows)
        summary['structure'][k]={'hits':[low,high],'required':need,'pass':True if low>=need else False if high<need else None}
    summary['failed']=[k for k,v in summary['scalars'].items() if not v['pass']]+[k for k,v in summary['structure'].items() if v['pass'] is False]+(['doubles'] if summary['doubles'] else [])
    summary['pass']=not summary['failed'] and all(x['pass'] is True for x in summary['structure'].values())
    return summary

def glyphs():
    raw=ROOT/'data/raw/ngraham_eyes.json';src=json.loads(raw.read_text())['messages'];S=[];checks=[]
    derived=json.loads((ROOT/'data/derived/messages.json').read_text())['messages']
    for name in NAMES:
        rows=[list(map(int,s)) for s in src[name].split('5') if s];vals=[];used=set()
        for rp in range(0,len(rows),2):
            top=rows[rp];bottom=rows[rp+1] if rp+1<len(rows) else []
            for c in range(0,max(len(top),len(bottom)),3):
                for coords in [[(rp,c),(rp,c+1),(rp+1,c)],[(rp+1,c+2),(rp+1,c+1),(rp,c+2)]]:
                    if all(r<len(rows) and k<len(rows[r]) for r,k in coords):
                        digits=[rows[r][k] for r,k in coords];vals.append(25*digits[0]+5*digits[1]+digits[2]);used.update(coords)
        assert len(used)==sum(map(len,rows));assert vals==derived[name]['values'];assert all(0<=x<83 for x in vals)
        S.append(vals[1:]);checks.append({'name':name,'glyphs':len(used),'trigrams':len(vals),'all_values_match_derived':True})
    return {'S':S,'raw_sha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'checks':checks}

def stage1():
    checkpoint('stage1_before');g=glyphs();save('generated/eye_from_raw.json',{'S':g['S']})
    dest=GEN/'eye_detected.json';subprocess.run(['node','--single-threaded','--v8-pool-size=1','scripts/card_redteam_20261029.cjs','detect',str(GEN/'eye_from_raw.json'),str(dest)],check=True,env=env(),cwd=ROOT)
    p=json.loads(dest.read_text());s,details=score(p,True)
    exact_expected={'flatness':155.4469328140214,'b':110.9041095890411,'bc':92.26900584795321,'T_b':7116.508650519031,'T_bc':6863.093117408906,'EW_b':.08782557042401293}
    matches={k:abs(s[k]-v)<1e-9 and round(s[k],3)==SCALARS[k] for k,v in exact_expected.items()}
    matches.update({k:s[k]==v for k,v in {'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119}.items()})
    matches['C_after_A_equals_E']=details['C_after_A_equals_E'] is not None and (details['C_after_A_equals_E']['agree'],details['C_after_A_equals_E']['fail'])==(25,0)
    save('STAGE1.json',{'verdict':'REPLICATED' if all(matches.values()) else 'DISCREPANCY','matches':matches,'score':s,'details':details,'raw_reconstruction':{k:v for k,v in g.items() if k!='S'},'detector_cuts':p['cuts']})
    checkpoint('stage1_after');print(json.dumps({'stage1_matches':matches,'score':s}))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('command');args=parser.parse_args()
    if args.command=='stage1':stage1()
    elif args.command=='clock':checkpoint('manual')
