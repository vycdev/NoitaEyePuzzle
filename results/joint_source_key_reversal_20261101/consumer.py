print('JOINT833_CONSUMER_ENTRY',flush=True)
import faulthandler,signal,os,sys
faulthandler.enable();signal.alarm(0)
from pathlib import Path
BASE=Path(__file__).resolve().parent;sys.path.insert(0,str(BASE))
for z in ('TMPDIR','TMP','TEMP'):os.environ[z]=str(BASE/'generated/tmp')
os.environ['XDG_CACHE_HOME']=str(BASE/'generated/cache')
import json,hashlib,itertools
from fractions import Fraction as F

def canon(x):
    return json.dumps(x,sort_keys=True,separators=(',',':'),default=str)
def restore(m):
    for k in m['keys']:
        k['nu']=list(map(F,k['nu']));k['rho']=list(map(F,k['rho']));k['T']=[list(map(F,r)) for r in k['T']]
    m['weights']=list(map(F,m['weights']));return m
def loadmodels(p):return [restore(m) for m in json.loads(p.read_bytes())]
def require(x,reason):
    if not x:raise ValueError(reason)
def parse_report(path,trace):
    """The actual full report is always entered BEFORE any physical oracle."""
    trace.append('FINAL_CONSUMER_ENTERED');models=[];dec={};law={};current=None
    lines=path.read_text().splitlines()
    require(lines[0]=='# Joint reversal full finite report v1','REPORT_SCHEMA')
    for line in lines[1:]:
        if line.startswith('MODEL '):
            m=restore(json.loads(line[6:]));current=m['id'];models.append(m)
        elif line.startswith('DECISION '):dec[current]=json.loads(line[9:])
        elif line.startswith('|') and not line.startswith('|observer') and not line.startswith('|---'):
            _,oi,n,y,p,_=line.split('|');z=(current,int(oi),int(n),tuple(json.loads(y)))
            require(z not in law,'REPORT_DUPLICATE');law[z]=F(p)
    trace.append('FULL_REPORT_PARSED');return models,dec,law
def checks(m):
    N=m['n'];ks=m['keys'];s=m['star'];th=m['theta'];bar=m['kbar']
    require(sorted(th)==list(range(N)) and all(th[th[x]]==x for x in range(N)),'THETA')
    require(sorted(bar)==list(range(len(ks))) and all(bar[bar[j]]==j for j in range(len(ks))),'KEY_INVOLUTION')
    require(sum(m['weights'])==1 and min(m['weights'])>=0,'KEY_MASS')
    fields={x:True for x in ('inverse_pair','full_markov_source_factor','invariant_independent_reset','key_pair_weights','even_unchanged_reader','persistent_key')}
    fields['persistent_key']=m['policy']=='persistent'
    for j,k in enumerate(ks):
        z=ks[bar[j]]
        for p in k['U']:require(sorted(p)==list(range(N)),'NOT_BIJECTION')
        require(sum(k['rho'])==1 and min(k['rho'])>=0,'RESET_MASS')
        require(sum(k['nu'])==1 and min(k['nu'])>=0,'SOURCE_MASS')
        require(all(sum(r)==1 and min(r)>=0 for r in k['T']),'KERNEL')
        fields['key_pair_weights'] &= m['weights'][j]==m['weights'][bar[j]]
        for a in (0,1):
            inv=[k['U'][a].index(x) for x in range(N)]
            fields['inverse_pair'] &= [z['U'][s[a]][th[x]] for x in range(N)]==[th[inv[x]] for x in range(N)]
            fields['invariant_independent_reset'] &= [k['rho'][k['U'][a][x]] for x in range(N)]==k['rho']
            fields['full_markov_source_factor'] &= k['nu'][a]==z['nu'][s[a]]
            fields['full_markov_source_factor'] &= sum(k['nu'][b]*k['T'][b][a] for b in (0,1))==k['nu'][a]
            for b in (0,1):
                fields['full_markov_source_factor'] &= k['nu'][a]*k['T'][a][b]==z['nu'][s[b]]*z['T'][s[b]][s[a]]
        fields['invariant_independent_reset'] &= all(k['rho'][x]==z['rho'][th[x]] for x in range(N))
        for oi,o in enumerate(m['observers']):
            g=k['readers'][oi] if k['readers'] is not None else o['reader'];h=z['readers'][oi] if z['readers'] is not None else o['reader']
            if o['timing']=='edge':eq=all(g[x][y]==h[th[y]][th[x]] for x in range(N) for y in range(N))
            else:eq=all(g[x]==h[th[x]] for x in range(N))
            fields['even_unchanged_reader'] &= eq
    return {k:bool(v) for k,v in fields.items()}
def expectedkeys(m):
    for oi,o in enumerate(m['observers']):
        for n in range(m['maxn']+1):
            size=n+int(o['timing']=='boundary')
            for word in itertools.product(range(o['alphabet']),repeat=size):yield (m['id'],oi,n,word)
def observation(m,r,oi):
    o=m['observers'][oi];v=[]
    indices=range(r['n']+1) if o['timing']=='boundary' else range(1,r['n']+1) if o['timing']=='post' else range(r['n'])
    for t in indices:
        k=m['keys'][r['ks'][t]];g=o['reader'] if k['readers'] is None else k['readers'][oi]
        v.append(g[r['path'][t]][r['path'][t+1]] if o['timing']=='edge' else g[r['path'][t]])
    return tuple(v)
def validate(root):
    trace=[]
    try:
        models,dec,reported=parse_report(root/'REPORT.md',trace)
        physical=loadmodels(root/'SEMANTIC.json');require(canon(models)==canon(physical),'REPORT_SEMANTICS')
        require(canon(dec)==canon(json.loads((root/'DECISIONS.json').read_bytes())),'REPORT_DECISION')
        laws={}
        for line in (root/'LAWS.jsonl').read_text().splitlines():
            r=json.loads(line);z=(r['model'],r['oi'],r['n'],tuple(r['y']))
            require(z not in laws,'LAW_DUPLICATE');laws[z]=F(r['mass'])
        require(laws==reported,'REPORT_PROBABILITY')
        require(set(laws)==set(z for m in models for z in expectedkeys(m)),'ZERO_SUPPORT_COMPLETENESS')
        zero={r['model']:r['bits'] for r in map(json.loads,(root/'ZEROS.jsonl').read_text().splitlines())}
        for m in models:
            mid=m['id'];p=checks(m);d=dec[mid]
            require(d['premises']==p,'ACTUAL_PREMISE_VIOLATION')
            contract=all(p.values());require(d['contract']==contract,'CONTRACT_INTERFACE')
            require(d['prediction']==('REVERSIBLE' if contract else 'NO_CONTRACT'),'FALSE_PREDICTION')
            require(m['complete'] and d['exact'],'CAP_CALLED_EXACT')
            zz=[];diff=[]
            for z in expectedkeys(m):
                _,oi,n,y=z;mass=laws[z];require(mass>=0,'NEGATIVE_MASS');zz.append('1' if mass==0 else '0')
                backward=laws[mid,oi,n,y[::-1]]
                if mass!=backward:diff.append([oi,n,list(y),str(mass),str(backward)])
            require(zero[mid]==''.join(zz),'ZERO_STREAM')
            require(diff==d['discrepancies'] and d['finite_reversible']==(not diff),'SUPPRESSED_DISCREPANCY')
            require(not contract or not diff,'THEOREM_CONCLUSION')
            require(d['rows']==sum(1 for _ in expectedkeys(m)),'ROW_COUNT')
            for oi in range(len(m['observers'])):
                for n in range(m['maxn']+1):require(sum(v for (mm,oo,nn,y),v in laws.items() if mm==mid and oo==oi and nn==n)==1,'NORMALIZATION')
        trace.append('INTERFACE_AND_INTEGRITY_CHECKED')
        # Only now start the generic physical/path oracle, after full consumer parsing.
        trace.append('PHYSICAL_ORACLE_STARTED');byid={m['id']:m for m in models}
        reference={z:F(0) for m in models for z in expectedkeys(m)};seen=set();endpoints={}
        for line in (root/'PATHS.jsonl').read_text().splitlines():
            r=json.loads(line);m=byid[r['model']];n=r['n'];a=r['a'];seq=r['ks'];path=r['path'];j=seq[0]
            ident=(m['id'],n,tuple(a),tuple(seq),r['x0']);require(ident not in seen,'PATH_DUPLICATE');seen.add(ident)
            require(n<=m['maxn'] and len(a)==n and len(seq)==n+1 and len(path)==n+1,'PATH_SHAPE')
            require(all(b in (0,1) for b in a) and all(0<=b<len(m['keys']) for b in seq) and all(0<=x<m['n'] for x in path),'PATH_DOMAIN')
            require(path[0]==r['x0'],'START_ENDPOINT')
            if m['policy']=='persistent':require(all(b==j for b in seq),'KEY_RESAMPLED_EACH_STEP')
            k=m['keys'][j];mass=k['rho'][r['x0']]
            if a:
                mass*=k['nu'][a[0]]
                for t in range(1,n):mass*=k['T'][a[t-1]][a[t]]
            mass*=m['weights'][j] if m['policy']=='persistent' else __import__('math').prod(m['weights'][b] for b in seq)
            require(mass==F(r['mass']),'PHYSICAL_SOURCE_MASS')
            for t,b in enumerate(a):require(m['keys'][seq[t+1]]['U'][b][path[t]]==path[t+1],'UNOBSERVED_ENDPOINT_OR_ACTION')
            ep=(m['id'],n,path[-1]);endpoints[ep]=endpoints.get(ep,F(0))+mass
            for oi in range(len(m['observers'])):reference[m['id'],oi,n,observation(m,r,oi)]+=mass
        expected=0
        for m in models:
            for n in range(m['maxn']+1):
                expected+=2**n*m['n']*(len(m['keys']) if m['policy']=='persistent' else len(m['keys'])**(n+1))
        require(len(seen)==expected,'PHYSICAL_PATH_COMPLETENESS')
        require(reference==laws,'PHYSICAL_LAW_MISMATCH')
        for m in models:
            if checks(m)['invariant_independent_reset']:
                for n in range(m['maxn']+1):
                    for x in range(m['n']):
                        target=sum(w*k['rho'][x] for w,k in zip(m['weights'],m['keys']))
                        require(endpoints.get((m['id'],n,x),F(0))==target,'WRONG_ENDPOINT_DISTRIBUTION')
        trace.append('PHYSICAL_ORACLE_PASSED')
        return dict(status='PASS',trace=trace,models=len(models),law_rows=len(laws),paths=len(seen),zero_rows=sum(v==0 for v in laws.values()))
    except Exception as e:return dict(status='REJECT',reason=str(e),trace=trace)
if __name__=='__main__':
    out=validate(Path(sys.argv[1]));(Path(sys.argv[1])/'CONSUMER.json').write_text(canon(out)+'\n');print(canon(out),flush=True)
    raise SystemExit(0 if out['status']=='PASS' else 1)
