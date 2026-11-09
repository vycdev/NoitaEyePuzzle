"""Exact integer card-route comparison, one CP-SAT worker; no action lists."""
from tk1234_model import *
from ortools.sat.python import cp_model
import resource
class Routes:
    def __init__(self,p,output):
        self.p=p;self.output=Path(output);self.start=time.monotonic();self.n=p.get('n',83);self.a=p.get('a',27);self.m=cp_model.CpModel();self.steps=0;self.eqcache={};self.liftcache={};self.selected={};self.last=0;self.keys=[]
        self.rs=banks(self.n,self.a);self.uv=[];self.Tfixed=p.get('fixed_key',{}).get('T',p.get('fixed_T'));self.qfixed=p.get('fixed_key',{}).get('q',p.get('fixed_q'));self.progress={}
    def elapsed(self):return time.monotonic()-self.start
    def var(self,lo=0,hi=None):return self.m.new_int_var(lo,self.n-1 if hi is None else hi,'')
    def token(self,x):return ('c',x) if isinstance(x,int) else ('v',x.index)
    def eq(self,x,y):
        if isinstance(x,int) and isinstance(y,int):return bool(x==y)
        key=(self.token(x),self.token(y))
        if key not in self.eqcache:
            e=self.m.new_bool_var('');self.m.add(x==y).only_enforce_if(e);self.m.add(x!=y).only_enforce_if(e.negated());self.eqcache[key]=e
        return self.eqcache[key]
    def swap(self,x,u,v):
        if all(isinstance(z,int) for z in (x,u,v)):return v if x==u else u if x==v else x
        eu=self.eq(x,u);ev=self.eq(x,v);out=self.var();self.m.add(out==v).only_enforce_if(eu);self.m.add(out==u).only_enforce_if(ev);self.m.add(out==x).only_enforce_if([~eu if not isinstance(eu,bool) else not eu,~ev if not isinstance(ev,bool) else not ev]);return out
    def endpoints(self,letter):
        if isinstance(letter,int):return self.uv[letter]
        key=self.token(letter)
        if key not in self.selected:
            vals=[]
            for k in range(4):
                v=self.var();self.m.add_element(letter,[uv[k] for uv in self.uv],v);vals.append(v)
            self.selected[key]=vals
        return self.selected[key]
    def update(self,letter,site):
        if self.Tfixed is not None:
            if isinstance(letter,int):
                if isinstance(site,int):site=self.Tfixed[letter][site]
                else:out=self.var();self.m.add_element(site,self.Tfixed[letter],out);site=out
            else:
                index=self.var(0,self.n*self.a-1);self.m.add(index==letter*self.n+site);out=self.var();self.m.add_element(index,[v for row in self.Tfixed for v in row],out);site=out
        else:
            u,v,w,z=self.endpoints(letter);site=self.swap(site,w,z);site=self.swap(site,u,v)
        if isinstance(site,int):return (site+1)%self.n
        out=self.var();self.m.add_modulo_equality(out,site+1,self.n);self.steps+=1;return out
    def lift(self,reader,letters):
        # State-expression identifiers in keys permit shared symbolic prefixes.
        key=(self.token(reader),tuple(self.token(x) for x in letters))
        if key in self.liftcache:return self.liftcache[key]
        site=reader
        for a in letters:site=self.update(a,site)
        self.liftcache[key]=site;return site
    def inverse_update(self,letter,site):
        if isinstance(site,int):site=(site-1)%self.n
        else:out=self.var();self.m.add_modulo_equality(out,site+self.n-1,self.n);site=out
        if self.Tfixed is not None:
            tables=[inverse(row) for row in self.Tfixed]
            if isinstance(letter,int):
                if isinstance(site,int):return tables[letter][site]
                out=self.var();self.m.add_element(site,tables[letter],out);return out
            index=self.var(0,self.n*self.a-1);self.m.add(index==letter*self.n+site);out=self.var();self.m.add_element(index,[v for row in tables for v in row],out);return out
        u,v,w,z=self.endpoints(letter);site=self.swap(site,u,v);site=self.swap(site,w,z);self.steps+=1;return site
    def connect(self,reader,letters,target):
        if not self.p.get('bidirectional',False):self.m.add(self.lift(reader,letters)==target);return
        mid=len(letters)//2;left=self.lift(reader,letters[:mid]);right=target
        for letter in reversed(letters[mid:]):right=self.inverse_update(letter,right)
        self.m.add(left==right)
    def checkpoint(self,phase):
        proto=self.m.proto;self.progress=dict(phase=phase,seconds=self.elapsed(),route_steps=self.steps,route_expressions=len(self.liftcache),variables=len(proto.variables),constraints=len(proto.constraints),peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,full_action_domains_enumerated=0,workers=1)
        write(str(self.output)+'.progress.json',self.progress);self.last=self.elapsed()
    def run(self):
        m=self.m;n=self.n;a=self.a;ct=self.p['ciphertext'];status='CAPPED';reason='MODEL_BUILD_CAP';complete=False
        if any(x==y for row in ct for x,y in zip(row,row[1:])):
            write(self.output,dict(status='UNSAT',reason='PROVED_DOUBLE',keys=[],complete=True,seconds=self.elapsed(),progress={}));return
        for j in range(a):
            if self.Tfixed is not None or j==0:self.uv.append([0,0,0,0]);continue
            active=m.new_bool_var('');u,v,w,z=[self.var() for _ in range(4)];m.add(u<v).only_enforce_if(active);m.add(w<z).only_enforce_if(active);m.add(v<z).only_enforce_if(active)
            for x in (u,v,w,z):m.add(x==0).only_enforce_if(active.negated())
            self.uv.append([u,v,w,z])
        for j in range(a):
            for r in self.rs:m.add(self.update(j,r)!=self.rs[j])
        if self.Tfixed is not None and not legal(self.Tfixed,n,a,2):m.add(False)
        q=[self.var() for _ in range(n)];m.add_all_different(q)
        if self.qfixed is not None:
            for x,y in zip(q,self.qfixed):m.add(x==y)
        groups=union_source([],lengths=list(map(len,ct)),extra=[((b,t+i),(c,u+i)) for b,t,c,u,k in self.p.get('copies',[]) for i in range(k)]);root={p:i for i,g in enumerate(groups) for p in g};known={}
        for b,row in enumerate(self.p.get('crib',[])):
            for t,x in enumerate(row):
                if x is not None:
                    g=root[b,t]
                    if g in known and known[g]!=x:m.add(False)
                    known[g]=x
        xvars=[known[i] if i in known else self.var(0,a-1) for i in range(len(groups))];pt=[[xvars[root[b,t]] for t in range(len(row))] for b,row in enumerate(ct)];readers={}
        def reader(x):
            if isinstance(x,int):return self.rs[x]
            if self.token(x) not in readers:
                r=self.var();m.add_element(x,self.rs,r);readers[self.token(x)]=r
            return readers[self.token(x)]
        # One naming anchor per glyph/body; subsequent observations cancel the
        # entire earlier reset prefix. Every equality remains exact.
        for b,row in enumerate(ct):
            seen={}
            for t,y in enumerate(row):
                u=seen.get(y,0);rhs=reader(pt[b][u]) if y in seen else q[y]
                self.connect(reader(pt[b][t]),tuple(reversed(pt[b][u:t])),rhs);seen[y]=t
                if self.elapsed()-self.last>3:self.checkpoint('building')
                if self.elapsed()>self.p['cap']:
                    self.checkpoint('build_cap');write(self.output,dict(status='CAPPED',reason=reason,keys=[],seconds=self.elapsed(),progress=self.progress));return
        self.checkpoint('search');s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=max(.01,self.p['cap']-self.elapsed());s.parameters.random_seed=self.p.get('solver_seed',1234)
        s.parameters.cp_model_presolve=self.p.get('presolve',True);s.parameters.log_search_progress=False
        def extract_value(value):
            val=lambda x:x if isinstance(x,int) else value(x)
            T=self.Tfixed if self.Tfixed is not None else [endpoint(((val(u),val(v)),(val(w),val(z))),n) for u,v,w,z in self.uv]
            key=dict(T=T,q=[value(x) for x in q],plaintext=[[val(x) for x in row] for row in pt]);verify(self.p,key);return key
        if self.p.get('enumerate_all',False):
            owner=self
            class Collector(cp_model.CpSolverSolutionCallback):
                def on_solution_callback(self):owner.keys.append(extract_value(self.value))
            s.parameters.enumerate_all_solutions=True;result=s.solve(m,Collector())
        else:result=s.solve(m)
        if result in (cp_model.OPTIMAL,cp_model.FEASIBLE):
            if not self.p.get('enumerate_all',False):self.keys=[extract_value(s.value)]
            complete=self.p.get('enumerate_all',False) and result==cp_model.OPTIMAL;status='SAT';reason='SCALAR_REENCRYPTION'
        elif result==cp_model.INFEASIBLE:status='UNSAT';reason='EXACT_ROUTE_UNSAT';complete=True
        elif result==cp_model.MODEL_INVALID:status='ERROR';reason=s.solution_info()
        else:reason='CP_SAT_TIME_LIMIT'
        self.checkpoint('finished');self.progress.update(conflicts=s.num_conflicts,branches=s.num_branches,solver_seconds=s.wall_time,solver_status=s.status_name(result))
        out=dict(status=status,reason=reason,keys=self.keys,complete=complete,seconds=self.elapsed(),progress=self.progress);write(self.output,out);print(status,round(self.elapsed(),3),'branches',s.num_branches,flush=True);return out
if __name__=='__main__':Routes(read(sys.argv[1]),sys.argv[2]).run()
