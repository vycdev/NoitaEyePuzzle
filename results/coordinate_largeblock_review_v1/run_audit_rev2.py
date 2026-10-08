"""Compile and run the frozen independent native tiny audit."""
from __future__ import annotations
import hashlib, importlib.util, json, os, pathlib, subprocess, sys

HERE=pathlib.Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SOURCE=HERE/'audit_checker_rev2.cpp'
MENU=json.loads((HERE/'frozen_menu.json').read_text(encoding='utf-8-sig'))
DESIGN=ROOT/MENU['reviewed_source_dir']
STARTED_PATH=HERE/'STARTED_REVISION_02.json'
INDEPENDENT_AXES=((0,1,2),(0,2,1),(1,0,2),(1,2,0),(2,0,1),(2,1,0))

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def verify_pins():
    started=json.loads(STARTED_PATH.read_text(encoding='utf-8-sig'))
    assert started['status']=='FROZEN_BEFORE_INDEPENDENT_AUDIT_RUNS'
    for rel,expected in started['pins'].items(): assert sha(ROOT/rel)==expected,rel

def main():
    verify_pins()
    tmp=HERE/'tmp'
    tmp.mkdir(exist_ok=True)
    exe=HERE/'audit_checker_rev2.exe'
    env=os.environ.copy(); env['TMP']=str(tmp.resolve()); env['TEMP']=str(tmp.resolve())
    compiler=MENU['compiler']
    compile_result=subprocess.run([compiler,'-std=c++20','-O2',str(SOURCE),'-o',str(exe)],
        cwd=HERE,env=env,capture_output=True,text=True)
    if compile_result.returncode: raise RuntimeError(compile_result.stderr)
    native=json.loads(subprocess.check_output([str(exe),'tiny'],cwd=HERE,env=env,text=True))

    controls=json.loads((DESIGN/'CONTROL_RESULTS.json').read_text(encoding='utf-8-sig'))
    assert len(native['widths'])==len(controls['tiny'])==3
    for row,control in zip(native['widths'],controls['tiny']):
        assert row['B']==control['width']
        assert row['brute_min']==control['brute_min_support']==control['dfs_min_support']
        assert row['brute_terminals']==row['dfs_terminals']==control['brute_terminals']==control['dfs_terminals']==31104
        assert row['covered_completions_at_cap125']==31104
        assert row['cap_min_covered']==31104 and row['cap_below_covered']==31104
        assert row['node_cap_status']=='CAPPED_UNKNOWN' and row['node_cap_covered']<31104
        assert row['tail_invariant']

    # Audit the Python producer's three decision modes on the same frozen tiny fixture.
    sys.path.insert(0,str(DESIGN))
    import bidirectional_coordinate_dfs as producer
    import run_controls as controls_module
    tiny=controls_module.tiny_bodies()
    producer_rows=[]
    for row in native['widths']:
        w=row['B']; optimum=row['brute_min']
        positive=producer.search(tiny,w,cap=optimum,node_cap=100000,time_cap=30)
        negative=producer.search(tiny,w,cap=optimum-1,node_cap=100000,time_cap=30)
        capped=producer.search(tiny,w,cap=optimum-1,node_cap=1,time_cap=30)
        assert positive['status']=='FULL_COORDINATE_WITNESS'
        assert len(positive['witness']['support'])==optimum
        assert negative['status']=='EXCLUDED_UNDER_CAP' and negative['exhaustive']
        assert capped['status']=='CAPPED_UNKNOWN' and not capped['exhaustive']
        producer_rows.append({
            'B':w,'at_min_status':positive['status'],'at_min_exhaustive_flag':positive['exhaustive'],
            'at_min_terminals_visited':positive['stats']['terminals'],
            'full_terminal_space':31104,'below_min_status':negative['status'],
            'below_min_exhaustive':negative['exhaustive'],'node_cap_status':capped['status'],
            'node_cap_exhaustive':capped['exhaustive']})

    # Exercise the reusable stdin interface and verify its reconstructed whole order.
    def digit_rows(bodies):
        lines=[f"{len(bodies)} 2 {native['widths'][0]['brute_min']} 1000000 30000"]
        for body in bodies:
            lines.append(str(len(body)))
            lines.extend(f"{t[0]} {t[1]} {t[2]}" for t in body)
        return '\n'.join(lines)+'\n'
    replay=json.loads(subprocess.check_output([str(exe)],input=digit_rows(tiny),cwd=HERE,env=env,text=True))
    assert replay['status']=='WITNESS_FOUND' and replay['complete'] is False
    assert sorted(replay['witness_order'])==list(range(len(tiny)))
    assert all(0<=a<6 for a in replay['witness_axes'])
    stream=[]
    for bi in replay['witness_order']:
        axis=INDEPENDENT_AXES[replay['witness_axes'][bi]]
        for token in tiny[bi]: stream.extend(token[j] for j in axis)
    decoded=[]
    for g in range(0,len(stream),6):
        if g+6>len(stream): break
        for j in range(2): decoded.append(25*stream[g+j]+5*stream[g+2+j]+stream[g+4+j])
    assert sorted(set(decoded))==sorted(set(replay['witness_support']))
    assert len(set(decoded))==native['widths'][0]['brute_min']
    report={
        'status':'PASS_WITH_WITNESS_FLAG_CAVEAT',
        'scope':'Synthetic-only independent audit; no actual input read or run.',
        'native_tiny':native,
        'python_producer_cap_modes':producer_rows,
        'native_stdin_witness_replay':{'status':replay['status'],'search_complete':replay['complete'],
            'reported_order':replay['witness_order'],'reported_axes_by_body':replay['witness_axes'],
            'replayed_support_size':len(set(decoded)),'reported_support_size':replay['witness_support_size']},
        'checks':{
            'scalar_brute_minimum_matches_control':True,
            'two_ended_dfs_matches_scalar_minimum':True,
            'all_order_axis_terminal_count_and_uniqueness':True,
            'pruned_subtrees_account_for_every_completion_at_cap_and_below':True,
            'node_cap_returns_unknown_with_partial_coverage':True,
            'incomplete_tail_is_ignored':True,
        },
        'limitations':[
            'Python producer search() returns exhaustive=true after an early FULL_COORDINATE_WITNESS even though it stops at the first witness; that flag means no resource cap was hit, not that the full search tree was traversed.',
            'The independent C++ checker recomputes current support from scratch at each node and counts covered completions, but this audit ran it only on tiny synthetic fixtures; it is not an actual-data certificate.',
            'The producer control positives at large widths all cap at the node budget, so synthetic positive round trips validate encoding/decoding but do not demonstrate search recovery at those sizes.',
        ]
    }
    (HERE/'AUDIT_RESULTS_REVISION_02.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':report['status'],'tiny':[(x['B'],x['brute_min']) for x in native['widths']],
      'producer_witness_exhaustive_flags':[x['at_min_exhaustive_flag'] for x in producer_rows]},sort_keys=True))

if __name__=='__main__': main()
