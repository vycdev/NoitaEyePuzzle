"""Complete minimal-conflict census and exact minimum flag releases."""
from oc1251_closure import *
from pysat.solvers import Minisat22
from oc1251_native import Native
from ortools.sat.python import cp_model

class Oracle:
    def __init__(self,ct,ws,base):self.ct=ct;self.ws={w['id']:w for w in ws};self.base=base;self.cache={};self.calls=0;self.native=Native(ct,base)
    def __call__(self,ids):
        k=frozenset(ids)
        if k not in self.cache:
            self.cache[k]=self.native([self.ws[i]for i in sorted(k)]);self.calls+=1
        return self.cache[k]

def enumerate_conflicts(ct,ws,base,tag):
    ids=sorted(w['id']for w in ws);v={i:k+1 for k,i in enumerate(ids)};o=Oracle(ct,ws,base)
    assert o([]),'BACKGROUND_ITSELF_CONTRADICTORY'
    mus=[];mss=[];trace=[];beg=time.monotonic()
    with Minisat22()as sat:
        # Ensure every flag has a solver variable without constraining it.
        for i in ids:sat.add_clause([v[i],-v[i]])
        while sat.solve():
            chosen={i for i in ids if v[i]in sat.get_model()}
            if o(chosen):
                for i in ids:
                    if i not in chosen and o(chosen|{i}):chosen.add(i)
                mss.append(sorted(chosen));sat.add_clause([v[i]for i in ids if i not in chosen]);kind='MSS'
            else:
                for i in sorted(chosen):
                    if not o(chosen-{i}):chosen.remove(i)
                mus.append(sorted(chosen));sat.add_clause([-v[i]for i in chosen]);kind='MUS'
            trace.append(dict(kind=kind,flags=sorted(chosen),calls=o.calls,seconds=time.monotonic()-beg))
            if len(trace)%100==0:print('census',tag,'MUS',len(mus),'MSS',len(mss),'calls',o.calls,'s',round(time.monotonic()-beg,1),flush=True)
            if len(trace)%100==0:
                write(G/f'census_{tag}_checkpoint.json',dict(mus=mus,mss=mss,trace=trace));clock('stage3_census_checkpoint',selection=tag,MUS=len(mus),MSS=len(mss))
    # Exhausted maximal surviving sets already list every optimum complement.
    # A separate exact single-worker CP-SAT hitting-set solve checks the bound.
    best=max(map(len,mss));k=len(ids)-best
    optimum=sorted([sorted(set(ids)-set(s))for s in mss if len(s)==best])
    model=cp_model.CpModel();release={i:model.new_bool_var(f'release{i}')for i in ids}
    for c in mus:model.add(sum(release[i]for i in c)>=1)
    model.minimize(sum(release.values()));cp=cp_model.CpSolver();cp.parameters.num_search_workers=1
    assert cp.solve(model)==cp_model.OPTIMAL
    assert round(cp.objective_value)==k
    assert all(o(set(ids)-set(r))for r in optimum)
    for c in mus:
        assert not o(c)and all(o(set(c)-{i})for i in c)
    write(G/f'census_{tag}_trace.json',dict(trace=trace,cache=[dict(flags=sorted(k),survives=v)for k,v in o.cache.items()]))
    return dict(selection=tag,flags=ids,minimal_conflicts=sorted(mus,key=lambda c:(len(c),c)),
        maximal_surviving_sets=sorted(mss),minimum_releases=optimum,minimum_release_count=k,
        oracle_calls=o.calls,enumeration_complete=True,seconds=time.monotonic()-beg,
        exact_method='MARCO monotone SAT blocking exhausts every subset; each MUS deletion checked. Complements of every largest maximal survivor list every optimum. Independent single-worker CP-SAT hitting set proves the same cardinality; every optimum is closure-rechecked.')

def localise(ct,ws,base,core):
    chosen=[w for w in ws if w['id']in core];cells=sorted({(w[b],w[t]+k)for w in chosen for b,t in [('i','s'),('j','t')]for k in range(w['n'])})
    native=Native(ct,base);feasible=[list(c)for c in cells if native(chosen,holes=[c])]
    return dict(core=core,one_physical_cell_relaxations=feasible,
        intervals=[dict(body=b,start=min(t for c,t in feasible if c==b),end=1+max(t for c,t in feasible if c==b))for b in sorted({c for c,t in feasible})],
        meaning='Necessary candidate locations if this minimal conflict is explained by exactly one physical source-letter edit. Holes cut all incident asserted equalities and split maps; survivors need not admit a full puzzle key. Empty means no one-cell explanation in these windows under the fixed background.')

def stage3():
    clock('stage3_before');assert read(R/'CORRECTNESS.json')['false_contradictions']==0
    assert (R/'PILOT.json').exists()and(R/'MATCHED_CONTROLS.json').exists()
    ct=eye();ws,sel=windows();bb=bases();all_results={}
    for tag in ('S3','D','U'):
        chosen=[w for w in ws if w['id']in sel[tag]]
        detail=closure(ct,chosen,bb[tag],detail=True);write(G/f'eye_{tag}_closure.json',detail)
        pairs=[]
        for a,b in itertools.combinations(chosen,2):
            if not Native(ct,bb[tag])([a,b]):pairs.append([a['id'],b['id']])
        result=enumerate_conflicts(ct,chosen,bb[tag],tag)
        result.update(direct_contradiction_records=len(detail['direct_conflicts']),colliding_rows=len(detail['row_conflicts']),
            pairwise_conflicts=pairs,individual=[dict(flag=w['id'],survives=closure(ct,[w],bb[tag])['survives'])for w in chosen],
            closure_receipt=pin(G/f'eye_{tag}_closure.json',False))
        # Full compact per-MUS witnesses and exact one-cell relaxation domains.
        loc=[]
        for c in result['minimal_conflicts']:
            z=localise(ct,chosen,bb[tag],c);small=closure(ct,[w for w in chosen if w['id']in c],bb[tag],detail=True)
            z['first_witness']=small['row_conflicts'][0];z['direct_witness']=small['direct_conflicts'][:1]
            used={edge['run']for edge in z['first_witness']['witness']}|{a['run']for a in z['direct_witness']}
            z['witness_runs']={str(k):small['runs'][k]for k in used if k>=0};loc.append(z)
        result['localisation']=loc
        dump(f'CENSUS_{tag}',result);all_results[tag]=result
        clock('stage3_selection_complete',selection=tag,conflicts=len(result['minimal_conflicts']),minimum_release_count=result['minimum_release_count'])
    dump('EYE_CENSUS',dict(selections=all_results,discovery_equals_D=True,
        counting='A contradiction is an inclusion-minimal set of literal-copy flags under fixed opening/mask background, not each repeated glyph witness or colliding row. Direct records and colliding rows are dependent certificates.',
        no_key_fit=True,no_decoder=True))
    clock('stage3_complete')

def triangle():
    clock('stage3_core10_check_before');ct=eye();ws,sel=windows();base=bases()['S3'];chosen=ws[:18];prices=[]
    for flag in (8,10,14):
        w=ws[flag];d=source_partition([z for z in chosen if z['id']!=flag],base)
        lost=[k for k in range(w['n'])if d.find(OFF[w['i']]+w['s']+k)!=d.find(OFF[w['j']]+w['t']+k)]
        prices.append(dict(flag=flag,whole_lost_offsets=lost,core_lost_offsets=[k for k in lost if 4<=k<w['n']-4]))
    assert [r['flag']for r in prices if r['core_lost_offsets']]==[10]
    core=[dict(w,s=w['s']+4,t=w['t']+4,n=w['n']-8)for w in chosen if w['id']in (8,10,14)]
    assert not Native(ct,[])(core)
    assert all(Native(ct,[])([w for w in core if w['id']!=drop])for drop in (8,10,14))
    dump('CORE10_CHECK',dict(prices=prices,triangle_without_any_one_survives=True,
        interpretation='Among the three isolated strict cores each edge release removes that triangle. Under all other17 S3 full-copy/opening/mask premises, cores8/14 are already implied, so only10 independently relaxes its retained core. The full census has additional obligations; this is not a full-contract single-release certificate.'))
    clock('stage3_core10_check_complete')

if __name__=='__main__':globals()[sys.argv[1]]()
