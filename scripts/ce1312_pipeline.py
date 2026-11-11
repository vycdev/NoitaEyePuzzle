"""TIETRIM1311 task-local copy of the frozen1310 blind puzzle pipeline.

The blind side sees ciphertext and its frozen background only. Planted text
is consulted after the repair output has been hashed. No Eye key is fitted.
"""
from ce1312_generator import *
from ce1312_model import Instance
import base64
from pysat.card import CardEnc
from pysat.solvers import Minisat22

def sha(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def labels(groups):
    v=[0]*sum(L)
    for k,g in enumerate(groups):
        for b,t in g:v[OFF[b]+t]=k
    return v

def from_labels(v):
    out=collections.defaultdict(list)
    for c,k in zip(CELLS,v):out[k].append(list(c))
    return sorted(out.values(),key=lambda g:g[0])

def meet(a,b):
    ids={};return [ids.setdefault((x,y),len(ids)) for x,y in zip(a,b)]

def edges_of(groups):
    return [[g[0],c] for g in groups for c in g[1:]]

def allpairs(groups):
    return {tuple(sorted((OFF[a[0]]+a[1],OFF[b[0]]+b[1]))) for g in groups for a,b in itertools.combinations(g,2)}

def build(ws,base,edits):
    holes=set(map(tuple,edits));edges=list(base)
    for w in ws:
        for k in range(w['n']):
            a=[w['i'],w['s']+k];b=[w['j'],w['t']+k]
            if tuple(a) not in holes and tuple(b) not in holes:edges.append([a,b])
    return partition(L,edges)

def summary(groups):
    return dict(free_classes=len(groups),nonsingleton_classes=sum(len(g)>1 for g in groups),
                nonsingleton_positions=sum(len(g) for g in groups if len(g)>1),
                tied_pairs=sum(len(g)*(len(g)-1)//2 for g in groups),independent_ties=sum(L)-len(groups))

def check_core(ct,groups):
    ci=labels(groups);by_prefix=collections.defaultdict(list);forbidden=set()
    for i,j,d in PAIRS:forbidden.add(tuple(sorted((OFF[i]+d,OFF[j]+d))))
    for b,row in enumerate(ct):
        pref=[]
        for t,g in enumerate(row):
            by_prefix[tuple(pref)].append((OFF[b]+t,g));pref.append(ci[OFF[b]+t])
    for values in by_prefix.values():
        for (a,g),(b,h) in itertools.combinations(values,2):
            if g!=h:forbidden.add(tuple(sorted((a,b))))
    bad=[p for p in forbidden if ci[p[0]]==ci[p[1]]]
    chart=independent(ct,[],edges_of(groups))
    assert not bad and chart['survives'],('CORE_CONTRADICTION',bad,chart)
    return dict(shared_state_disequalities=len(forbidden),disequality_conflicts=0,exact_chart=chart)


def blind(ct,plant_id,cap=120,enumerate_cap=5000,return_fit=False):
    found=discover(ct);ws=[dict(w,id=k) for k,w in enumerate(found)]
    base=geometry()['S3']['fixed_background'];inst=Instance(ct,ws,base)
    assert len(inst.atoms)<=4096,'NATIVE_SUPPORT_CAPACITY'
    fitted=inst.solve(cap=cap,enumerate_cap=enumerate_cap,verify_each=False)
    if fitted['minimum'] is None:
        return dict(status='UNRESOLVED_MINIMUM',lower=fitted['lower'],seconds=fitted['seconds'],windows=len(ws)),None,ws
    opts=fitted['optimal_sets'];core=None;best=None;best_order=None;counts=[]
    # Build each branch independently. Intersection refines labels; no union
    # of punctures or different branch equalities is ever asserted.
    for edits in opts:
        groups=build(ws,base,edits);v=labels(groups);core=v if core is None else meet(core,v)
        holes=set(map(tuple,edits));pairs=set();units=0
        for w in ws:
            for k in range(w['n']):
                a=(w['i'],w['s']+k);b=(w['j'],w['t']+k)
                if a not in holes and b not in holes:units+=1;pairs.add((a,b))
        order=(len(groups),-len(pairs),-units,edits)
        if best_order is None or order<best_order:best_order=order;best=groups;best_edits=edits
    random_edits=random.Random(1310030000000+plant_id).choice(opts)
    partitions=dict(a_selected=best,b_intersection=from_labels(core),c_random=build(ws,base,random_edits))
    output=dict(status='EXACT_MINIMUM',minimum=fitted['minimum'],lower=fitted['lower'],seconds=fitted['seconds'],windows=len(ws),
                alternatives=len(opts),enumeration=fitted['enumeration'],enumeration_capped=fitted['enumeration']!='COMPLETE',
                selected_edits=best_edits,random_edits=random_edits,blind_sha256=sha(partitions),
                alternatives_sha256=sha(opts),selected_native_check=inst.oracle(best_edits)['close'])
    assert output['selected_native_check']
    return (output,partitions,ws,fitted) if return_fit else (output,partitions,ws)

def score(groups,text,ws,features=False):
    pairs=allpairs(groups);wrong={(a,b) for a,b in pairs if text[CELLS[a][0]][CELLS[a][1]]!=text[CELLS[b][0]][CELLS[b][1]]}
    out=dict(**summary(groups),wrong_pairs=len(wrong),wrong_pair_fraction=len(wrong)/len(pairs) if pairs else 0.,zero_wrong=not wrong)
    if features:
        direct={}
        for w in ws:
            for k in range(w['n']):
                a,b=sorted((OFF[w['i']]+w['s']+k,OFF[w['j']]+w['t']+k));direct[a,b]=max(direct.get((a,b),0),w['n'])
        holes=geometry()['S3']['edit_cells'];bins=collections.defaultdict(lambda:[0,0])
        for a,b in pairs:
            distance=min([abs(CELLS[p][1]-t) for p in (a,b) for body,t in holes if body==CELLS[p][0]] or [10000])
            db='0' if distance==0 else '1-2' if distance<=2 else '3-7' if distance<=7 else '8+'
            length=direct.get((a,b),0);lb='transitive/background' if not length else '24-29' if length<30 else '30-39' if length<40 else '40+'
            for feature,value in [('distance',db),('body_pair',f'{CELLS[a][0]}:{CELLS[b][0]}'),('window_length',lb)]:
                bins[f'{feature}|{value}'][0]+=1;bins[f'{feature}|{value}'][1]+=(a,b) in wrong
        out['features']=dict(bins)
    return out
