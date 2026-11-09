"""Lazy ordered action-support CDCL for the TC2 card puzzle.

Only queried action rows get circuits. A wrong chart equality learns a clause
over exactly the route that implied it, shared by every body. No action-domain
list is materialized. A complete key is independently scalar-replayed.
"""
from tk1234_model import *
from pysat.solvers import Solver
import resource
defs('scripts/tc2_1165_cnf.py',{'Circuit'},globals())
class Lazy:
    def __init__(self,p,output):
        self.p=p;self.output=Path(output);self.start=time.monotonic();self.cap=p['cap'];self.n=p.get('n',83);self.a=p.get('a',27);self.rs=banks(self.n,self.a)
        self.s=Solver(name=p.get('sat_solver','cadical195'));self.C=Circuit(self.s);self.bw=max(1,(self.n-1).bit_length());self.aw=max(1,(self.a-1).bit_length())
        self.qfixed=p.get('fixed_key',{}).get('q',p.get('fixed_q'));self.Tfixed=p.get('fixed_key',{}).get('T',p.get('fixed_T'))
        self.uv=[];self.act=[];self.rows={};self.eqs={};self.xeq={};self.keys=[];self.rounds=0;self.cuts=0;self.route_steps=0;self.stats={};self.last=0
        self.xvars=[];self.cells=[];self.ct=p['ciphertext'];self.fixed=[];self.lifts={};self.exact=set();self.qwords=None;self.model_q=None
        self.full_known=all(x is not None for row in p.get('crib',[]) for x in row) and [len(r) for r in p.get('crib',[])]==[len(r) for r in self.ct]
    def elapsed(self):return time.monotonic()-self.start
    def bv(self,x):return self.C.const(x,self.bw)
    def progress(self):
        self.stats=dict(rounds=self.rounds,lazy_support_cuts=self.cuts,lazy_exact_lifts=len(self.exact),cached_lift_prefixes=len(self.lifts),queried_action_rows=len(self.rows),queried_action_values=len(self.eqs),route_steps=self.route_steps,variables=self.C.nv,clauses=self.C.nc,statistics=self.s.accum_stats(),seconds=self.elapsed(),peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,full_action_domains_enumerated=0)
        write(str(self.output)+'.progress.json',self.stats);self.last=self.elapsed()
    def setup(self):
        C=self.C;n=self.n
        if any(x==y for row in self.ct for x,y in zip(row,row[1:])):return False
        for a in range(self.a):
            if self.Tfixed is not None or a==0:self.uv.append(None);continue
            active=C.new();u,v,w,z=[C.word(self.bw) for _ in range(4)]
            for x,y in ((u,v),(w,z)):
                C.clause(-active,C.lt(x,y));C.clause(-active,C.lt(y,self.bv(n)))
                for bit in x+y:C.clause(active,-bit)
            C.clause(-active,C.lt(v,z));self.uv.append((u,v,w,z));self.act.append(active)
        if self.Tfixed is not None and not legal(self.Tfixed,n,self.a,2):return False
        # Exact no-double action legality for every possible next letter.
        for a in range(self.a):
            bad=(self.rs[a]-1)%n
            for r in self.rs:C.clause(-self.eq(a,r,bad))
        # Collapse only asserted plaintext ties, never the two released cells.
        extra=[((b,t+i),(c,u+i)) for b,t,c,u,k in self.p.get('copies',[]) for i in range(k)]
        histories={}
        for b,row in enumerate(self.ct):
            for t in range(len(row)):
                h=tuple(row[:t+1])
                if h in histories:extra.append((histories[h],(b,t)))
                else:histories[h]=(b,t)
        groups=union_source([],lengths=list(map(len,self.ct)),extra=extra)
        root={p:i for i,g in enumerate(groups) for p in g};known={}
        for b,row in enumerate(self.p.get('crib',[])):
            for t,x in enumerate(row):
                if x is not None:
                    i=root[b,t]
                    if i in known and known[i]!=x:return False
                    known[i]=x
        for i in range(len(groups)):
            x=C.const(known[i],self.aw) if i in known else C.word(self.aw)
            if i not in known and self.a<1<<self.aw:C.clause(C.lt(x,C.const(self.a,self.aw)))
            self.xvars.append(x)
        self.cells=[[root[b,t] for t in range(len(row))] for b,row in enumerate(self.ct)]
        if self.p.get('symbolic_q',False) and self.qfixed is None:
            self.qwords=[C.word(self.bw) for _ in range(n)]
            for word in self.qwords:C.clause(C.lt(word,self.bv(n)))
            for y in range(n):
                for h in range(y):C.clause(-C.eq(self.qwords[y],self.qwords[h]))
        if self.p.get('active_phases',False):
            rng=random.Random(self.p.get('solver_seed',1234));phases=list(self.act)
            for uv in self.uv:
                if uv:
                    for word in uv:
                        phases.extend(bit if rng.randrange(2) else -bit for bit in word if abs(bit)!=1)
            self.s.set_phases(phases)
        return True
    def row(self,a,p):
        if self.Tfixed is not None:return self.bv(self.Tfixed[a][p])
        if a==0:return self.bv(p)
        key=(a,p)
        if key not in self.rows:
            u,v,w,z=self.uv[a];C=self.C;x=self.bv(p)
            # T = first_swap o second_swap, matching literal position swaps.
            for lo,hi in ((w,z),(u,v)):
                el=C.eq(x,lo);eh=C.eq(x,hi);x=tuple(C.mux(el,h,C.mux(eh,l,b)) for l,h,b in zip(lo,hi,x))
            self.rows[key]=x
        return self.rows[key]
    def eq(self,a,p,v):
        key=(a,p,v)
        if key not in self.eqs:self.eqs[key]=self.C.eq(self.row(a,p),self.bv(v))
        return self.eqs[key]
    def xe(self,group,a):
        key=(group,a)
        if key not in self.xeq:self.xeq[key]=self.C.eq(self.xvars[group],self.C.const(a,self.aw))
        return self.xeq[key]
    def modelval(self,w,model):return sum((x in model if x>0 else -x not in model)<<i for i,x in enumerate(w))
    def candidate(self,model):
        T=[]
        for a in range(self.a):
            if self.Tfixed is not None:T.append(self.Tfixed[a]);continue
            if a==0:T.append(list(range(self.n)));continue
            u,v,w,z=[self.modelval(word,model) for word in self.uv[a]];T.append(endpoint(((u,v),(w,z)),self.n))
        xs=[self.modelval(w,model) for w in self.xvars];pt=[[xs[g] for g in row] for row in self.cells]
        return T,pt
    def route(self,b,t,T,pt,stop=0):
        # Forward lifting from observation t to an earlier before-emission chart.
        # The observed equal letter at t is not an update in this direction.
        site=self.rs[pt[b][t]];route=[];guards=[(self.cells[b][t],pt[b][t])]
        for u in range(t-1,stop-1,-1):
            a=pt[b][u];v=T[a][site];route.append((a,site,v));guards.append((self.cells[b][u],a));site=(v+1)%self.n
        self.route_steps+=t-stop;return site,route,guards
    def addcut(self,routes,guards):
        lits={-self.eq(a,p,v) for a,p,v in routes};lits.update(-self.xe(g,a) for g,a in guards)
        self.C.clause(*lits);self.cuts+=1
    def lift(self,start,word):
        key=(start,word)
        if key in self.lifts:return self.lifts[key]
        if not word:return self.bv(start)
        a=word[-1];x=self.lift(start,word[:-1]);C=self.C
        if self.Tfixed is not None:
            x=C.gather([self.bv(v) for v in self.Tfixed[a]],x)
        elif a:
            u,v,w,z=self.uv[a]
            for lo,hi in ((w,z),(u,v)):
                el=C.eq(x,lo);eh=C.eq(x,hi);x=tuple(C.mux(el,h,C.mux(eh,l,b)) for l,h,b in zip(lo,hi,x))
        wrap=C.eq(x,self.bv(self.n-1));carry=1;out=[]
        for bit in x:
            out.append(C.And(-wrap,C.xor(bit,carry)));carry=C.And(carry,bit)
        self.lifts[key]=tuple(out);return self.lifts[key]
    def exact_lift(self,spec,guards):
        start,word,target=spec;key=(start,word,target,tuple(sorted(set(guards))))
        if key in self.exact:return False
        condition=self.C.And(*[self.xe(g,a) for g,a in set(guards)])
        if self.p.get('bidirectional',False):
            mid=len(word)//2;self.C.equal(self.lift(start,word[:mid]),self.inverse_lift(self.bv(target),tuple(reversed(word[mid:]))),condition)
        else:self.C.equal(self.lift(start,word),self.bv(target),condition)
        self.exact.add(key);return True
    def inverse_lift(self,start,word):
        key=('inverse',start,word)
        if key in self.lifts:return self.lifts[key]
        if not word:return start
        a=word[-1];x=self.inverse_lift(start,word[:-1]);C=self.C;wrap=C.eq(x,self.bv(0));borrow=1;out=[]
        for bit in x:
            out.append(C.xor(bit,borrow));borrow=C.And(borrow,-bit)
        x=tuple(C.mux(wrap,t,f) for t,f in zip(self.bv(self.n-1),out))
        if self.Tfixed is not None:x=C.gather([self.bv(v) for v in inverse(self.Tfixed[a])],x)
        elif a:
            u,v,w,z=self.uv[a]
            for lo,hi in ((u,v),(w,z)):
                el=C.eq(x,lo);eh=C.eq(x,hi);x=tuple(C.mux(el,h,C.mux(eh,l,b)) for l,h,b in zip(lo,hi,x))
        self.lifts[key]=x;return x
    def exact_name(self,start,word,y,guards):
        key=('q',start,word,y,tuple(sorted(set(guards))))
        if key in self.exact:return False
        condition=self.C.And(*[self.xe(g,a) for g,a in set(guards)])
        if self.p.get('bidirectional',False):
            mid=len(word)//2;self.C.equal(self.lift(start,word[:mid]),self.inverse_lift(self.qwords[y],tuple(reversed(word[mid:]))),condition)
        else:self.C.equal(self.lift(start,word),self.qwords[y],condition)
        self.exact.add(key);return True
    def check(self,T,pt):
        # Equal glyph observations in the same body lift only to the earlier
        # observation, cancelling every common prefix action. This is stronger
        # than blocking entire key candidates or complete reset histories.
        conflicts=[];q=[None]*self.n;witness={};owner={};routes={};name_specs=[]
        for b,row in enumerate(self.ct):
            seen={}
            for t,y in enumerate(row):
                if y in seen:
                    u=seen[y];s,path,guard=self.route(b,t,T,pt,u)
                    if s!=self.rs[pt[b][u]]:
                        conflicts.append((path,guard+[(self.cells[b][u],pt[b][u])],'same_body',t-u,(self.rs[pt[b][t]],tuple(pt[b][v] for v in range(t-1,u-1,-1)),self.rs[pt[b][u]])))
                seen[y]=t
                s,path,guard=self.route(b,t,T,pt)
                routes[b,t]=(path,guard)
                if self.model_q is not None and self.model_q[y]!=s and t<=self.p.get('exact_max_length',16):name_specs.append((self.rs[pt[b][t]],tuple(reversed(pt[b][:t])),y,guard))
                if self.qfixed is not None:
                    if s!=self.qfixed[y]:conflicts.append((path,guard,'fixed_naming',t,(self.rs[pt[b][t]],tuple(reversed(pt[b][:t])),self.qfixed[y])))
                elif q[y] is not None and q[y]!=s:
                    c,u=witness[y]
                    # Cancel the shared reset plaintext prefix from both rays.
                    d=0
                    while d<min(t,u) and pt[b][d]==pt[c][d]:d+=1
                    s1,p1,g1=self.route(b,t,T,pt,d);s2,p2,g2=self.route(c,u,T,pt,d)
                    assert s1!=s2
                    # Equality of prefix words is candidate-dependent when
                    # letters are unknown; retain its guards in that case.
                    extra=[(self.cells[v][i],pt[v][i]) for v in (b,c) for i in range(d)] if not self.full_known else []
                    conflicts.append((p1+p2,g1+g2+extra,'same_glyph',t+u-2*d,None))
                else:
                    q[y]=s;witness[y]=(b,t)
                if self.qfixed is None and s in owner and owner[s][0]!=y:
                    other,c,u=owner[s];p2,g2=routes[c,u];conflicts.append((path+p2,guard+g2,'different_glyphs',t+u,None))
                else:owner[s]=(y,b,t)
        if conflicts:
            conflicts.sort(key=lambda x:x[3]);limit=self.p.get('cuts_per_round',64)
            exact_budget=self.p.get('exact_per_round',4)
            for route,guards,kind,length,spec in conflicts[:limit]:
                self.addcut(route,guards)
                if exact_budget and spec and length<=self.p.get('exact_max_length',16):
                    exact_budget-=int(self.exact_lift(spec,guards))
            for args in name_specs[:self.p.get('names_per_round',4)]:self.exact_name(*args)
            self.stats['last_conflicts']=dict(collections.Counter(x[2] for x in conflicts))
            return None
        if self.qfixed is not None:q=list(self.qfixed)
        else:
            used={p for p in q if p is not None};avail=iter(sorted(set(range(self.n))-used));q=[next(avail) if p is None else p for p in q]
        key=dict(T=T,q=q,plaintext=pt);verify(self.p,key);return key
    def run(self):
        status='CAPPED';reason='TIME_LIMIT';complete=False
        try:
            if not self.setup():status='UNSAT';reason='PROVED_PRECHECK';complete=True
            else:
                while self.elapsed()<self.cap:
                    self.s.conf_budget(self.p.get('conflict_slice',10000));sat=self.s.solve_limited(expect_interrupt=True)
                    if sat is None:
                        self.progress();continue
                    if sat is False:status='SAT' if self.keys else 'UNSAT';reason='EXHAUSTED_LAZY_CONSTRAINTS';complete=True;break
                    model=set(self.s.get_model());T,pt=self.candidate(model);self.model_q=[self.modelval(w,model) for w in self.qwords] if self.qwords is not None else None;self.rounds+=1;key=self.check(T,pt)
                    if key:
                        self.keys.append(key)
                        if not self.p.get('enumerate_all',False):status='SAT';reason='INDEPENDENT_SCALAR_REENCRYPTION';break
                        # Full keys in tiny tests: complete all unused names.
                        observed=set(x for row in self.ct for x in row);missing=[g for g in range(self.n) if g not in observed];free=[key['q'][g] for g in missing]
                        for values in itertools.permutations(free) if self.qfixed is None else ():
                            if tuple(values)==tuple(free):continue
                            q=key['q'][:]
                            for g,v in zip(missing,values):q[g]=v
                            k=dict(T=T,q=q,plaintext=pt);verify(self.p,k);self.keys.append(k)
                        words=[w for uv in self.uv if uv for w in uv]+self.xvars
                        self.C.clause(*[-x if x in model else x for w in words for x in w if abs(x)!=1])
                    if self.elapsed()-self.last>2:self.progress()
        except MemoryError:reason='MEMORY_CAP'
        finally:
            self.progress();self.s.delete()
        out=dict(status=status,reason=reason,complete=complete,keys=self.keys,seconds=self.elapsed(),progress=self.stats)
        write(self.output,out);print(status,round(self.elapsed(),3),'rounds',self.rounds,'cuts',self.cuts,flush=True);return out
def fixed_chart(p,output):
    """Exact sparse mux charts for supplied actions and hidden source letters."""
    z=Lazy(p,output);C=z.C;status='CAPPED';reason='FIXED_CHART_BUILD_CAP';keys=[];complete=False;built=0
    try:
        if not z.setup():status='UNSAT';reason='PROVED_PRECHECK';complete=True
        else:
            n=z.n;T=z.Tfixed;assert T is not None
            if z.qfixed is None:
                initial=[C.word(z.bw) for _ in range(n)]
                for w in initial:C.clause(C.lt(w,z.bv(n)))
                for i in range(n):
                    for j in range(i):C.clause(-C.eq(initial[i],initial[j]))
            else:initial=[z.bv(z.qfixed.index(p)) for p in range(n)]
            affected=[[(a,(T[a][p]+1)%n) for a in range(z.a) if T[a][p]!=p] for p in range(n)]
            paths=[[tuple(row[:t+1]) for t in range(len(row))] for row in z.ct];children={h[:-1] for row in paths for h in row if len(h)>1};states={():initial};done=set()
            for t in range(max(map(len,z.ct))):
                for b,row in enumerate(z.ct):
                    if t>=len(row):continue
                    h=paths[b][t]
                    if h in done:continue
                    before=states[h[:-1]];g=z.cells[b][t];y=row[t]
                    for a,r in enumerate(z.rs):C.equal(before[r],z.bv(y),z.xe(g,a))
                    if h in children:
                        after=[]
                        for p0 in range(n):
                            w=before[(p0+1)%n]
                            for a,s in affected[p0]:w=tuple(C.mux(z.xe(g,a),yes,no) for yes,no in zip(before[s],w))
                            after.append(w)
                        states[h]=after
                    done.add(h);built+=1
                if z.elapsed()-z.last>2:z.progress()
                if z.elapsed()>=z.cap:break
            else:
                reason='FIXED_CHART_SEARCH_CAP'
                while z.elapsed()<z.cap:
                    z.s.conf_budget(10000);sat=z.s.solve_limited(expect_interrupt=True)
                    if sat is None:z.progress();continue
                    if sat is False:status='UNSAT';reason='EXACT_FIXED_CHART_UNSAT';complete=True;break
                    model=set(z.s.get_model());D=[z.modelval(w,model) for w in initial];q=[D.index(y) for y in range(n)];_,pt=z.candidate(model);key=dict(T=T,q=q,plaintext=pt);verify(p,key);keys.append(key);status='SAT';reason='EXACT_FIXED_CHART_SCALAR_REPLAY';break
    finally:
        z.progress();z.stats.update(built_chart_cells=built,encoding='Supplied-action sparse glyph charts; binary CDCL, exact source equalities and reset-history sharing.');z.s.delete()
    out=dict(status=status,reason=reason,complete=complete,keys=keys,seconds=z.elapsed(),progress=z.stats);write(output,out);print(status,round(z.elapsed(),3),'chart cells',built,flush=True);return out
if __name__=='__main__':
    p=read(sys.argv[1])
    if p.get('fixed_chart',False):fixed_chart(p,sys.argv[2])
    else:Lazy(p,sys.argv[2]).run()
