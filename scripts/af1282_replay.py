"""Replay certificates and lower/upper bounds from ciphertext-only packets."""
from af1282_maximum import *
from af1282_refine import merge_rows
def check_word(maps,c):
    gs=[]
    for ar in maps:
        f=dict(ar);gs.extend([f,{y:x for x,y in ar}])
    action=[]
    for x in range(83):
        y=x
        for k in c['word']:
            y=gs[k].get(y)
            if y is None:break
        if y is not None:action.append([x,y])
    assert action==c['action'];assert sum(x==y for x,y in action)>=2 and any(x!=y for x,y in action)
def replay_max(maps,z,groups=None):
    groups=groups or [[i] for i in range(len(maps))]
    verify([maps[i] for j in z['selected'] for i in groups[j]],z['phi'])
    assert len(z['selected'])==z['lower']<=z['upper']<=z['total']
    for cut in z['cuts']:
        proof=cut['proof']
        if proof['kind']=='word':check_word(maps,proof['certificate'])
        elif proof['kind']=='cheap':
            ids=proof['map_core'];assert cheap([maps[i] for i in ids]) is not None
        elif proof['kind']=='equivalent_merge_exhaustion':
            ids=[i for j in proof['selected'] for i in groups[j]];merged=merge_rows([maps[i] for i in ids]);assert merged['status']==proof['merge']['status']
            if merged['status']=='REDUCED':
                assert json.dumps(merged,sort_keys=True)==json.dumps(proof['merge'],sort_keys=True)
                assert proof['decision']['status']=='UNSAT'
            else:assert merged['core']==proof['merge']['core']
        else:assert proof['kind']=='exact_exhaustion'
    # An independent pseudo-Boolean feasibility replay proves the cut upper.
    # The exact affine solver supplies any non-word exhaustion cuts.
    model=cp_model.CpModel();v=[model.new_bool_var(f'r{i}') for i in range(len(groups))]
    for cut in z['cuts']:model.add(sum(v[i] for i in cut['groups'])<=len(cut['groups'])-1)
    model.add(sum(v)>=z['upper']+1);s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=3
    assert s.solve(model)==cp_model.INFEASIBLE
    return dict(lower=z['lower'],upper=z['upper'],cuts=len(z['cuts']),arrows_verified=sum(len(maps[i]) for j in z['selected'] for i in groups[j]))
def run():
    clock('replay_before');p=read(R/'PROTOCOL.json')
    for item in p['code_pins']:assert pin(ROOT/item['path'])==item
    rows=[]
    for row in read(R/'PILOT_REFINED_ROWS.json')['rows']:
        packet=read(ROOT/row['packet']['path']);z=read(ROOT/row['maximum']['path']);assert pin(ROOT/row['packet']['path'])==row['packet'];assert pin(ROOT/row['maximum']['path'])==row['maximum']
        maps=[w['arrows'] for w in maps_from(packet['ciphertext'],packet['detected_windows'])]
        rows.append(dict(language=row['language'],law=row['law'],index=row['index'],**replay_max(maps,z)))
    eyes=[]
    for br in read(R/'STAGE3.json')['branches']:
        tag=br['branch'];packet=read(G/f'eye_{tag}.json');maps=[r['arrows'] for r in packet['runs']];core=br['strict']['certificate']['core'];assert cheap([maps[i] for i in core])
        for witness in br['minimality']:verify([maps[i] for i in witness['remaining']],witness['phi'])
        byrun=read(G/f'eye_{tag}_maximum_runs.json');bywindow=read(G/f'eye_{tag}_maximum_windows.json');parents=br['window_order'];groups=[[i for i,w in enumerate(packet['runs']) if w['parent_window']==p] for p in parents]
        eyes.append(dict(branch=tag,by_run=replay_max(maps,byrun),by_window=replay_max(maps,bywindow,groups),minimal_core_replayed=True))
    dump('REPLAY',dict(passed=True,plants=len(rows),rows=rows,eyes=eyes,arrows_verified=sum(r['arrows_verified'] for r in rows),scope='All SAT lower witnesses, every cheap/word cut, objective upper infeasibility, frozen code pins, and Eye deletion-minimal map cores. Exhaustion cuts rely on the small-card-validated exact solver. No answer file is opened by replay.'))
    clock('replay_complete',plants=len(rows))
if __name__=='__main__':run()
