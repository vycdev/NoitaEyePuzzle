"""SOURCESAT1151finite source grammar, specialized to the two phase alphabets.

The4character verbatim-window grammar, copy/fork/mask geometry and exact lazy
metric checks are reused. A guided subspace can prove a witness only; its
exhaustion is CAP, never whole-grammar UNSAT. Fixed planted keys are not redrawn.
"""
from m98_1158_models import *
from ortools.sat.python import cp_model as cp
import ctypes
GRAMMAR=dict(w=4,book_prefix_characters=16000,free='AnyA27source satisfying the pinned copy/fork/mask union.',natural='Each body tiled by4character verbatim windows from first16000normalizedcharacters of its frozen book; final piece4..7characters. All seam and offset provenance retained. IdenticalSOURCESAT1151G_NAT, not continuous whole-message prose.')
_METRICS=None
def measures(ct):
    global _METRICS
    if _METRICS is None:
        _METRICS=ctypes.CDLL(str(G/'metrics.dylib'));_METRICS.cy_metrics.argtypes=[ctypes.c_void_p]*3+[ctypes.c_int,ctypes.c_void_p]
    def arr(v):return (ctypes.c_int*len(v))(*v)
    counts=collections.Counter(sum(ct,[]));total=sum(map(len,ct));out=(ctypes.c_int*(8+len(COPIES)))()
    rc=_METRICS.cy_metrics(arr(sum(ct,[])),arr(L),arr(sum(map(list,COPIES),[])),len(COPIES),out)
    if rc<0:raise TimeoutError('Exact metric query capped; no rejection')
    m=dict(lengths=list(map(len,ct))==L,forks=sum(next((t for t,(x,y) in enumerate(zip(ct[i],ct[j])) if x!=y),min(len(ct[i]),len(ct[j])))==f for i,j,f in TREE),mask49=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK,doubles=sum(a==b for row in ct for a,b in zip(row,row[1:])),labels=len(counts),pearson=83/total*sum(v*v for v in counts.values())-total,max_count=max(counts.values()),**dict(zip(['detected','non_identity','merged','closures','raw_closures','noncommuting','defined_comparisons','copies_found'],map(int,out[:8]))))
    return m
ns={};defs(ROOT/'scripts/cy1135_measure.py',{'invariant_checks'},ns);checks=ns['invariant_checks']
@lru_cache(None)
def windows(book,length):
    text=(G/f'books/PG{book}.txt').read_text()[:16000];d={}
    for pos in range(len(text)-length+1):d.setdefault(tuple(ABC.index(c) for c in text[pos:pos+length]),pos)
    return tuple(d),d
class Source:
    def __init__(self,name,grammar,book,key=None,guide=True):
        self.m=cp.CpModel();self.name=name;self.grammar=grammar;self.book=book;self.key=key;self.seams=[]
        cc,neq=union_geometry();roots=sorted(set(sum(cc,[])));self.av={r:self.m.NewIntVar(0,26,f'a{r}') for r in roots};self.pt=[[self.av[r] for r in row] for row in cc]
        for a,b in neq:self.m.Add(self.av[a]!=self.av[b])
        if grammar=='G_NAT':
            for b,row in enumerate(self.pt):
                t=0
                while t<len(row):
                    length=4 if len(row)-t>=8 else len(row)-t
                    self.m.AddAllowedAssignments(row[t:t+length],windows(book,length)[0]);self.seams.append((b,t,length));t+=length
        self.ct=[];P=DESIGNS[name]['period']
        # Admission's exact joint witness stratum has unknown affine shifts and
        # nonzero slopes shared by phase; projective poles are fixed at infinity.
        # Every such assignment is a legal member, but no exclusion follows from it.
        self.unknown=key is None
        if self.unknown:
            self.us=[self.m.NewIntVar(1,82,f'u{j}') for j in range(P)]
            self.vs=[self.m.NewIntVar(0,82,f'v{j}') for j in range(P)]
        for b,row in enumerate(self.pt):
            cy=[]
            for t,a in enumerate(row):
                j=phase(name,b,t);g=self.m.NewIntVar(0,82,f'g{b}_{t}')
                if key is not None:
                    table=[transform(key[j],x) for x in B]
                    if t>=49:table=[chart(b)[v] for v in table]
                    self.m.AddElement(a,table,g)
                else:
                    x=self.m.NewIntVar(0,82,f'x{b}_{t}');self.m.AddElement(a,list(B),x)
                    prod=self.m.NewIntVar(0,82*82,f'prod{b}_{t}');self.m.AddMultiplicationEquality(prod,[x,self.us[j]])
                    raw=self.m.NewIntVar(0,82,f'raw{b}_{t}');self.m.AddModuloEquality(raw,prod+self.vs[j],83)
                    if t<49:self.m.Add(g==raw)
                    else:self.m.AddElement(raw,list(chart(b)),g)
                cy.append(g)
            self.ct.append(cy)
        for row in self.ct:
            for a,b in zip(row,row[1:]):self.m.Add(a!=b)
        for i,j,n in TREE:
            for t in range(n):self.m.Add(self.ct[i][t]==self.ct[j][t])
            self.m.Add(self.ct[i][n]!=self.ct[j][n])
        for t,e in enumerate(MASK):self.m.Add(self.ct[0][t]==self.ct[1][t]) if e else self.m.Add(self.ct[0][t]!=self.ct[1][t])
        # The sufficient joint stratum fixes slopes1, retaining joint choice of
        # all phase shifts and source. It is not used as the held-key plant prior.
        if self.unknown and guide:
            for u in self.us:self.m.Add(u==1)
    def candidate(self,s):
        pt=[[s.Value(a) for a in row] for row in self.pt];ct=[[s.Value(a) for a in row] for row in self.ct]
        key=self.key if self.key is not None else [[-1,s.Value(u),s.Value(v)] for u,v in zip(self.us,self.vs)]
        assert encode(self.name,key,pt)==ct==independent_encode(self.name,key,pt)
        provenance=[]
        for b,t,n in self.seams:
            pos=windows(self.book,n)[1][tuple(pt[b][t:t+n])];provenance.append(dict(book=self.book,body=b,start=t,length=n,offset=pos))
        return dict(name=self.name,grammar=self.grammar,book=self.book,key=key,plaintext=pt,ciphertext=ct,windows=provenance)
def solve(name,grammar,book,seconds=600,key=None,output=None,seed=1158001000):
    tick=time.monotonic();builder=Source(name,grammar,book,key=key,guide=True);trials=0;failures=[]
    while time.monotonic()-tick<seconds:
        solver=cp.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.random_seed=seed%2147483647;solver.parameters.max_time_in_seconds=max(.001,seconds-(time.monotonic()-tick))
        status=solver.Solve(builder.m)
        if status==cp.INFEASIBLE:
            return dict(verdict='EXACT_UNSAT' if key is not None else 'CAP',grammar=grammar,scope='Held-key finite grammar exhausted.' if key is not None else 'Sufficient affine witness stratum exhausted; larger key grammar is not rejected.',seconds=time.monotonic()-tick,trials=trials,failures=failures)
        if status not in (cp.FEASIBLE,cp.OPTIMAL):break
        trials+=1;w=builder.candidate(solver)
        try:ms=measures(w['ciphertext'])
        except TimeoutError:return dict(verdict='CAP',grammar=grammar,scope='Exact metric guard',seconds=time.monotonic()-tick,trials=trials)
        w['metrics']=ms;w['checks']=checks(ms)
        if all(w['checks'].values()):
            write(output,w);return dict(verdict='WITNESS',grammar=grammar,seconds=time.monotonic()-tick,trials=trials,artifact=pin(output),metrics=ms,key_prior='Uniform full legal key held fixed' if key is not None else 'Joint affine sufficient witness stratum, not uniform-key mass evidence')
        failures.append(dict(trial=trials,failed=[k for k,v in checks(ms).items() if not v],metrics=ms))
        # Add exact colour coverage/flatness constraints after the first failure.
        if trials==1:
            squares=[]
            for g in range(83):
                bits=[]
                for j,x in enumerate(sum(builder.ct,[])):
                    q=builder.m.NewBoolVar(f'e{g}_{j}');builder.m.Add(x==g).OnlyEnforceIf(q);builder.m.Add(x!=g).OnlyEnforceIf(q.Not());bits.append(q)
                c=builder.m.NewIntVar(1,35,f'count{g}');builder.m.Add(c==sum(bits));sq=builder.m.NewIntVar(1,1225,f'square{g}');builder.m.AddElement(c,[j*j for j in range(36)],sq);squares.append(sq)
            builder.m.Add(83*sum(squares)<=1027*(1027+180))
        builder.m.AddForbiddenAssignments(sum(builder.ct,[]),[sum(w['ciphertext'],[])])
    return dict(verdict='CAP',grammar=grammar,seconds=time.monotonic()-tick,trials=trials,failures=failures,scope='Timed exact finite source search; no exclusion.')
if __name__=='__main__':
    inp,out=map(Path,sys.argv[1:3]);spec=read(inp)
    if spec.get('mode')=='decode':
        result=consume(spec['name'],spec['ciphertext'],spec.get('crib'));write(out,result)
    else:write(out,solve(**spec))
