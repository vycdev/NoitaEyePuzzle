"""Fixed-work proposal profiling; no selection or evaluator access."""
import collections,hashlib,json,os,resource,struct,subprocess,sys,time
from pathlib import Path
for n in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[n]='1'
sys.set_int_max_str_digits(0)
from scipy.stats import beta
from source_probability417 import probability
ROOT=Path(__file__).resolve().parent
P=Path('/Users/vycdev/code/NoitaEyePuzzle-lane5/results/ciphertext_only_rung_n9_20261029')
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(seq):
    d={};return tuple(d.setdefault(x,len(d)) for x in seq)
def parse(fields,p):
    n,a,m=p['n'],p['a'],p['m']; S,R,F=[list(map(int,x.split(','))) for x in fields[:3]]
    pairs=[list(map(int,x.split(','))) for x in fields[3:]]
    if len(S)!=n or sorted(S)!=list(range(n)) or len(R)!=a or sorted(set(R))!=R or any(x<0 or x>=n for x in R) or len(F)!=p['f'] or sorted(set(F))!=F or not set(R)<=set(F) or any(x<0 or x>=n for x in F) or len(pairs)!=a:raise ValueError('invalid factor')
    U=[]
    for letter,ps in enumerate(pairs):
        if len(ps)!=2*m:raise ValueError('action length')
        u=S.copy()
        for x,y in zip(ps[::2],ps[1::2]):
            if x==y or min(x,y)<0 or max(x,y)>=n:raise ValueError('invalid coordinate')
            u[x],u[y]=u[y],u[x]
        if R[letter] in [u[r] for r in R]:raise ValueError('no-double violation')
        U.append(u)
    return S,R,F,pairs,U
def decode(key,ct,n):
    _,R,_,_,U=key;out=[];depth=0
    for row in ct:
        D=list(range(n));t=[]
        for c in row:
            try:a=[D[x] for x in R].index(c)
            except ValueError:return depth,None
            t.append(a);depth+=1;D=[D[x] for x in U[a]]
        out.append(t)
    return depth,out
def physical(key,text,n):
    _,R,_,_,U=key; inv=[]
    for u in U:
        v=[0]*n
        for site,card in enumerate(u):v[card]=site
        inv.append(v)
    out=[]
    for row in text:
        positions=list(range(n));outrow=[]
        for a in row:
            outrow.append(positions.index(R[a]));positions=[inv[a][x] for x in positions]
        out.append(outrow)
    return out
def split(t,lengths):
    rows=[];i=0
    for l in lengths:rows.append(t[i:i+l]);i+=l
    return rows
def interval(k,n):
    if not n:return [None,None]
    return [0.0 if not k else float(beta.ppf(.025,k,n-k+1)),1.0 if k==n else float(beta.ppf(.975,k+1,n-k))]
def reduce_trace(data,L):
    if len(data)%2:raise ValueError('truncated trace')
    hist=[0]*(L+1)
    for (d,) in struct.iter_unpack('<H',data):
        if d>L:raise ValueError('bad depth')
        hist[d]+=1
    return hist
def audit(science):
    n=science['draws'];h=science['histogram'];k=science['hits']
    if science['status']!='COMPLETE' or n!=science['target'] or sum(h)!=n or h[-1]!=k:raise ValueError('count/status')
    if sum(x['hits'] for x in science['classes'])!=k or sum(x['witnesses'] for x in science['classes'])!=science['witnesses']:raise ValueError('class multiplicity')
    if len({x['id'] for x in science['classes']})!=len(science['classes']):raise ValueError('duplicate class')
    if science['ci95']!=interval(k,n):raise ValueError('interval')
    return True
def run(packet,seed,target,work):
    work.mkdir(parents=True,exist_ok=True); p=packet['params'];ct=packet['ciphertext'];L=sum(p['lengths']);started=time.monotonic();cpu=time.process_time()
    path=work/'input.native';path.write_text(' '.join(map(str,[p['n'],p['a'],p['f'],p['m']]))+'\n'+'\n'.join(' '.join(map(str,[len(row),*row])) for row in ct)+'\n')
    t=time.monotonic(); out=work/'hits.tsv'
    child=subprocess.run([str(ROOT/'generated/kernel417'),str(path),str(out),str(target),str(seed),'0'],capture_output=True,text=True,check=True)
    native_wall=time.monotonic()-t;stats=json.loads(child.stderr); (work/'native.json').write_text(json.dumps(stats,sort_keys=True)+'\n')
    t=time.monotonic();data=(work/'hits.tsv.depth').read_bytes();hist=reduce_trace(data,L); lines=out.read_text().splitlines();parse_elapsed=time.monotonic()-t
    if stats['draws']!=target or stats['prefix_histogram']!=hist:raise ValueError('native/reducer mismatch')
    classes={};seen=set();t=time.monotonic()
    for line in lines:
        count,encoded,*fields=line.split('\t'); count=int(count); w='\t'.join(fields)
        if count<=0 or w in seen:raise ValueError('duplicate witness')
        seen.add(w);key=parse(fields,p);d,text=decode(key,ct,p['n'])
        if d!=L or text is None or physical(key,text,p['n'])!=ct:raise ValueError('bad physical witness')
        flat=canonical(x for row in text for x in row)
        if ''.join(map(str,flat))!=encoded:raise ValueError('class mismatch')
        c=classes.setdefault(flat,[0,0]);c[0]+=count;c[1]+=1
    verify=time.monotonic()-t
    rows=[];t=time.monotonic()
    for text,(hits,witnesses) in sorted(classes.items()):
        score=probability(p,split(text,p['lengths'])); exact=f'{score.numerator}/{score.denominator}'
        rows.append({'id':sha(bytes(text)),'hits':hits,'witnesses':witnesses,'source_sha256':sha(exact.encode())})
    scoring=time.monotonic()-t
    science={'status':'COMPLETE','tag':packet['tag'],'seed':seed,'target':target,'draws':stats['draws'],'hits':stats['full_decode_hits'],'histogram':hist,'witnesses':len(seen),'classes':rows,'ci95':interval(stats['full_decode_hits'],target),'a':p['a'],'n':p['n'],'trace_sha256':sha(data),'witness_file_sha256':sha(out.read_bytes()),'rejection_draws':stats['action_rejection_draws']}
    audit(science)
    (work/'science.json').write_text(json.dumps(science,sort_keys=True,separators=(',',':'))+'\n')
    elapsed=time.monotonic()-started;timing={'whole':elapsed,'native_wall':native_wall,'proposal':stats['proposal_seconds'],'decode':stats['decode_seconds'],'native_aggregation':stats['aggregate_seconds'],'independent_decode':stats['independent_seconds'],'native_serialization':stats['trace_seconds']+stats['output_seconds'],'native_residual':native_wall-stats['proposal_seconds']-stats['decode_seconds']-stats['independent_seconds']-stats['aggregate_seconds']-stats['trace_seconds']-stats['output_seconds'],'serialization_parsing':parse_elapsed,'physical_and_class':verify,'source':scoring,'controller_residual':elapsed-native_wall-parse_elapsed-verify-scoring,'controller_cpu':time.process_time()-cpu,'native_total':stats['seconds'],'native_cpu':resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime+resource.getrusage(resource.RUSAGE_CHILDREN).ru_stime}
    (work/'timing.json').write_text(json.dumps(timing,sort_keys=True,indent=2)+'\n')
    return science,timing
if __name__=='__main__':
    tag,seed,target,where=sys.argv[1:]; packet=json.loads((P/f'generated/solver/profile{tag}.input.json').read_text());s,t=run(packet,int(seed),int(target),Path(where));print(json.dumps({'tag':tag,'draws':s['draws'],'hits':s['hits'],'witnesses':s['witnesses'],'classes':len(s['classes']),'seconds':t['whole']}))
