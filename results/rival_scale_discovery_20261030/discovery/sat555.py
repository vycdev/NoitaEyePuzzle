"""P2: exact finite-domain CNF, persistent incremental Glucose, no answers."""
import itertools, json, time
from pysat.solvers import Solver
import common555 as c
c.install();c.history()
from encoder517 import Encoding

class CNF:
    def __init__(self,model):
        self.model=model;self.solver=Solver(name='g4');self.next=0
        self.true=self.new();self.solver.add_clause([self.true])
        self.values=[];self.done=0;self.clauses=1
    def new(self):self.next+=1;return self.next
    def add(self,row,guard=()):
        row=list(guard)+list(row)
        if self.true in row:return
        row=list(set(x for x in row if x!=-self.true))
        if any(-x in row for x in row):return
        self.solver.add_clause(row);self.clauses+=1
    def domain(self,i):return self.values[i]
    def lit(self,i,v):return self.values[i].get(v,-self.true)
    def boolean(self,ref):
        return self.lit(ref,1) if ref>=0 else -self.lit(-ref-1,1)
    def expr(self,e):
        assert len(e.vars)<=1,('multi-term expression',str(e))
        if not e.vars:return {e.offset:self.true}
        assert e.coeffs[0]!=0
        return {e.offset+e.coeffs[0]*v:lit for v,lit in self.domain(e.vars[0]).items()}
    def equal(self,x,y,guard=()):
        for v in x.keys()|y.keys():
            a=x.get(v,-self.true);b=y.get(v,-self.true)
            self.add([-a,b],guard);self.add([-b,a],guard)
    def table(self,exprs,rows,guard=()):
        domains=[self.expr(e) for e in exprs]
        rows=list(dict.fromkeys(tuple(row) for row in rows))
        rows=[r for r in rows if all(v in dom for v,dom in zip(r,domains))]
        selectors=[];support=[{v:[] for v in dom} for dom in domains]
        for row in rows:
            lit=self.new();selectors.append(lit)
            for i,v in enumerate(row):
                self.add([-lit,domains[i][v]],guard);support[i][v].append(lit)
        self.add(selectors,guard)
        for i,dom in enumerate(domains):
            for v,lit in dom.items():self.add([-lit,*support[i][v]],guard)
    def relation(self,indices,predicate,guard=()):
        indices=list(dict.fromkeys(indices))
        domains=[self.domain(i) for i in indices]
        rows=list(itertools.product(*domains))
        if len(indices)<=2:
            for row in rows:
                if not predicate(dict(zip(indices,row))):self.add([-dom[v] for dom,v in zip(domains,row)],guard)
        else:
            # Linear/index and maximum constraints have at most three variables.
            assert len(indices)<=3,('unexpected relation arity',indices)
            good=[r for r in rows if predicate(dict(zip(indices,r)))]
            sels=[];support=[{v:[] for v in d} for d in domains]
            for row in good:
                s=self.new();sels.append(s)
                for k,(d,v) in enumerate(zip(domains,row)):
                    self.add([-s,d[v]],guard);support[k][v].append(s)
            self.add(sels,guard)
            for k,d in enumerate(domains):
                for v,lit in d.items():self.add([-lit,*support[k][v]],guard)
    def sync(self):
        proto=self.model.proto
        for var in list(proto.variables)[len(self.values):]:
            vals=[x for lo,hi in zip(list(var.domain)[::2],list(var.domain)[1::2]) for x in range(lo,hi+1)]
            assert len(vals)<1000,(var.name,len(vals))
            d={v:self.new() for v in vals} if len(vals)>1 else {vals[0]:self.true}
            self.values.append(d);lits=list(d.values());self.add(lits)
            for i,lit in enumerate(lits):
                for other in lits[i+1:]:self.add([-lit,-other])
        for q in list(proto.constraints)[self.done:]:
            g=[-self.boolean(i) for i in q.enforcement_literal]
            if q.has_linear():
                e=q.linear
                def valid(row,e=e):
                    total=sum(k*row[i] for i,k in zip(e.vars,e.coeffs))
                    return any(lo<=total<=hi for lo,hi in zip(list(e.domain)[::2],list(e.domain)[1::2]))
                self.relation(e.vars,valid,g)
            elif q.has_element():
                e=q.element;idx=self.expr(e.linear_index);target=self.expr(e.linear_target)
                for v,lit in idx.items():
                    if 0<=v<len(e.exprs):self.equal(self.expr(e.exprs[v]),target,[*g,-lit])
                    else:self.add([-lit],g)
            elif q.has_all_diff():
                es=[self.expr(e) for e in q.all_diff.exprs]
                for i,x in enumerate(es):
                    for y in es[i+1:]:
                        for v in x.keys()&y.keys():self.add([-x[v],-y[v]],g)
            elif q.has_table():
                e=q.table;width=len(e.exprs);rows=[list(e.values)[i:i+width] for i in range(0,len(e.values),width)]
                if e.negated:
                    es=[self.expr(v) for v in e.exprs]
                    for row in rows:self.add([-dom.get(v,-self.true) for dom,v in zip(es,row)],g)
                else:self.table(e.exprs,rows,g)
            elif q.has_lin_max():
                e=q.lin_max;indices=[v for x in [e.target,*e.exprs] for v in x.vars]
                def ev(e,row):return e.offset+sum(k*row[i] for i,k in zip(e.vars,e.coeffs))
                self.relation(indices,lambda row:ev(e.target,row)==max(ev(x,row) for x in e.exprs),g)
            elif q.has_bool_or():self.add([self.boolean(v) for v in q.bool_or.literals],g)
            elif q.has_bool_and():
                for v in q.bool_and.literals:self.add([self.boolean(v)],g)
            elif q.has_exactly_one():
                lits=[self.boolean(v) for v in q.exactly_one.literals];self.add(lits,g)
                for i,lit in enumerate(lits):
                    for other in lits[i+1:]:self.add([-lit,-other],g)
            else:raise ValueError('Unsupported constraint '+str(q)[:100])
        self.done=len(proto.constraints)
    def value(self,model,var):
        return next(v for v,lit in self.values[var.index].items() if (lit==self.true or lit in model))

def normalized(packet):
    labels=list(dict.fromkeys(x for row in packet['ciphertext'] for x in row))
    labels+=sorted(set(range(packet['params']['n']))-set(labels));h={v:i for i,v in enumerate(labels)}
    out={**packet,'ciphertext':[[h[x] for x in row] for row in packet['ciphertext']]}
    return out,labels,h

def unnormalize(key,labels,h):
    n=key['n']
    out={**key,'deck':list(range(n)),
        'S':[labels[key['S'][h[x]]] for x in range(n)],
        'read':[labels[x] for x in key['read']], 'F':sorted(labels[x] for x in key['F']),
        'actions':[[labels[u[h[x]]] for x in range(n)] for u in key['actions']],
        'pairs':[[[labels[x],labels[y]] for x,y in row] for row in key['pairs']]}
    return out

def propose(packet,stem,cap,seed=555):
    start=time.monotonic();norm,labels,h=normalized(packet);E=Encoding(norm)
    for b,row in enumerate(norm['ciphertext']):
        for t in range(min(2*packet['params']['n']+1,len(row))):E.add_emission(b,t)
    M=E.model;a=packet['params']['a'];M.add(E.R[0]==norm['ciphertext'][0][0])
    last=next(i for i,v in enumerate(M.proto.variables) if v.name==f'max{len(E.flat)-1}')
    high=M.get_int_var_from_proto_index(last)
    for j in range(1,a-1):
        unused=M.new_bool_var(f'unused{j}');M.add(high<j).only_enforce_if(unused)
        M.add(high>=j).only_enforce_if(unused.Not());M.add(E.R[j]<E.R[j+1]).only_enforce_if(unused)
    C=CNF(M);C.sync();built=time.monotonic();classes=[];calls=[];refinements=[];complete=False
    costs=dict(encoding=built-start,solving=0.,class_blocks=0.,replay=0.)
    c.save(f'generated/solver/{stem}.progress.json',dict(classes=[],complete=False,costs=costs,seconds=time.monotonic()-start,final_status='UNKNOWN'))
    from solver270 import physical,legal
    from source_probability import probability
    class Values:
        def __init__(self,truth):self.truth=truth
        def value(self,v):return C.value(self.truth,v)
    try:
        while time.monotonic()-start<cap:
            C.solver.conf_budget(1000)
            t=time.monotonic();status=C.solver.solve_limited();seconds=time.monotonic()-t
            costs['solving']+=seconds
            calls.append(dict(status='SAT' if status is True else 'INFEASIBLE' if status is False else 'BUDGET',seconds=seconds))
            if status is False:complete=True;break
            if status is None:continue
            replay_start=time.monotonic()
            values=Values(set(x for x in C.solver.get_model() if x>0));flat=tuple(values.value(x) for x in E.flat)
            assert flat==c.canon(flat)
            key=E.witness(values);text=c.history().split(flat,packet['params']['lengths'])
            observed=physical(key,text)
            if observed!=norm['ciphertext']:
                costs['replay']+=time.monotonic()-replay_start
                refine_start=time.monotonic();refinements.append(E.refine(text,observed));C.sync();costs['encoding']+=time.monotonic()-refine_start;continue
            key=unnormalize(key,labels,h)
            assert legal(key) and physical(key,text)==packet['ciphertext']
            assert c.history().old.encode(key,text)==packet['ciphertext']
            assert c.history().old.decode(key,packet['ciphertext'])==text
            likelihood=probability(packet['params'],text);assert likelihood>0
            costs['replay']+=time.monotonic()-replay_start
            classes.append(dict(plaintext=flat,key=key,source=str(likelihood),found_seconds=time.monotonic()-start))
            c.save(f'generated/solver/{stem}.progress.json',dict(classes=classes,complete=False,costs=costs,seconds=time.monotonic()-start,final_status='UNKNOWN'))
            block_start=time.monotonic();E.block_class(flat);C.sync();costs['class_blocks']+=time.monotonic()-block_start
        out=dict(tag=packet['tag'],classes=classes,complete=complete,seconds=time.monotonic()-start,
            encoding_seconds=built-start,costs=costs,calls=calls,refinements=refinements,
            final_status='INFEASIBLE' if complete else 'UNKNOWN',sat_variables=C.next,clauses=C.clauses,
            stats=C.solver.accum_stats(),persistent_solver_instances=1,card_normalization=labels)
        c.save(f'generated/solver/{stem}.output.json',out);return out
    finally:C.solver.delete()
