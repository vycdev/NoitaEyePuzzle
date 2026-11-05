"""Ciphertext-only source best-first and action-history beam for the deck puzzle.

The pinned 1086 circuit builder is executed verbatim. Prefix constraints are
added outside it; UNKNOWN propagation never removes a possible continuation.
"""
from lr1090_common import *
from ortools.sat.python import cp_model
import numpy as np
from functools import lru_cache

CP_SOURCE=ROOT/'scripts/pd1086_cp_solver.py'
src=CP_SOURCE.read_text()
builder=src[src.index(' model=cp_model.CpModel()'):src.index(' witnesses=[];')]
builder_header="def build(m,ct,supplied=None,given_classmap=None):\n n=m['n'];A=m['A'];K=len(m['actions']);unknown=m['rule']=='unknown'and given_classmap is None;hm=classes(m)if given_classmap is None else given_classmap\n"
exec(compile(builder_header+builder+" return model,initial,H,trie,body_nodes,letters\n",str(CP_SOURCE)+'#unchanged_builder','exec'),globals())

class Language:
    def __init__(self):
        self.meta=read(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json')
        self.raw=np.memmap(ROOT/self.meta['table']['path'],mode='r',dtype='<f8')
        self.tabs={};self.relaxed={};off=0
        for n in range(1,6):
            self.tabs[n]=self.raw[off:off+27**n];off+=27**n
            self.relaxed[n]=self.tabs[n].reshape((-1,27)).max(axis=0)
        self.maxabs=float(-self.raw.min())
    @lru_cache(maxsize=250000)
    def factor(self,masks):
        choices=[[a for a in range(27)if m>>a&1]for m in masks]
        if not all(choices):return -math.inf
        if math.prod(map(len,choices))>4096:
            return float(max(self.relaxed[len(masks)][a]for a in choices[-1]))
        ix=np.array([0],dtype=np.int64)
        for ch in choices:ix=(ix[:,None]*27+np.asarray(ch)).ravel()
        return float(self.tabs[len(masks)][ix].max())
    def bound(self,paths,domains):
        # 1080 independent-factor bound, 4096-combination fallback and upward
        # additions. Per-body source domains relax all cross-factor constraints.
        full=0.;symbols=sum(map(len,paths))
        for path in paths:
            total=0.
            for t in range(len(path)):
                masks=tuple(domains[v]for v in path[max(0,t-4):t+1])
                total=math.nextafter(total+self.factor(masks),math.inf)
            full=math.nextafter(full+total,math.inf)
        slack=2*symbols*symbols*self.maxabs*np.finfo(float).eps
        return math.nextafter(full+slack,math.inf)
    def score(self,text):
        total=0.
        for row in text:
            ix=0
            for t,a in enumerate(row):
                n=min(5,t+1);ix=(ix*27+a)%(27**n);total+=float(self.tabs[n][ix])
        return total

class Circuit:
    def __init__(self,m,ct,supplied=None,given_classmap=None):
        self.m=m;self.ct=ct
        self.hm=classes(m)if given_classmap is None else list(given_classmap)
        self.model,self.initial,self.H,self.trie,self.paths,self.letters=build(m,ct,supplied,given_classmap)
        self.order=sorted(self.letters,key=lambda v:(self.trie[v]['depth'],v))
        self.action_order=[v for v in self.order if self.trie[v]['ch']]
        self.source_index={v:x.Index()for v,x in self.letters.items()}
        names={v.name:i for i,v in enumerate(self.model.Proto().variables)}
        self.action_index={v:names[f'p{v}']for v in self.action_order}
        self.nvars=len(names)
    def fixed(self,prefix,kind):
        model=self.model.Clone();order=self.order if kind=='A'else self.action_order
        indices=self.source_index if kind=='A'else self.action_index
        for node,value in zip(order,prefix):model.Add(model.GetIntVarFromProtoIndex(indices[node])==value)
        return model
    def first(self,deadline,language):
        solver=cp_model.CpSolver();solver.parameters.num_search_workers=1
        solver.parameters.random_seed=1086000000
        solver.parameters.max_time_in_seconds=max(.001,deadline-time.monotonic())
        st=solver.Solve(self.model)
        if st not in [cp_model.OPTIMAL,cp_model.FEASIBLE]:return [],solver.StatusName(st)
        text=[[solver.Value(self.letters[v])for v in path]for path in self.paths]
        naming=[solver.Value(x)for x in self.initial]
        h=[solver.Value(x)for x in self.H]if self.H is not None else self.hm
        assert encode(self.m,text,naming,h)==self.ct
        return [dict(text=text,naming=naming,classmap=h,score=language.score(text))],solver.StatusName(st)
    def propagate(self,prefix,kind,seconds=.4):
        model=self.fixed(prefix,kind);solver=cp_model.CpSolver()
        solver.parameters.num_search_workers=1;solver.parameters.random_seed=1086000000
        solver.parameters.max_time_in_seconds=max(.001,seconds)
        solver.parameters.stop_after_presolve=True
        solver.parameters.fill_tightened_domains_in_response=True
        st=solver.Solve(model)
        if st==cp_model.INFEASIBLE:return None,dict(status='INFEASIBLE',seconds=solver.WallTime())
        domains={v:(1<<self.m['A'])-1 for v in self.order}
        response=solver.ResponseProto();tight=response.tightened_variables
        if len(tight)==self.nvars:
            # Exact Hall feasibility on the circuit's initial naming domains.
            # A failed perfect matching proves that no circuit completion exists.
            name_domains=[]
            for var in self.initial:
                ds=tight[var.Index()].domain
                name_domains.append([a for i in range(0,len(ds),2)for a in range(ds[i],ds[i+1]+1)])
            owner={}
            def augment(v,seen):
                for value in name_domains[v]:
                    if value in seen:continue
                    seen.add(value)
                    if value not in owner or augment(owner[value],seen):owner[value]=v;return True
                return False
            if any(not augment(v,set())for v in sorted(range(len(name_domains)),key=lambda v:len(name_domains[v]))):
                return None,dict(status='HALL_INFEASIBLE',seconds=solver.WallTime())
            for node,ix in self.source_index.items():
                d=tight[ix].domain;mask=0
                for i in range(0,len(d),2):
                    for a in range(max(0,d[i]),min(self.m['A']-1,d[i+1])+1):mask|=1<<a
                if mask:domains[node]=mask
            for node,ix in self.action_index.items():
                ds=tight[ix].domain;mask=0
                for i in range(0,len(ds),2):
                    for a in range(max(0,ds[i]),min(1,ds[i+1])+1):mask|=1<<a
                if mask:domains[-node]=mask
        if kind=='A':
            for v,a in zip(self.order,prefix):domains[v]=1<<a
        return domains,dict(status=solver.StatusName(st),seconds=solver.WallTime(),tightened=len(tight)==self.nvars)
    def complete(self,prefix,kind,deadline,language,limit=None):
        model=self.fixed(prefix,kind);out=[];complete=False;last=None
        while time.monotonic()<deadline:
            solver=cp_model.CpSolver();solver.parameters.num_search_workers=1
            solver.parameters.random_seed=1086000000
            solver.parameters.max_time_in_seconds=max(.001,deadline-time.monotonic())
            st=solver.Solve(model);last=solver.StatusName(st)
            if st==cp_model.INFEASIBLE:complete=True;break
            if st not in [cp_model.OPTIMAL,cp_model.FEASIBLE]:break
            text=[[solver.Value(self.letters[v])for v in path]for path in self.paths]
            naming=[solver.Value(x)for x in self.initial]
            h=[solver.Value(x)for x in self.H]if self.H is not None else self.hm
            assert encode(self.m,text,naming,h)==self.ct
            out.append(dict(text=text,naming=naming,classmap=h,score=language.score(text)))
            model.AddForbiddenAssignments([self.letters[v]for v in self.order],[[solver.Value(self.letters[v])for v in self.order]])
            if kind=='A':complete=True;break # A fixes the entire plaintext class.
            if limit is not None and len(out)>=limit:break
        return out,complete,last

def ranked(witnesses):
    by={}
    for w in witnesses:
        key=tuple(sum(w['text'],[]))
        if key not in by:by[key]=w
    return sorted(by.values(),key=lambda w:(-w['score'],sum(w['text'],[])))[:5]

def solve(m,ct,label,arm,cap=600,beam_width=32,supplied=None,given_classmap=None):
    clock('call_before',label=label,arm=arm,cap=cap)
    tick=time.monotonic();deadline=tick+cap;language=Language();c=Circuit(m,ct,supplied,given_classmap)
    ip=G/f'inputs/{label}.json';write(ip,dict(recipe=m,ciphertext=ct,arm=arm,cap=cap,beam_width=beam_width,supplied_naming=supplied,supplied_classmap=given_classmap))
    tracepath=G/f'outputs/{label}.trace.jsonl';trace=tracepath.open('w');counts=collections.Counter();best=[];calls=0;maxdepth=0
    # Same exact feasibility warm start for every plant and null. An infeasible
    # root proves EMPTY; a witness only seeds the candidate lower bound.
    best,probe=c.first(min(deadline,time.monotonic()+15),language);calls+=1
    if probe=='INFEASIBLE':root=None;info=dict(status=probe,exact_root_probe=True)
    else:root,info=c.propagate((),arm,min(.4,max(.001,deadline-time.monotonic())));calls+=1
    ub=language.bound(c.paths,root)if root else None
    frontier=[];beam=[];pending=None;exhausted=root is None;serial=0
    if root is not None:
        if arm=='A':heapq.heappush(frontier,(-ub,serial,(),root))
        else:beam=[(ub,(),root)]
        counts[0]=1
    if arm=='A':
        while frontier and time.monotonic()<deadline:
            negub,_,prefix,domains=heapq.heappop(frontier)
            if len(best)==5 and -negub<best[-1]['score']:
                heapq.heappush(frontier,(negub,serial,prefix,domains));break
            while len(prefix)<len(c.order)and domains[c.order[len(prefix)]].bit_count()==1:
                prefix=prefix+(domains[c.order[len(prefix)]].bit_length()-1,)
            maxdepth=max(maxdepth,len(prefix));trace.write(canon(dict(event='expand',prefix=prefix,upper=-negub,frontier=len(frontier)))+'\n')
            if len(prefix)==len(c.order):
                ws,done,cpstatus=c.complete(prefix,'A',deadline,language)
                best=ranked(best+ws)
                if not done:
                    serial+=1;heapq.heappush(frontier,(negub,serial,prefix,domains));break
                continue
            node=c.order[len(prefix)];choices=[a for a in range(m['A'])if domains[node]>>a&1]
            for ai,a in enumerate(choices):
                if time.monotonic()>=deadline:
                    pending=dict(prefix=prefix,unexpanded_values=choices[ai:],upper=-negub);break
                p=prefix+(a,);d,info=c.propagate(p,'A',min(.4,max(.001,deadline-time.monotonic())));calls+=1
                if d is None:continue
                b=language.bound(c.paths,d);counts[len(p)]+=1
                if len(best)==5 and b<best[-1]['score']:continue
                serial+=1;heapq.heappush(frontier,(-b,serial,p,d))
            if pending:break
        exhausted=not frontier and pending is None
        certified=pending is None and (exhausted or len(best)==5 and -frontier[0][0]<best[-1]['score'])
        status=('CERTIFIED_TOPK'if best else'EMPTY')if certified else'CAPPED'
    else:
        # Approximate ordering only: circuit domains -> same optimistic language
        # bound. No action history is supplied from a plant or a crib.
        while beam and time.monotonic()<deadline:
            nxt=[]
            for u,p,d in beam:
                while len(p)<len(c.action_order)and d.get(-c.action_order[len(p)],3).bit_count()==1:
                    p=p+(d[-c.action_order[len(p)]].bit_length()-1,)
                maxdepth=max(maxdepth,len(p))
                trace.write(canon(dict(event='beam_state',depth=len(p),prefix=p,upper=u))+'\n')
                if len(p)==len(c.action_order)or all(d[v].bit_count()==1 for v in c.order):
                    ws,done,cpstatus=c.complete(p,'B',deadline,language);best=ranked(best+ws)
                    if not done:pending=dict(prefix=p,depth=len(p),reason='naming_completion_capped');break
                    continue
                for a in [v for v in range(2)if d.get(-c.action_order[len(p)],3)>>v&1]:
                    if time.monotonic()>=deadline:
                        pending=dict(prefix=p,depth=len(p));break
                    nd,info=c.propagate(p+(a,),'B',min(.4,max(.001,deadline-time.monotonic())));calls+=1
                    if nd is None:continue
                    b=language.bound(c.paths,nd);nxt.append((b,p+(a,),nd));counts[len(p)+1]+=1
                if pending:break
            if pending:break
            nxt.sort(key=lambda x:(-x[0],x[1]));trace.write(canon(dict(event='beam_selection',states=[dict(prefix=p,upper=u,rank=i+1,retained=i<beam_width)for i,(u,p,d)in enumerate(nxt)]))+'\n');beam=nxt[:beam_width]
        exhausted=root is None or not beam and pending is None
        status='EMPTY'if root is None else'BEAM_COMPLETE'if exhausted and time.monotonic()<deadline else'CAPPED'
        # Beam emptiness after truncation is never an exact model exclusion.
        if status=='BEAM_COMPLETE'and not best:status='BEAM_NO_WITNESS'
    trace.close()
    out=dict(status=status,arm=arm,K=5,witnesses=best,seconds=time.monotonic()-tick,cap_seconds=cap,circuit_calls=calls,root_probe_status=probe,root_probe_seconds=15,search_variables=len(c.order)if arm=='A'else len(c.action_order),trie_nodes=len(c.order),max_depth=maxdepth,accepted_prefix_counts_by_depth=dict(counts),counts_are_visited_not_exhaustive=True,frontier_upper=(-frontier[0][0]if frontier else None)if arm=='A'else(max((x[0]for x in beam),default=None)),frontier=[dict(prefix=p,upper=-u,serial=i)for u,i,p,d in frontier]if arm=='A'else[dict(prefix=p,upper=u)for u,p,d in beam],pending=pending,trace=pin(tracepath),root_propagation=info if root is None else None,legality='Pinned1086 circuit builder unchanged; source/action prefix equalities added outside; presolve UNKNOWN retains all unproved possibilities. Circuit INFEASIBLE or exact Hall failure prunes legality. Full witnesses solved by exact circuit.',bound='1080 factor maxima,4096 fallback,upward additions,gamma allowance; no detected-passage pruning or ordering hint',beam_width=beam_width if arm=='B'else None)
    op=G/f'outputs/{label}.json';write(op,out)
    call=dict(label=label,arm=arm,recipe=m['name'],status=status,classes=len(best),seconds=out['seconds'],cap=cap,input=pin(ip),output=pin(op),trace=pin(tracepath),supplied_key=supplied is not None,source=pin(Path(__file__)))
    with (G/'calls.jsonl').open('a')as f:f.write(canon(call)+'\n')
    clock('call_after',label=label,status=status,classes=len(best),depth=maxdepth,cp_calls=calls)
    return out,call

if __name__=='__main__':
    x=read(sys.argv[1]);arm=sys.argv[2];label=sys.argv[3];cap=float(sys.argv[4])if len(sys.argv)>4 else 600
    solve(x['recipe'],x['ciphertext'],label,arm,cap=cap)
