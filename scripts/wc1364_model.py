"""Exact L1249 CP-SAT model, using a product of two transpositions.

Two equal transpositions give identity; intersecting pairs give a 3-cycle;
disjoint pairs give two swaps. Self pairs are excluded, so no odd row occurs.
This parameterization covers exactly the identity/3-cycle/double-swap law.
"""
from wc1364_common import *
from ortools.sat.python import cp_model

def decompose(row):
    n=len(row);support=[i for i,v in enumerate(row) if i!=v]
    if not support:return [0,1,0,1]
    pairs=list(itertools.combinations(support,2))
    for u,v in pairs:
        for w,z in pairs:
            q=list(range(n));q[u],q[v]=q[v],q[u];q[w],q[z]=q[z],q[w]
            if q==row:return [u,v,w,z]
    raise AssertionError('ILLEGAL_ROW')

def build(packet,answer,size=0,distance=0,fix=False,bad_prefix=False,bad_row=False,objective=False):
    began=awake();m=cp_model.CpModel();n=packet['n'];a=packet['a'];rs=[n*j//a for j in range(a)]
    q=[m.new_int_var(0,n-1,f'q{i}') for i in range(n)];m.add_all_different(q)
    def hint(v,x):m.add_hint(v,int(x))
    for v,x in zip(q,answer['key']['q']):
        hint(v,x)
        if fix:m.add(v==x)
    endpoints=[];rows=[]
    for x in range(a):
        e=[m.new_int_var(0,n-1,f'e{x}_{j}') for j in range(4)]
        m.add(e[0]<e[1]);m.add(e[2]<e[3]);planted=decompose(answer['key']['T'][x])
        for v,z in zip(e,planted):
            hint(v,z)
            if fix:m.add(v==z)
        # Equal transpositions are the canonical identity for the first row.
        if x==0:
            for v,z in zip(e,[0,1,0,1]):m.add(v==z)
        row=[m.new_int_var(0,n-1,f'T{x}_{r}') for r in range(n)]
        # Swapping an identity vector twice computes the pull permutation.
        def swap(values,u,v,prefix,hvalues,hu,hv):
            at_u=m.new_int_var(0,n-1,prefix+'_u');at_v=m.new_int_var(0,n-1,prefix+'_v')
            m.add_element(u,values,at_u);m.add_element(v,values,at_v)
            hint(at_u,hvalues[hu]);hint(at_v,hvalues[hv])
            out=[]
            for r in range(n):
                is_u=m.new_bool_var(prefix+f'_iu{r}');is_v=m.new_bool_var(prefix+f'_iv{r}')
                m.add(u==r).only_enforce_if(is_u);m.add(u!=r).only_enforce_if(~is_u)
                m.add(v==r).only_enforce_if(is_v);m.add(v!=r).only_enforce_if(~is_v)
                y=m.new_int_var(0,n-1,prefix+f'_{r}')
                m.add(y==at_v).only_enforce_if(is_u);m.add(y==at_u).only_enforce_if(is_v)
                m.add(y==values[r]).only_enforce_if([~is_u,~is_v])
                hint(is_u,hu==r);hint(is_v,hv==r)
                hint(y,hvalues[hv] if r==hu else hvalues[hu] if r==hv else hvalues[r])
                out.append(y)
            return out
        first=swap(list(range(n)),e[0],e[1],f'k{x}a',list(range(n)),*planted[:2])
        hfirst=list(range(n));hfirst[planted[0]],hfirst[planted[1]]=hfirst[planted[1]],hfirst[planted[0]]
        second=swap(first,e[2],e[3],f'k{x}b',hfirst,*planted[2:])
        for r in range(n):
            m.add(row[r]==second[r]);hint(row[r],answer['key']['T'][x][r])
            if r in rs:m.add(row[r]!=(rs[x]-1)%n)
            if fix:m.add(row[r]==answer['key']['T'][x][r])
        if bad_row and x==1:
            # A single transposition has odd parity and is outside L1249.
            illegal=list(range(n));outside=next(r for r in range(n) if r not in rs)
            illegal[0],illegal[outside]=illegal[outside],illegal[0]
            for v,z in zip(row,illegal):m.add(v==z)
        endpoints.append(e);rows.append(row)
    texts=[];different=[]
    for b,(ct,crib,truth) in enumerate(zip(packet['ciphertext'],packet['crib'],answer['plaintext'])):
        length=min(size,len(ct)) if size else len(ct);deck=q;hdeck=answer['key']['q'][:];text=[]
        for t in range(length):
            true=truth[t];forced=crib[t]
            if bad_prefix and b==0 and t==0:forced=(forced+1)%a
            x=m.new_int_var(0,a-1,f'x{b}_{t}');hint(x,true)
            if forced is not None:m.add(x==forced)
            if fix and not bad_prefix:m.add(x==true)
            site=m.new_int_var(0,n-1,f'r{b}_{t}');m.add_element(x,rs,site);m.add_element(site,deck,ct[t]);hint(site,rs[true])
            if forced is None:
                d=m.new_bool_var(f'd{b}_{t}');m.add(x!=true).only_enforce_if(d);m.add(x==true).only_enforce_if(~d);hint(d,0);different.append(d)
            text.append(x)
            if t==length-1:continue
            selected=[];hs=decompose(answer['key']['T'][true])
            for j in range(4):
                v=m.new_int_var(0,n-1,f's{b}_{t}_{j}');m.add_element(x,[e[j] for e in endpoints],v);hint(v,hs[j]);selected.append(v)
            advanced=deck[1:]+deck[:1];ha=hdeck[1:]+hdeck[:1]
            first=swap(advanced,selected[0],selected[1],f'b{b}t{t}a',ha,*hs[:2])
            ha[hs[0]],ha[hs[1]]=ha[hs[1]],ha[hs[0]]
            deck=swap(first,selected[2],selected[3],f'b{b}t{t}b',ha,*hs[2:])
            ha[hs[2]],ha[hs[3]]=ha[hs[3]],ha[hs[2]];hdeck=ha
        texts.append(text)
    if distance:m.add(sum(different)>=distance)
    if objective:m.maximize(sum(different))
    return m,dict(q=q,T=rows,text=texts,different=different,build_seconds=awake()-began)

def solve(packet,answer,size=0,distance=0,cap=60,**kw):
    m,v=build(packet,answer,size,distance,**kw)
    s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=cap
    s.parameters.random_seed=1364;s.parameters.log_search_progress=True
    status=s.solve(m);name=s.status_name(status)
    result=dict(status=name,solver_seconds=s.wall_time,build_seconds=v['build_seconds'],variables=len(m.proto.variables),constraints=len(m.proto.constraints),size=size,distance_required=distance,stats=s.response_stats())
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        result.update(key=dict(q=[s.value(z) for z in v['q']],T=[[s.value(z) for z in row] for row in v['T']]),plaintext=[[s.value(z) for z in row] for row in v['text']],distance=sum(s.value(z) for z in v['different']))
    return result
