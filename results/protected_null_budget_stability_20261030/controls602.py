from common602 import *
import collections,copy,importlib.util,math,statistics
import reduce602 as R
from check_path602 import replay,check_fresh_traces
from tiny602 import cases,exact
def expected():
    a=rows(G/'archive/traces.jsonl')[0]
    original=rows(G/'archive/pairs.jsonl')[0]['original'];fixed=(24,24,24,5,9,5,20,20,20);must=set()
    for h in original['H']:
        for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):
            must.update(original['S'][i][t] for t in range(start,start+h['length']) if t<=fixed[i])
    ticks=dict(self=0,must=0,accepted=a['result']['null_receipt']['accepted'])
    for i in range(0,4096,2):
        v,w=a['trace'][i][1],a['trace'][i+1][1]
        if v==w:ticks['self']+=1
        elif v in must or w in must:ticks['must']+=1
    ticks['rejected']=2048-sum(ticks.values())
    x=dict(archive=dict(calls=5564,proposals=2048,S_hash=hashlib.sha256(json.dumps(a['result']['S'],separators=(',',':')).encode()).hexdigest(),receipt=a['result']['null_receipt']),
      tiny=dict(positive_weight_variation=dict(states=6,component_sizes=[6],M_values=[6,96],annotated_outputs=216,packets=108,TV='5/9'),
       disconnected_histograms=dict(states=2,component_sizes=[1,1],M_values=[1],annotated_outputs=2,packets=2,TV='0',global_TV='1/2',S2=1)),
      forced=dict(impossible=dict(error='block-null rejection cap',calls=[[2,0]]*3),positive_cap=dict(error='block-null rejection cap',calls=[[2,1]]),successful=dict(error=None,calls=[[2,0],[2,0],[3,1],[2,1]],S=[[0,1,0]]*3,attempts=[1,1,1])),
      invariants=dict(valid_violations=0,physical_mismatches=0,from_start_mismatches=0,independent_counter_mismatches=0,
       negative_names=['bijection','tick_count','duplicate_stream','histogram','opening_fork','no_doubles','broken_protection'],negative_rejected=7),
      verdicts=dict(stable='OBSERVABLES_STABLE',drift_positive='BUDGET_DRIFT',drift_negative='BUDGET_DRIFT',wide='UNRESOLVED',undefined='UNRESOLVED',control='FAILED_CONTROL',power='UNPOWERED',runtime='RUNTIME_STOP'),
      bootstrap=dict(constant_mean=[2.]*16,constant_intervals=[[2.,2.]]*16,undefined_status='UNDEFINED',paired_cluster_mean_zero=0.),
      real_output=dict(parents=2,originals=4,nulls=64,success_or_FAIL=64,streams_per_family_parent=4,horizons=[512,2048,8192,32768]))
    x['archive']['ticks']=ticks
    save(D/'EXPECTED_CONTROLS.json',x)
def reject(fn):
    try:fn()
    except (AssertionError,ValueError):return True
    return False
def run(tag='controls',reuse=None):
    clock('before_controls');e=load(D/'EXPECTED_CONTROLS.json');out={}
    # Every expectation above is on disk before the corresponding fixture.
    a=rows(G/'archive/traces.jsonl')[0];p=rows(G/'archive/pairs.jsonl')[0]
    assert a['identity']['trial']==p['original']['trial']
    q=replay(p['original'],a['trace']);receipt=e['archive']['receipt']
    assert q['calls']==e['archive']['calls'] and q['S']==a['result']['S']==p['null']['S']
    assert q['P']==receipt['P'] and q['attempts']==receipt['attempts'] and q['free_positions']==receipt['free_positions'] and q['ticks']['accepted']==receipt['accepted']
    assert q['ticks']==e['archive']['ticks']
    out['archive']=q|dict(S='retained in ignored archive; exact equality checked')
    out['tiny']=[]
    for c in cases():
        z=exact(c);ex=e['tiny'][c['name']]
        assert len(z['states'])==ex['states'] and z['component_sizes']==ex['component_sizes']
        assert sorted({v['M'] for v in z['states']})==ex['M_values']
        assert z['annotated_outputs']==ex['annotated_outputs'] and z['packets']==ex['packets'] and z['ideal_stationary_packet_TV_from_uniform']==ex['TV']
        if c['name']=='disconnected_histograms':
            assert z['disconnected_identity_global_TV']==ex['global_TV']
            assert R.lag(c['S'])['S2']==ex['S2'] and z['packet_S2_values']==[ex['S2']]
        out['tiny'].append(z)
    node('fixtures602.cjs',G/(tag+'_forced.json'));forced=load(G/(tag+'_forced.json'))
    for name,ex in e['forced'].items():
        got=forced[name];assert got['error']==ex['error'] and got['calls']==ex['calls'],name
        if not ex['error']:assert got['result']['S']==ex['S'] and got['result']['null_receipt']['attempts']==ex['attempts']
    out['forced']=forced
    # Whole-parent/paired bootstrap and actual verdict function rehearsals.
    import numpy as np
    m=np.tile(R.MARGINS,4);x=np.full((8,16),2.);ci=R.simultaneous(x,m,['en','fi']*4,602900001,2000)
    assert ci['mean']==e['bootstrap']['constant_mean'] and ci['intervals']==e['bootstrap']['constant_intervals']
    assert R.simultaneous(np.full((8,16),np.nan),m,['en','fi']*4,1)['status']==e['bootstrap']['undefined_status']
    # Cluster pairing remains visible: identical complete columns cancel exactly.
    raw=np.arange(8)[:,None]*np.ones((1,16));assert float((raw-raw).mean())==e['bootstrap']['paired_cluster_mean_zero']
    ci0=dict(status='DEFINED',intervals=[[-v/2,v/2] for v in m]);wide=dict(status='DEFINED',intervals=[[-2*v,2*v] for v in m])
    pos=copy.deepcopy(ci0);pos['intervals'][0]=[6.,8.];neg=copy.deepcopy(ci0);neg['intervals'][0]=[-8.,-6.]
    outcomes=dict(stable=R.verdict(ci0,m),drift_positive=R.verdict(pos,m),drift_negative=R.verdict(neg,m),wide=R.verdict(wide,m),undefined=R.verdict(dict(status='UNDEFINED'),m),control=R.verdict(ci0,m,control=False),power=R.verdict(ci0,m,power=False),runtime=R.verdict(ci0,m,runtime=False))
    assert outcomes==e['verdicts'];out['verdict_branches']=outcomes
    if reuse:
        import shutil
        (G/tag).mkdir(exist_ok=False)
        for name in ('jobs.json','originals.jsonl','nulls.jsonl','traces.jsonl'):shutil.copyfile(G/reuse/name,G/tag/name)
        originals=rows(G/tag/'originals.jsonl');nulls=rows(G/tag/'nulls.jsonl')
    else:originals,nulls=generate(G/tag,602900000,2)
    real=R.make_rows(originals,nulls)
    out['fresh_trace_consumer']=check_fresh_traces(originals,nulls,rows(G/tag/'traces.jsonl'))
    assert len(originals)==e['real_output']['originals'] and len(nulls)==e['real_output']['nulls']
    # Specification-written reducers crosschecked only against the named,
    # copied historical counter; that counter is never used for measurements.
    path=G/'deps/results/marathon31_delayed_commit_20261030/counters.py';spec=importlib.util.spec_from_file_location('reference_counter602',path);ref=importlib.util.module_from_spec(spec);spec.loader.exec_module(ref)
    counter_checks=0
    for p in originals+[dict(S=z['S'],H=z['H']) for z in nulls if z['S'] is not None]:
        own=R.score(p['S'],p['H']);lg=ref.lag_count(p['S']);gr=ref.structure_count(p['S'],p['H'])
        for name in ('S2','lag_counts','opportunities','E8','median_onset'):assert own[name]==lg[name],name
        for name in ('passages','extras','max_offsets','closures','noncommuting','triangle_agreements'):assert own[name]==gr[name],name
        assert own['triangle_conflicts']==gr['triangle_failures'] and own['joint6']==int(gr['joint'])
        for name in ('flatness','b','bc'):assert abs(own[name]-ref.scalar_count(p['S'],p['H'])[name])<1e-10
        counter_checks+=1
    p=originals[0];z=next(z for z in nulls if z['trial']==p['trial'] and z['family']==p['id'] and z['status']=='SUCCESS');negatives={}
    bad=copy.deepcopy(z);bad['P'][0]=bad['P'][1];negatives['bijection']=reject(lambda:R.validate_null(p,bad))
    bad=copy.deepcopy(z);bad['ticks']['self']+=1;negatives['tick_count']=reject(lambda:R.validate_null(p,bad))
    negatives['duplicate_stream']=reject(lambda:R.make_rows(originals,nulls+[nulls[0]]))
    bad=copy.deepcopy(z);bad['S'][0][-1]=(bad['S'][0][-1]+1)%83;negatives['histogram']=reject(lambda:R.validate_null(p,bad))
    bad=copy.deepcopy(z);bad['S'][0][0],bad['S'][0][-1]=bad['S'][0][-1],bad['S'][0][0];negatives['opening_fork']=reject(lambda:R.validate_null(p,bad))
    bad=copy.deepcopy(z)
    # Preserve the histogram while creating a known double.
    j=next(j for j in range(51,len(bad['S'][0])) if bad['S'][0][j]==bad['S'][0][49])
    bad['S'][0][50],bad['S'][0][j]=bad['S'][0][j],bad['S'][0][50]
    negatives['no_doubles']=reject(lambda:R.validate_null(p,bad))
    bad=copy.deepcopy(z)
    # Invert a noninvolutive P entry while preserving every output site: this
    # defeats a histogram-only consumer but must fail original-H protection.
    used={p['S'][i][t] for h in p['H'] for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])) for t in range(start,start+h['length'])}
    a=next(a for a in sorted(used));b=(a+1)%83;bad['P'][a],bad['P'][b]=bad['P'][b],bad['P'][a]
    negatives['broken_protection']=reject(lambda:R.validate_null(p,bad))
    assert all(negatives.values()) and len(negatives)==e['invariants']['negative_rejected'],negatives
    out.update(negative_controls=negatives,counter_checks=counter_checks,physical_characters=sum(R.physical(p) for p in originals),
      real_rows=len(real),real_successes=sum(z['status']=='SUCCESS' for z in nulls),real_failures=sum(z['status']=='FAIL' for z in nulls))
    save(G/tag/'rows.json',real)
    matrix,columns,m,langs,ts,den=R.contrast_matrix(real);summary=R.summaries(real);intervals=R.simultaneous(matrix,m,langs,602900004,2000)
    save(G/tag/'summary.json',summary);save(G/tag/'intervals.json',intervals)
    assert load(G/tag/'summary.json')==R.summaries(load(G/tag/'rows.json'))
    from study602 import analyze,table
    a=analyze(real,602900004);text=table(a);save(G/tag/'rehearsed_summary.json',a);(G/tag/'rehearsed_table.md').write_text(text)
    assert analyze(load(G/tag/'rows.json'),602900004)==load(G/tag/'rehearsed_summary.json')
    out['real_output_reduction_and_table_rebuilt']=True
    out.update(status='PASS',summary_rebuild=True,expected_pin=pin(D/'EXPECTED_CONTROLS.json'))
    save(D/'CONTROLS.json',out);clock('checkpoint_controls');return out
if __name__=='__main__':
    import sys
    if sys.argv[1]=='expected':expected()
    else:run(sys.argv[1] if len(sys.argv)>1 else 'controls',sys.argv[2] if len(sys.argv)>2 else None)
