"""Incremental TC puzzle CNF, with an independent prefix-witness observer. Retained per-site wires; no full bit-blast tactic.

Canonical ascending-maximum swaps encode every even endpoint in the radius.
Breadth-by-local-clock construction shares reset histories. Each satisfiable
prefix is recorded before more cells are added. A capped prefix is UNKNOWN.
"""
from tc2_1165_models import *
from pysat.solvers import Solver
import resource

class Circuit:
    def __init__(self,s):
        self.s=s;self.nv=1;self.nc=0;s.add_clause([1])
    def new(self):self.nv+=1;return self.nv
    def clause(self,*xs):
        if 1 in xs:return
        ys=set(x for x in xs if x!=-1)
        if any(-x in ys for x in ys):return
        self.s.add_clause(list(ys));self.nc+=1
    def And(self,*xs):
        if -1 in xs:return -1
        ys=tuple(dict.fromkeys(x for x in xs if x!=1))
        if not ys:return 1
        if any(-x in ys for x in ys):return -1
        if len(ys)==1:return ys[0]
        z=self.new()
        for x in ys:self.clause(-z,x)
        self.clause(z,*[-x for x in ys]);return z
    def Or(self,*xs):return -self.And(*[-x for x in xs])
    def xor(self,a,b):
        if a==b:return -1
        if a==-b:return 1
        if a==1:return -b
        if a==-1:return b
        if b==1:return -a
        if b==-1:return a
        z=self.new();self.clause(-a,-b,-z);self.clause(a,b,-z);self.clause(a,-b,z);self.clause(-a,b,z);return z
    def mux(self,c,t,f):
        if c==1:return t
        if c==-1:return f
        if t==f:return t
        if t==1:return self.Or(c,f)
        if t==-1:return self.And(-c,f)
        if f==1:return self.Or(-c,t)
        if f==-1:return self.And(c,t)
        z=self.new();self.clause(-c,-t,z);self.clause(-c,t,-z);self.clause(c,-f,z);self.clause(c,f,-z);return z
    def const(self,x,w):return tuple(1 if (x>>i)&1 else -1 for i in range(w))
    def word(self,w):return tuple(self.new() for _ in range(w))
    def eq(self,a,b):return self.And(*[-self.xor(x,y) for x,y in zip(a,b)])
    def equal(self,a,b,cond=1):
        for x,y in zip(a,b):self.clause(-cond,-x,y);self.clause(-cond,x,-y)
    def lt(self,a,b):
        z=-1
        for x,y in zip(a,b):z=self.mux(self.xor(x,y),self.And(-x,y),z)
        return z
    def addconst(self,a,k):
        out=[];carry=-1
        for i,x in enumerate(a):
            y=1 if k>>i&1 else -1
            out.append(self.xor(self.xor(x,y),carry))
            carry=self.Or(self.And(x,y),self.And(x,carry),self.And(y,carry))
        return tuple(out)
    def shift(self,a,k,n):
        k%=n
        if not k:return a
        w=len(a);v=self.addconst(tuple(a)+(-1,),k);ge=-self.lt(v,self.const(n,w+1));sub=self.addconst(v,(1<<(w+1))-n)
        return tuple(self.mux(ge,t,f) for t,f in zip(sub[:w],v[:w]))
    def gather(self,tab,bits):
        if all(abs(x)==1 for x in bits):return tab[sum((x==1)<<i for i,x in enumerate(bits))]
        w=len(tab[0]);size=1<<len(bits);level=list(tab)+[tab[-1]]*(size-len(tab))
        for bit in bits:
            level=[tuple(self.mux(bit,t,f) for t,f in zip(level[j+1],level[j])) for j in range(0,len(level),2)]
        return level[0]

def run(packet,output):
    start=time.monotonic();n=packet.get('n',83);a=packet.get('a',27);rad=packet.get('radius',2);cap=packet['cap'];ct=packet['ciphertext'];crib=packet.get('crib',[]);mutant=packet.get('disable_no_double',False)
    progress=dict(phase='key',solved_prefix_horizon_per_body=[0]*len(ct),built_prefix_horizon_per_body=[0]*len(ct),distinct_emission_constraints=0,checks=0,solver='cadical195',encoding='incremental retained-site binary CNF')
    keys=[];complete=False;reason='';status='CAPPED';s=Solver(name='cadical195',use_timer=True);C=Circuit(s)
    def checkpoint():
        progress.update(seconds=time.monotonic()-start,peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,variables=C.nv,clauses=C.nc,statistics=s.accum_stats())
        write(str(output)+'.progress.json',progress)
    def finish(st,why,done=False):
        checkpoint();write(output,dict(status=st,reason=why,keys=keys,complete=done,seconds=time.monotonic()-start,progress=progress,nodes=s.accum_stats().get('decisions')))
    try:
        if not mutant and any(x==y for row in ct for x,y in zip(row,row[1:])):finish('UNSAT','PROVED_ADJACENT_DOUBLE',True);return
        assert rad%2==0
        bw=max(1,(n-1).bit_length());aw=max(1,(a-1).bit_length());bv=lambda x:C.const(x,bw);av=lambda x:C.const(x,aw)
        rs=banks(n,a);q=[C.word(bw) for _ in range(n)]
        for y in range(n):C.clause(C.lt(q[y],bv(n))) if n<1<<bw else None
        for y in range(n):
            for z in range(y):C.clause(-C.eq(q[y],q[z]))
        fk=packet.get('fixed_key',{});fq=fk.get('q',packet.get('fixed_q'));ft=fk.get('T',packet.get('fixed_T'))
        if fq is not None:
            for y in range(n):C.equal(q[y],bv(fq[y]))
        U=[];V=[];active=[]
        for x in range(a):
            # Prefix-active pairs enforce d in0,2,...radius, and pad inactive pairs0,0.
            aa=[C.new() for _ in range(rad//2)];active.append(aa);uu=[];vv=[]
            for k in range(rad):
                u=C.word(bw);v=C.word(bw);act=aa[k//2];uu.append(u);vv.append(v)
                C.clause(-act,C.lt(u,v))
                if n<1<<bw:C.clause(-act,C.lt(v,bv(n)))
                for b in u+v:C.clause(act,-b)
                if k:C.clause(-act,C.lt(vv[k-1],v))
                if k%2==0 and k:C.clause(-act,aa[k//2-1])
            if x==0:
                for aa0 in aa:C.clause(-aa0)
            U.append(uu);V.append(vv)
            if ft is not None:
                tape=canonical_tape(ft[x]);assert len(tape)<=rad and len(tape)%2==0
                for k in range(rad):
                    u,v=tape[k] if k<len(tape) else (0,0);C.equal(uu[k],bv(u));C.equal(vv[k],bv(v))
                for k,lit in enumerate(aa):C.clause(lit if 2*k<len(tape) else -lit)
            if not mutant:
                for r in rs:
                    p=bv(r)
                    for k in reversed(range(rad)):
                        eu=C.eq(p,uu[k]);ev=C.eq(p,vv[k]);p=tuple(C.mux(eu,v,C.mux(ev,u,z)) for u,v,z in zip(uu[k],vv[k],p))
                    C.clause(-C.eq(p,bv((rs[x]-1)%n)))
        known={};paths=[];children=set()
        for b,row in enumerate(ct):
            path=[]
            for t,y in enumerate(row):
                path.append(y);p=tuple(path)
                if t:children.add(tuple(path[:-1]))
                if b<len(crib) and t<len(crib[b]) and crib[b][t] is not None:
                    x=crib[b][t]
                    if p in known and known[p]!=x:finish('UNSAT','RESET_HISTORY_CRIB_CONFLICT',True);return
                    known[p]=x
            paths.append([tuple(row[:t+1]) for t in range(len(row))])
        initial=[bv(p) for p in range(n)];states={():initial};letters={};done=[0]*len(ct);lastsol=[0]*len(ct);batch=packet.get('batch',8);lasttime=0
        def check_prefix(force=False):
            nonlocal lasttime,lastsol
            progress.update(phase='checking_prefix',built_prefix_horizon_per_body=list(done));checkpoint()
            while time.monotonic()-start<cap:
                s.conf_budget(10000);progress['checks']+=1;res=s.solve_limited(expect_interrupt=True)
                if res is not None:break
                checkpoint()
            else:return None
            if res:
                lastsol=list(done);progress['solved_prefix_horizon_per_body']=lastsol
                # Observer only: independently re-encrypt the last SAT prefix.
                assignment=set(z for z in s.get_model() if z>0)
                value=lambda w:sum((z in assignment if z>0 else -z not in assignment)<<i for i,z in enumerate(w))
                nq=[value(w) for w in q]
                tables=[endpoint([[value(u),value(v)] for u,v in zip(U[j],V[j])],n) for j in range(a)]
                partial=[[value(letters[p]) for p in path[:done[b]]] for b,path in enumerate(paths)]
                partial_ct=[r[:done[b]] for b,r in enumerate(ct)]
                assert legal(tables,n,a,rad,disabled=mutant) and physical(partial,tables,nq,n,a)==partial_ct,'PREFIX_PHYSICAL_REPLAY'
                write(str(output)+'.prefix.json',dict(status='SAT',n=n,a=a,radius=rad,disable_no_double=mutant,ciphertext=partial_ct,keys=[dict(T=tables,q=nq,plaintext=partial)],horizons=list(done),seconds=time.monotonic()-start,partial_witness_only=True))
                progress['prefix_witness_physically_verified']=True
            progress['last_prefix_result']='SAT' if res else 'UNSAT';checkpoint();lasttime=time.monotonic();return res
        for t in range(max(map(len,ct))):
            for b,row in enumerate(ct):
                if t>=len(row):continue
                p=paths[b][t]
                if p not in letters:
                    before=states[p[:-1]];kx=known.get(p);x=av(kx) if kx is not None else C.word(aw)
                    if kx is None and a<1<<aw:C.clause(C.lt(x,av(a)))
                    letters[p]=x;y=row[t]
                    if kx is not None:C.equal(before[(rs[kx]+t)%n],q[y])
                    else:
                        for j in range(a):C.equal(before[(rs[j]+t)%n],q[y],C.eq(x,av(j)))
                    if p in children and kx!=0:
                        us=[];vs=[];cu=[];cv=[]
                        for k in range(rad):
                            u=C.shift(U[kx][k] if kx is not None else C.gather([U[j][k] for j in range(a)],x),t+1,n)
                            v=C.shift(V[kx][k] if kx is not None else C.gather([V[j][k] for j in range(a)],x),t+1,n)
                            def local(site):
                                z=C.gather(before,site)
                                for eu,ev,ou,ov in zip(us,vs,cu,cv):
                                    a0=C.eq(site,eu);b0=C.eq(site,ev);z=tuple(C.mux(a0,v0,C.mux(b0,u0,z0)) for u0,v0,z0 in zip(ou,ov,z))
                                return z
                            old_u=local(u);old_v=local(v);us.append(u);vs.append(v);cu.append(old_u);cv.append(old_v)
                        after=[]
                        for site in range(n):
                            z=before[site]
                            for u,v,old_u,old_v in zip(us,vs,cu,cv):
                                eu=C.eq(bv(site),u);ev=C.eq(bv(site),v);z=tuple(C.mux(eu,v0,C.mux(ev,u0,z0)) for u0,v0,z0 in zip(old_u,old_v,z))
                            after.append(z)
                        states[p]=after
                    else:states[p]=before
                    progress['distinct_emission_constraints']+=1
                    if progress['distinct_emission_constraints']%16==0:
                        progress['phase']='building'
                        snapshot=list(done);snapshot[b]=t+1;progress['built_prefix_horizon_per_body']=snapshot
                        checkpoint()
                done[b]=t+1
                if time.monotonic()-start>=cap:finish('CAPPED','BUILD_CAP');return
            progress['built_prefix_horizon_per_body']=list(done)
            if (t+1)%batch==0 or t==max(map(len,ct))-1:
                result=check_prefix()
                if result is None:finish('CAPPED','PREFIX_SOLVER_CAP');return
                if result is False:
                    progress['first_unsat_batch_clock']=t+1;finish('UNSAT','INCREMENTAL_PREFIX_UNSAT',True);return
        progress['phase']='enumerating';checkpoint()
        while True:
            model=set(z for z in s.get_model() if z>0)
            val=lambda w:sum((z in model if z>0 else -z not in model)<<i for i,z in enumerate(w))
            naming=[val(w) for w in q];T=[]
            for x in range(a):T.append(endpoint([[val(u),val(v)] for u,v in zip(U[x],V[x])],n))
            pt=[[val(letters[p]) for p in path] for path in paths]
            assert legal(T,n,a,rad,disabled=mutant) and physical(pt,T,naming,n,a)==ct,'PHYSICAL_REPLAY_OR_KEY_LEGALITY'
            keys.append(dict(T=T,q=naming,plaintext=pt))
            if not packet.get('enumerate_all',False):finish('SAT','COMPLETE_PHYSICALLY_VERIFIED_KEY');return
            words=[*q,*[w for x in range(1,a) for uv in zip(U[x],V[x]) for w in uv]]
            C.clause(*[-lit if lit in model else lit for word in words for lit in word if abs(lit)!=1])
            result=check_prefix()
            if result is None:finish('CAPPED','ENUMERATION_CAP');return
            if result is False:finish('SAT','EXHAUSTED',True);return
    except Exception as exc:
        finish('ERROR',repr(exc));raise
    finally:s.delete()
if __name__=='__main__':run(read(sys.argv[1]),Path(sys.argv[2]))
