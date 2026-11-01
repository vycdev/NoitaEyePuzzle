"""Two synthetic routes; no file IO. Composition is right composition."""
import itertools, math

def words(length): return [list(x) for x in itertools.product(range(2),repeat=length)]
def permutations(n): return [list(x) for x in itertools.permutations(range(n))]
def mul(p,q): return [p[x] for x in q]
def inv(p):
    q=[0]*len(p)
    for i,x in enumerate(p): q[x]=i
    return q

def problem(n,a,conjugacy=False):
    s=list(reversed(range(n))) if conjugacy else list(range(n))
    label=list(reversed(range(n))) if conjugacy else list(range(n))
    actions=[]
    for x in range(a):
        t=list(range(n))
        if x: t[x],t[(x+1)%a]=t[(x+1)%a],t[x]
        u=[0]*n
        for j in range(n): u[s[j]]=s[(t[j]+n//2)%n]
        actions.append(u)
    d=[0]*n
    for j in range(n): d[s[j]]=label[j]
    return dict(N=n,A=a,readers=s[:a],D0=d,U=actions)

def physical_b(w,p):
    d=p['D0'][:]; y=[]
    for x in w:
        y.append(d[p['readers'][x]])
        d=[d[j] for j in p['U'][x]]
    return y

def physical_e(w,p): return physical_b(w[::-1],p)[::-1]

def physical_pre(w,g,p,post=False):
    d=g[:]; y=[]
    for x in w:
        if post: y.append(d[p['readers'][x]])
        d=[d[j] for j in inv(p['U'][x])]
        if not post: y.append(d[p['readers'][x]])
    return y

def canonical(w,p,reverse_fault=False):
    d=p['D0'][:]
    for x in (w if reverse_fault else w[::-1]): d=mul(d,p['U'][x])
    return d

def symbolic(w,p):
    n=p['N']; suffix=list(range(n)); y=[0]*len(w)
    # Right suffix represented as label-to-slot preimage, distinct from A's deck updates.
    location=inv(p['D0'])
    for i in range(len(w)-1,-1,-1):
        y[i]=location.index(p['readers'][w[i]])
        ui=inv(p['U'][w[i]])
        location=[ui[x] for x in location]
    can=inv(location)
    path=list(range(n)); slots=[]
    for x in w:
        # Explicit symbolic substitution, not physical label movement.
        ui=inv(p['U'][x]); path=[path[ui[j]] for j in range(n)]
        slots.append(path[p['readers'][x]])
    return y,can,slots

def partial(slots,y):
    f={}; back={}
    for q,z in zip(slots,y):
        if q in f and f[q]!=z or z in back and back[z]!=q: return None
        f[q]=z; back[z]=q
    return sorted([q,z] for q,z in f.items())

def completions(f,n):
    if f is None: return []
    fixed=dict(f); free=[q for q in range(n) if q not in fixed]
    labels=[z for z in range(n) if z not in fixed.values()]; out=[]
    for rest in itertools.permutations(labels):
        d=[fixed.get(q,-1) for q in range(n)]
        for q,z in zip(free,rest): d[q]=z
        out.append(d)
    return out

def source_row(w,p,decks,engine,fault,companion):
    if engine=='A':
        y=physical_e(w,p); can=canonical(w,p)
        ident=dict(p); ident['D0']=list(range(p['N']))
        slots=physical_pre(w,list(range(p['N'])),p)
        f=partial(slots,y)
        trials=[physical_pre(w,d,p,post=fault=='post') for d in decks]
        compat=[i for i,v in enumerate(trials) if v==y]
        count=math.factorial(p['N']-len(f))
    else:
        y,can,slots=symbolic(w,p); f=partial(slots,y)
        completed={tuple(x) for x in completions(f,p['N'])}
        trials=[[d[q] for q in slots] for d in decks]
        compat=[i for i,d in enumerate(decks) if tuple(d) in completed]
        count=len(completed)
    chosen=can[:]
    if fault=='fixed_D0': chosen=p['D0'][:]
    if fault=='reverse_product': chosen=canonical(w,p,True)
    if companion=='unused':
        free=[q for q in range(p['N']) if q not in slots]
        chosen[free[0]],chosen[free[1]]=chosen[free[1]],chosen[free[0]]
    wire=physical_pre(w,chosen,p,post=fault=='post') if engine=='A' else [chosen[q] for q in slots]
    return dict(source=w,target=y,canonical=can,slots=slots,constraints=f,
                completion_count=count+(fault=='completion'),
                compatible=compat,trial_wires=trials,selected_deck=chosen,selected_wire=wire)

def native(engine,fault,conjugacy):
    out=[]
    for n,a,family in ((7,2,[[0,0],[0,1]]),(83,27,[[2,0],[2,1],[2,2]]),(83,30,[[2,0],[2,1],[2,2]])):
        p=problem(n,a,conjugacy); wires=[]
        for w in family: wires.append(physical_e(w,p) if engine=='A' else symbolic(w,p)[0])
        k=len({y[0] for y in wires})
        out.append(dict(N=n,A=a,sources=family,wires=wires,lower_states=k,
                        lower_bits=(k-1).bit_length(),upper_states=math.factorial(n),
                        upper_bits=(math.factorial(n)-1).bit_length()))
    return out
