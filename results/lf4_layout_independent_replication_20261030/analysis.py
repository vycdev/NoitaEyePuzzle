import collections, fractions, itertools, json, math, os, pathlib, statistics, subprocess, sys
from scipy.stats import binom
import floors
P=pathlib.Path(__file__).resolve().parent
CELLS=('baseline','length','depth','both')
F=fractions.Fraction

def count(S):
    hits=[0]*64; opportunities=[0]*64; hist=collections.Counter(); eligible=templates=0
    for i,j in itertools.combinations(range(len(S)),2):
        a,b=S[i],S[j]; end=min(len(a),len(b)); d=0
        while d<end and a[d]==b[d]: d+=1
        if d==0 or d==end: continue
        flags=[]
        for k in range(1,min(64,end-d-1)+1):
            opportunities[k-1]+=1
            equal=a[d+k]==b[d+k]; hits[k-1]+=equal; flags.append(equal)
        for v,g in itertools.groupby(flags):
            n=sum(1 for _ in g)
            if v: hist[n]+=1
        if d==24 and end>=49:
            eligible+=1
            templates+=int([a[t]==b[t] for t in range(24,49)]==[False]*4+[True]*4+[False]*4+[True]*13)
    den=sum(hits[:32]); num=sum(hits[:8])
    return {'lag_counts':hits,'opportunities':opportunities,'S2':den,'E8':[num,den] if den else None,'run_histogram':dict(sorted(hist.items())),'eligibility':eligible,'templates':templates}

def verify(S,m):
    hits=[0]*64; opp=[0]*64
    for a,b in itertools.combinations(S,2):
        end=min(len(a),len(b)); d=next((i for i in range(end) if a[i]!=b[i]),end)
        if d==0 or d==end: continue
        for lag in range(1,65):
            if d+lag<end:
                opp[lag-1]+=1; hits[lag-1]+=int(a[d+lag]==b[d+lag])
    den=sum(hits[:32]); num=sum(hits[:8])
    assert m['lag_counts']==hits and m['opportunities']==opp and m['S2']==den and m['E8']==([num,den] if den else None), 'score mismatch'

def score(row):
    h=row.get('H')
    if h is None: h=json.loads(subprocess.run(['node',str(P/'detect_one.cjs')],input=json.dumps(row['S']),capture_output=True,text=True,check=True).stdout)
    m=count(row['S']); verify(row['S'],m); f=floors.evaluate(row['S'],h)
    ae={str(t):('out_of_range' if t[2]+t[4]>len(row['S'][t[0]]) or t[3]+t[4]>len(row['S'][t[1]]) else 'present' if any((x['i'],x['j'],x['start'],x['other_start'],x['length'])==t for x in h) else 'absent') for t in sorted(floors.AE)}
    return {k:row[k] for k in ('index','trial','cell','truth','null','language','book','lengths','depths','draw')}|{'measure':m,'floors':f,'templates_AE':ae,'doubles':sum(a==b for s in row['S'] for a,b in zip(s,s[1:]))}

def sign(v):
    pos=sum(x is not None and x>0 for x in v); neg=sum(x is not None and x<0 for x in v); ties=sum(x is not None and x==0 for x in v); missing=sum(x is None for x in v); n=pos+neg
    return {'plus':pos,'minus':neg,'ties':ties,'missing':missing,'p':min(1,2*sum(math.comb(n,k) for k in range(min(pos,neg)+1))/2**n) if n else 1}

def power(v):
    vals=[float(x) for x in v if x is not None]; center=statistics.median(vals) if vals else 0; out={}
    for shift in (.1,-.1):
        res=[x-center+shift for x in vals]; pp=sum(x>0 for x in res)/len(v); pm=sum(x<0 for x in res)/len(v); po=1-pp-pm; q=1-po; total=0.
        if q:
            for n in range(1,33):
                for k in range(n+1):
                    if sign([1]*k+[-1]*(n-k))['p']<=.025+1e-15: total+=binom.pmf(n,32,q)*binom.pmf(k,n,pp/q)
        out[str(shift)]={'power':total,'plus_probability':pp,'minus_probability':pm,'tie_or_missing_probability':po,'median':center}
    return out

def summary(rows,stage):
    by={(r['index'],r['cell'],r['truth']):r for r in rows if not r['null']}; groups=sorted({r['index'] for r in rows}); gaps={}
    for i in groups:
        gaps[i]={}
        for c in CELLS:
            a=by[i,c,'K0']['measure']['E8']; b=by[i,c,'LF4']['measure']['E8']; gaps[i][c]=F(*a)-F(*b) if a and b else None
    changes={c:[(gaps[i][c]-gaps[i]['baseline'] if gaps[i][c] is not None and gaps[i]['baseline'] is not None else None) for i in groups] for c in ('length','depth','both')}
    signs={c:sign(v) for c,v in changes.items()}; order=sorted(('length','depth'),key=lambda c:signs[c]['p']); signs[order[0]]['holm']=min(1,2*signs[order[0]]['p']);signs[order[1]]['holm']=max(signs[order[0]]['holm'],signs[order[1]]['p'])
    cells={}
    for c in CELLS:
        cells[c]={}
        for arm in ('LF4','K0'):
            for null in (False,True):
                a=[r for r in rows if (r['cell'],r['truth'],r['null'])==(c,arm,null)]
                cells[c][arm+('_null' if null else '')]={'n':len(a),'E8_counts':[r['measure']['E8'] for r in a], 'S2':sum(r['measure']['S2'] for r in a),'opportunities':sum(sum(r['measure']['opportunities'][:32]) for r in a),'floors':{k:sum(r['floors']['hits'][k] for r in a) for k in floors.LIMIT},'joint':sum(r['floors']['joint'] for r in a),'doubles':sum(r['doubles'] for r in a),'AE':dict(collections.Counter(v for r in a for v in r['templates_AE'].values()))}
    powers={c:power(changes[c]) for c in ('length','depth')}
    return {'stage':stage,'groups':len(groups),'signs':signs,'power':powers,'pass':all(x['power']>=.8 for a in powers.values() for x in a.values()),'gaps':{str(i):{c:str(x) if x is not None else None for c,x in v.items()} for i,v in gaps.items()},'cells':cells}

def render(s,verdict):
    return '# Independent layout replication\n\n'+verdict+'\n\n```json\n'+json.dumps(s,sort_keys=True,indent=2)+'\n```\n'

def run(src,dst,n,ns,stage):
    subprocess.run(['node',str(P/'validate.cjs'),str(src),str(n),str(ns)],check=True)
    rows=[json.loads(x) for x in pathlib.Path(src).read_text().splitlines()]
    # Independent topology checks, not the generator's target function.
    blocks=[({0,1,2},{3,4,5,6,7,8}),({3},{5},{4,6,7,8}),({4},{6,7,8}),({6},{7},{8}),({0},{1},{2})]
    for r in rows:
        for i,j in itertools.combinations(range(9),2):
            node=next(k for k,children in enumerate(blocks) if any(i in x and j in y or j in x and i in y for x,y in itertools.combinations(children,2)))
            a,b=r['S'][i],r['S'][j]; d=0
            while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
            assert d==r['depths'][node]
    data=[score(r) for r in rows]
    lookup={(r['index'],r['cell'],r['truth']):r for r in data if not r['null']}
    for i in range(n):
        for a,b in (('baseline','length'),('depth','both')):
            for arm in ('LF4','K0'):
                x=lookup[i,a,arm]['measure'];y=lookup[i,b,arm]['measure']
                assert (x['E8'],x['S2'],x['lag_counts'][:32],x['opportunities'][:32])==(y['E8'],y['S2'],y['lag_counts'][:32],y['opportunities'][:32]), 'IMPLEMENTATION_DISCREPANCY'
    s=summary(data,stage); verdict=('PILOT_PASS' if s['pass'] else 'PILOT_STOP') if stage=='pilot' else ('LAYOUT_SENSITIVE' if any(s['signs'][c]['holm']<=.05 for c in ('length','depth')) else 'NOT_ESTABLISHED')
    dst=pathlib.Path(dst);dst.mkdir(parents=True,exist_ok=True)
    for name,obj in [('scores.json',data),('summary.json',s)]: (dst/name).write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
    (dst/'report.md').write_text(render(s,verdict));return s
if __name__=='__main__':run(sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5])
