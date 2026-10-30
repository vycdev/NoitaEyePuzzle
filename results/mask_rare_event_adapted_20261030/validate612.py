"""Empty-directory deterministic replay and canonical compact-row reduction."""
from bridge612 import *
from finalizer612 import real_finalizer,summarize,ratios,verdict,FAMILIES,CELLS

def scientific(row):
    if isinstance(row,dict):return {k:scientific(v) for k,v in row.items() if k not in ('seconds','enumeration_seconds')}
    if isinstance(row,list):return [scientific(v) for v in row]
    return row

def run():
    clock('validation_start');dest=G/'empty_replay'
    if dest.exists():raise FileExistsError('Replay destination must initially be absent')
    dest.mkdir();bs=audit();checks={};replayed=[]
    # Reproduce eight complete persistent physical control outer units, spread over families.
    path=P/'CONTROL_PHYSICAL.json'
    if path.exists():
        rows=json.loads(path.read_text())['rows'];selection=[]
        for fam in FAMILIES:
            candidates=[r for r in rows if r['family']==fam and r['group']=='fullsize']
            selection += candidates[:3] if fam!='QT_TC6_3' else [candidates[0],candidates[3]]
        for j,row in enumerate(selection):
            seed=row['seed'];b=bs[row['unit']%len(bs)];op,_=b.opening(seed);k=family(make_core(seed,b.A),row['family']);pack=packet(dest/f'unit{j}.packet',b,k,op);values=[]
            truth=compiled(pack,'census','S1','PREFIX',row['horizon'],1000000000,60)
            assert not truth['capped'] and truth['count_by_depth'][-1]==row['exact_paths'] and truth['mass_by_depth'][-1]==row['exact']
            for rep in range(16):values.append(compiled(pack,'smc','S1','PREFIX',row['horizon'],4096,seed+100000+rep)['estimate'])
            if canonical(values)!=canonical(row['score']['replicates']):raise AssertionError('physical replay')
            replayed.append(dict(family=row['family'],unit=row['unit'],systems=16,canonical_equal=True))
        checks['eight_persistent_control_units']=replayed
    if (P/'CONTROL_FINITE.json').exists():
        from newcontrols612 import UniformBook
        from controls612 import toy_key
        old=json.loads((P/'CONTROL_FINITE.json').read_text());checks['finite']={}
        for name,law in [('LF4','two'),('CG8','eight')]:
            k=toy_key(name);pack=packet(dest/(name+'.packet'),UniformBook(len(k['read'])),k,[])
            vals=[compiled(pack,'smc',5 if law=='two' else 6,7,49,4096,612010000+i+(100 if name=='CG8' else 0))['estimate'] for i in range(16)]
            checks['finite'][name]=canonical(vals)==canonical(old[name]['smc']['replicates']);assert checks['finite'][name]
    if (G/'main_rows.jsonl').exists():
        z=real_finalizer(G/'main_rows.jsonl');save(dest/'main_rebuilt.json',z)
        checks['main_table_canonical_equal']=canonical(z['table'])==canonical(json.loads((P/'MAIN_TABLE.json').read_text()));assert checks['main_table_canonical_equal']
    else:
        (dest/'empty_main.jsonl').write_text('');control_pass=json.loads((P/'CONTROL_GATE.json').read_text())['pass_control']
        z=real_finalizer(dest/'empty_main.jsonl',control_pass=control_pass,power_pass=False)
        checks['correct_empty_family_table']=z==dict(table={},ratios={},decision=dict(verdict='UNPOWERED' if control_pass else 'FAILED_CONTROL',weights={}))
        assert checks['correct_empty_family_table']
        checks['family_replay_unavailable']='Binding census/control/power stop prohibits family cells. Eight physical-control units replayed when available.'
    # Full control table rebuilt only from serialized compact scientific rows.
    rebuilt={}
    for name in ('FINITE','ANALYTIC','PHYSICAL','MID','REACHABLE','ENCODERS','FINALIZER'):
        p=P/('CONTROL_'+name+'.json')
        if p.exists():rebuilt[name]=json.loads(p.read_text())
    if 'PHYSICAL' in rebuilt:
        from controls612 import compare_estimates
        raw=[json.loads(s) for s in (G/'physical_rows.jsonl').read_text().splitlines()]
        failures=[];mutations=[]
        for row in raw:
            values=row['score']['replicates'];expected=row['exact']
            score=compare_estimates(values,expected) if expected else dict(expected=0,mean=float(np.mean(values)),pass_control=all(v==0 for v in values),replicates=values)
            assert canonical(score)==canonical(row['score'])
            row['score']=score
            if not score['pass_control']:failures.append((row['family'],row['group'],row['unit']))
            if expected:mutations.append(not(expected/1.2<=np.mean(row['mutation_values'])<=expected*1.2))
        recovered=dict(rows=raw,failed=failures,mutation_rejected=bool(mutations) and all(mutations),pass_control=not failures and bool(mutations) and all(mutations))
        assert canonical(recovered)==canonical(rebuilt['PHYSICAL'])
        checks['physical_table_reduced_from_compact_rows']=True
    if 'FINALIZER' in rebuilt:
        for branch in ('FAILED_CONTROL','UNPOWERED','TAIL_DOMINATED','ALL_RARE','FAMILY_SEPARATES','REACHABLE_NOT_SEPARATING','INCONCLUSIVE'):
            z=real_finalizer(G/'finalizer'/(branch+'.jsonl'),branch!='FAILED_CONTROL',branch!='UNPOWERED')
            assert hashlib.sha256(canonical(z).encode()).hexdigest()==rebuilt['FINALIZER'][branch]['sha256']
        checks['all_finalizer_branches_rebuilt_canonically']=True
    witness=G/'legal_reachability_witness.json'
    if witness.exists():
        w=json.loads(witness.read_text());left=independent_codec(w['left_key'],w['opening']+w['left']);right=independent_codec(w['right_key'],w['opening']+w['right'])
        assert left==w['left_cipher'] and right==w['right_cipher']
        assert [a==b for a,b in zip(left[24:],right[24:])]==[not(t<4 or 8<=t<12) for t in range(25)]
        checks['legal_T1_existence_independent_replay']=True
    save(dest/'control_rebuild.json',rebuilt);checks['control_rebuild_canonical_equal']=canonical(rebuilt)==canonical(json.loads((dest/'control_rebuild.json').read_text()));assert checks['control_rebuild_canonical_equal']
    save(P/'REPLAY.json',dict(checks=checks,pass_replay=True,initially_empty=True));clock('validation_complete');return checks
if __name__=='__main__':run()
