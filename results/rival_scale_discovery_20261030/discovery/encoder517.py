"""Exact lazy inverse-card discovery; no per-step deck or transition tableau.

Only positions of emitted cards are tracked, on demand. Unchecked emission
constraints form a relaxation; replay adds violated paths until a candidate
is a complete physical witness. Reused476 source support and key semantics
are imported read-only. No evaluator answer is imported by this module.
"""
import time
from ortools.sat.python import cp_model
import common517 as c
c.install()
from encoder476 import Encoding as Original, domains

class Encoding(Original):
    def __init__(self,packet,source=True,fixed_text=None,full_paths=False):
        self.packet=packet
        p=packet['params'];n,a,m=p['n'],p['a'],p['m']
        assert len(packet['ciphertext'])==9 and p['f']>=a and min(p['f'],n-p['f'])>=2
        self.model=M=cp_model.CpModel()
        V=lambda lo,hi,name:M.new_int_var(lo,hi,name)
        self.S=[V(0,n-1,f'S{x}') for x in range(n)]
        self.R=[V(0,n-1,f'R{j}') for j in range(a)]
        M.add_all_different(self.S);M.add_all_different(self.R)
        self.recipes=domains(n,m)
        self.T=[[V(0,n-1,f'T{j}_{x}') for x in range(n)] for j in range(a)]
        self.U=[[V(0,n-1,f'U{j}_{x}') for x in range(n)] for j in range(a)]
        for j in range(a):
            M.add_allowed_assignments(self.T[j],list(self.recipes))
            for x in range(n):M.add_element(self.T[j][x],self.S,self.U[j][x])
            M.add_all_different(self.U[j])
            for k in range(a):
                z=V(0,n-1,f'nodouble{j}_{k}')
                M.add_element(self.R[k],self.U[j],z);M.add(z!=self.R[j])
        self.uflat=[x for row in self.U for x in row]
        self.P=[[V(0,a-1,f'p{b}_{t}') for t in range(len(row))] for b,row in enumerate(packet['ciphertext'])]
        self.flat=[x for row in self.P for x in row]
        M.add(self.flat[0]==0);high=0
        for i,x in enumerate(self.flat[1:],1):
            M.add(x<=high+1);nxt=V(0,a-1,f'max{i}')
            M.add_max_equality(nxt,[high,x]);high=nxt
        if fixed_text is not None:
            assert len(fixed_text)==len(self.flat)
            for x,y in zip(self.flat,fixed_text):M.add(x==y)
        self.paths={};self.emissions=set();self.path_steps=0
        # Start with the seven deterministic opening columns; refine only
        # violations beyond them. The rule is the same at all N and all seeds.
        for b,row in enumerate(packet['ciphertext']):
            for t in range(len(row) if full_paths else min(7,len(row))):self.add_emission(b,t)
        if source:self.source()

    def add_emission(self,b,t):
        if (b,t) in self.emissions:return False
        M=self.model;n=self.packet['params']['n'];a=self.packet['params']['a']
        card=self.packet['ciphertext'][b][t]
        path=self.paths.setdefault((b,card),[card])
        # pos_(k+1)=U_(p_k)^(-1)[pos_k], equivalently
        # Uflat[n*p_k+pos_(k+1)]=pos_k. Permutation U makes it unique.
        for k in range(len(path)-1,t):
            nxt=M.new_int_var(0,n-1,f'path{b}_{card}_{k+1}')
            idx=M.new_int_var(0,n*a-1,f'pathidx{b}_{card}_{k}')
            M.add(idx==n*self.P[b][k]+nxt)
            M.add_element(idx,self.uflat,path[-1])
            path.append(nxt);self.path_steps+=1
        M.add_element(self.P[b][t],self.R,path[t])
        self.emissions.add((b,t));return True

    def refine(self,text,observed):
        # One earliest violated read per body each iteration; paths are reused.
        added=[]
        for b,(got,want) in enumerate(zip(observed,self.packet['ciphertext'])):
            for t,(x,y) in enumerate(zip(got,want)):
                if x!=y:
                    assert (b,t) not in self.emissions,('encoded path violated',b,t)
                    assert self.add_emission(b,t)
                    added.append([b,t]);break
        assert added
        return added

    def size(self):
        groups={}
        for v in self.model.proto.variables:
            name=v.name
            group=('inverse_card_position' if name.startswith('path') and not name.startswith('pathidx') else
                   'path_index' if name.startswith('pathidx') else
                   'key' if name.startswith(('S','R','T','U','nodouble')) else
                   'source' if name.startswith(('base','fork','edit','start','idx','obs','motif','child','exempt','at6','last')) else
                   'plaintext')
            groups[group]=groups.get(group,0)+1
        kinds={}
        for v in self.model.proto.constraints:
            # pybind proto supports has_* accessors, not WhichOneof.
            for kind in ('element','table','linear','all_diff','lin_max','bool_or','bool_and','exactly_one'):
                if getattr(v,'has_'+kind)():kinds[kind]=kinds.get(kind,0)+1;break
        return dict(variables=len(self.model.proto.variables),constraints=len(self.model.proto.constraints),
            variable_groups=groups,constraint_types=kinds,path_steps=self.path_steps,
            tracked_cards=len(self.paths),enforced_emissions=len(self.emissions))


def propose(packet,stem,cap,seed,source=True,fixed_text=None,max_classes=None):
    start=time.monotonic();E=Encoding(packet,source=source,fixed_text=fixed_text)
    built=time.monotonic();initial=E.size()
    assert not E.model.validate(),E.model.validate()
    E.model.export_to_file(str(c.ROOT/f'generated/solver/{stem}.initial.pbtxt'))
    records=[];complete=False;calls=[];refinements=[]
    totals=dict(conflicts=0,branches=0,binary_propagations=0,integer_propagations=0,solver_seconds=0.,deterministic_time=0.)
    from solver270 import physical,legal
    from source_probability import probability
    while totals['solver_seconds']<cap:
        solver=cp_model.CpSolver();solver.parameters.num_search_workers=1
        solver.parameters.max_time_in_seconds=cap-totals['solver_seconds']
        solver.parameters.random_seed=seed;solver.parameters.log_search_progress=True
        solver.parameters.log_to_stdout=False;logs=[];solver.log_callback=logs.append
        status=solver.solve(E.model);response=solver.response_proto
        for name in ('conflicts','branches','binary_propagations','integer_propagations'):
            totals[name]+=getattr(response,'num_'+name)
        totals['solver_seconds']+=solver.wall_time;totals['deterministic_time']+=response.deterministic_time
        calls.append(dict(status=solver.status_name(status),seconds=solver.wall_time,stats=solver.response_stats(),size=E.size()))
        with (c.ROOT/f'generated/solver/{stem}.log').open('a') as f:f.write(''.join(logs))
        if status==cp_model.INFEASIBLE:complete=True;break
        if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):break
        flat=tuple(solver.value(x) for x in E.flat);assert flat==c.canon(flat)
        key=E.witness(solver);assert legal(key)
        text=c.history().split(flat,packet['params']['lengths'])
        observed=physical(key,text)
        if observed!=packet['ciphertext']:
            refinements.append(dict(call=len(calls),added=E.refine(text,observed)))
        else:
            assert c.history().old.encode(key,text)==packet['ciphertext']
            assert c.history().old.decode(key,packet['ciphertext'])==text
            likelihood=probability(packet['params'],text)
            assert likelihood>0 or not source
            records.append(dict(plaintext=flat,key=key,source=str(likelihood)))
            E.block_class(flat)
        c.save(f'generated/solver/{stem}.progress.json',dict(classes=records,stats=totals,
            calls=len(calls),refinements=refinements,final_size=E.size()))
        if max_classes and len(records)>=max_classes:break
    E.model.export_to_file(str(c.ROOT/f'generated/solver/{stem}.final.pbtxt'))
    out=dict(tag=packet['tag'],classes=records,complete=complete,calls=calls,refinements=refinements,
        stats=totals,encoding_seconds=built-start,initial_size=initial,final_size=E.size(),
        overhead_seconds=time.monotonic()-start-totals['solver_seconds'],seconds=time.monotonic()-start,
        variables=len(E.model.proto.variables),constraints=len(E.model.proto.constraints),posterior_complete=False,
        note='Only physically replayed positive classes returned. Completion requires relaxed model INFEASIBLE after class blocks; posterior additionally requires complete fibres.')
    c.save(f'generated/solver/{stem}.output.json',out);return out

# Eager ONLY over cards actually read, for exact fixed-text fibre integration.
# All auxiliary positions/indices are deterministic given text and effective key.
class FibreEncoding(Encoding):
    def __init__(self,packet,source=True,fixed_text=None):
        super().__init__(packet,source=source,fixed_text=fixed_text,full_paths=True)
