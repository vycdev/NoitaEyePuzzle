"""Solver-readable jointly rebuilt necessary-only copy contract."""
from ec1267_plants import *

def source_counts(ws,base,edits=()):
    holes=set(map(tuple,edits));u=Union(sum(L))
    for a,b in base:u.join(OFF[a[0]]+a[1],OFF[b[0]]+b[1])
    baseline=len({u.find(i) for i in range(sum(L))});edges=[];units=0
    for w in ws:
        for k in range(w['n']):
            a=(w['i'],w['s']+k);b=(w['j'],w['t']+k)
            if a not in holes and b not in holes:
                units+=1;edges.append((a,b));u.join(OFF[a[0]]+a[1],OFF[b[0]]+b[1])
    return dict(window_cell_equalities=units,distinct_asserted_pairs=len(set(edges)),independent_copy_equalities=baseline-len({u.find(i) for i in range(sum(L))}))
def run():
    clock('stage3_handoff_before');ws,contract=geometry();out={};summaries=[]
    for tag in ('S3','U'):
        fit=read(R/f'EYE_{tag}.json');ww=ws[:18 if tag=='S3' else 29];base=contract[tag]['background'];inst=Instance(eye(),ww,base)
        if not fit['optimal_sets']:continue
        full=source_counts(ww,base)
        backbone=[w for w in ww if w['id'] in contract[tag]['literal_compatible_backbone']];bc=source_counts(backbone,base)
        def order(e):
            counts=source_counts(ww,base,e)
            return (-counts['independent_copy_equalities'],-counts['distinct_asserted_pairs'],-counts['window_cell_equalities'],e)
        best=min(fit['optimal_sets'],key=order);counts=source_counts(ww,base,best)
        check=independent(inst.ct,ww,base,best,detail=True);native=inst.oracle(best)
        assert check['survives'] and native['close']
        keymap=lambda r:(r['i'],r['s'],r['j'],r['t'],r['n'],sorted(map(tuple,r['arrows'])))
        assert sorted(map(keymap,check['runs']))==sorted(map(keymap,native['maps'])),'INDEPENDENT_MAP_MISMATCH'
        runs=inst.explicit_runs(best);newruns=[]
        for k,r in enumerate(runs):
            parent=r['id'];v=dict(r,id=k,parent_window=parent,parent_offset=r['s']-next(w['s'] for w in ww if w['id']==parent))
            # Each explicit run is part of an implied run; carry all chart arrows
            # at the identical start state, rather than inventing its own map.
            matches=[m for m in native['maps'] if m['i']==r['i'] and m['j']==r['j'] and m['s']<=r['s'] and m['t']<=r['t'] and m['s']-m['t']==r['s']-r['t'] and r['s']+r['n']<=m['s']+m['n']]
            assert matches
            v['partial_map']=max(matches,key=lambda m:len(m['arrows']))['arrows'];newruns.append(v)
        equality_edges=sorted({((r['i'],r['s']+k),(r['j'],r['t']+k)) for r in runs for k in range(r['n'])})
        summary=dict(tag=tag,minimum=fit['minimum'],lower=fit['lower'],status=fit['status'],enumeration=fit['enumeration'],optimal_sets=len(fit['optimal_sets']),best_edits=best,full_counts=full,repaired_counts=counts,backbone_windows=len(backbone),backbone_counts=bc,explicit_runs=len(newruns),implied_runs=len(native['maps']),colliding_rows=0,best_rule='Maximize independent source-equality rank, then distinct asserted pairs, then window-cell equalities, then lexicographically first. Best among enumerated sets if capped.')
        summaries.append(summary)
        out[tag]=dict(meaning='Necessary-only source hypothesis. Neither recovered plaintext, authenticated repeats, a complete legal puzzle key nor commuting maps.',minimum_physical_edits=fit['minimum'],minimum_status=fit['status'],optimal_edit_sets=fit['optimal_sets'],enumeration_status=fit['enumeration'],enumeration_cap=5000,best_edit_cells=best,best_rule=summary['best_rule'],background=base,unproven_literal_windows=newruns,near_copy_candidates=[],literal_compatible_backbone=list(range(len(newruns))),joint_near_copy_enforcement_allowed=True,full_closure_runs=native['maps'],source_equalities=equality_edges,equalities_kept=counts,original_equality_counts=full,whole_window_backbone_counts=bc,background_policy=read(R/'PINS.json')['background_policy'],original_windows=ww)
    dump('REPAIRED_CONTRACT',dict(version='editcells1267-repaired-v1',coordinates=read(ROOT/'results/overlap_1251_20261110/REBUILT_CONTRACT.json')['coordinates'],map_law=read(ROOT/'results/overlap_1251_20261110/REBUILT_CONTRACT.json')['map_law'],solver_rule='Choose ONE source hypothesis. Assert its fixed background and repaired source_equalities, then rebuild all implied runs/chart closure jointly. Preserve every arrow and both injectivity directions; compose only at identical intermediate states. Never assert all alternative edit sets together. No commutation assumption.',selections=out))
    dump('HANDOFF',dict(rows=summaries));clock('stage3_handoff_complete',rows=summaries)
if __name__=='__main__':run()
