import sys;print('811_CHILD_ENTRY',flush=True);import faulthandler;faulthandler.enable()
import datetime,hashlib,json,signal
from pathlib import Path
signal.alarm(0);signal.setitimer(signal.ITIMER_REAL,0)
D=Path(__file__).resolve().parent
def save(name,x):(D/name).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
cases=json.loads((D/'generated/main/CATALOG.json').read_text())
by={c['id']:c for c in cases}
rl=by['S1-22-0-RL'];pc=by['S1-22-0-PC'];p=by['S2-0-P'];er=by['S2-0-ER']
def run(c,w,start=0):
    y=[];path=[start]
    for a in w:
        out,start=c['table'][start][a];y.append(out);path.append(start)
    return dict(word=w,outputs=y,states=path)
def structure():
    comparisons=[]
    for c in cases:
        if c['model'] not in ('RL','P'):continue
        other=by[c['id'].rsplit('-',1)[0]+('-PC' if c['model']=='RL' else '-ER')]
        for k,(a,b) in enumerate(zip(c['packets'],other['packets'])):
            assert a['source']==b['source'] and a['opening']==b['opening'] and a['block']==b['block']
            lo,hi=a['block'];x=a['trace']['outputs'][lo:hi];y=b['trace']['outputs'][lo:hi]
            for i in range(len(x)):
                for j in range(len(x)):assert (x[i]==x[j])==(y[i]==y[j])
            o,oe=a['opening'];assert a['trace']['outputs'][o:oe]==b['trace']['outputs'][o:oe]
            comparisons.append(dict(case=c['id'],reference=other['id'],packet=k,source=a['source'],block=a['block'],arm_labels=x,reference_labels=y,opening_equal=True,equality_pattern_preserved=True))
    return comparisons
protected=structure();assert len(protected)==48
save('MATCHED_STRUCTURE.json',dict(status='PASS',cross_arm_comparisons=48,source_packets_encoded=96,comparisons=protected,conditioned_output_counts=False,renaming_only_null=False,preservation='S1 one run/letter of length2 within disjoint pools; S2 exact alternating word under T1*T0=identity and h0 at permitted edges.'))
h1=run(rl,[0,0]);h2=run(rl,[1,0]);s=h1['states'][-1];t=h2['states'][-1]
assert rl['partition'][s]!=rl['partition'][t]
merge_s=run(rl,[1],s);merge_t=run(rl,[1],t);assert merge_s['states'][-1]==merge_t['states'][-1]
u=run(p,[0,0]);v=run(p,[0,2]);i=u['states'][-1];j=v['states'][-1]
assert (i,j)==(0,2) and p['restricted_separators'][i][j] is None and p['separators'][i][j]==[0,0]
save('WITNESSES.json',dict(s1=dict(sizes=[2,2],labels=rl['labels'],states=rl['states'],table=rl['table'],partition=rl['partition'],histories=[h1,h2],distinguishing_probe=rl['separators'][s][t],merging_input=[1],merged_traces=[merge_s,merge_t],pc_states=pc['states'],pc_table=pc['table'],pc_partition=pc['partition'],smallest_domain_actually_checked='A2/N4, pool sizes2,2; not global minimality'),s2=dict(labels=p['labels'],states=p['states'],permutation_table=p['table'],erasing_table=er['table'],histories=[u,v],protected=[run(p,[0,1,0,1],i),run(p,[0,1,0,1],j)],probe=[run(p,[0,0],i),run(p,[0,0],j)],restricted_language='finite prefixes of (01)^infinity',restricted_equivalent=True,universal_equivalent=False,smallest_domain_actually_checked='A3/q3/phase2 with12 allocated labels; not global minimality')))
pins=[]
for sealname in ('FREEZE.json','CONTROLS_REVISION.json'):
    for pin in json.loads((D/sealname).read_text())['files']:
        b=(D/pin['path']).read_bytes();assert len(b)==pin['bytes'] and hashlib.sha256(b).hexdigest()==pin['sha256']
        pins.append(dict(path=pin['path'],unchanged=True))
assert hashlib.sha256((D/'boot754.py').read_bytes()).hexdigest()=='f2d7c83994c15543281d69e5360696205134c62d936f5522d860cc81da6c65d8'
save('PRESERVATION.json',dict(status='PASS',pins=pins,bootstrap_unchanged=True,eye_access=False,private_access=False,historical_science_modified=False))
rebuild=json.loads((D/'REBUILD.json').read_text())
runs=[json.loads(x) for x in (D/'RUNTIME.jsonl').read_text().splitlines()]
science=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),status='CONSTRUCTIVE_SCREEN_COMPLETE',screens_selected=2,screens_completed=2,ideas=12,scoped_new=8,extensions=4,cases=30,traces=22365,trace_symbols=sum(len(t['word']) for c in cases for t in c['traces']),packets=96,packet_symbols=sum(len(p['source']) for c in cases for p in c['packets']),ordered_pairs=1161,ordered_pair_edges=sum(len(c['states'])**2*len(c['table'][0]) for c in cases),isolated_faults=16,compound_integrity_faults=1,required_late_controls=0,prepilot_fixture_repairs=1,scope='Two finite constructive mechanisms/separations plus universally quantified quotient proof; not an Eye hypothesis validation or statistical study.',successful_marathon_cadence=True,supplied_key_roundtrips=True,protected_cross_arm_comparisons=48,empty_rebuild_files=rebuild['comparison'],empty_rebuild_bytes=sum(x['bytes'] for x in rebuild['comparison']),inclusive_supervised_cpu_before_finalizer_seconds=sum(x['inclusive_cpu_seconds'] for x in runs),own_handles_collected_before_finalizer=sum(len(x['attempts']) for x in runs),startup_stalls=sum(int(a['startup_stall']) for x in runs for a in x['attempts']),relaunches=sum(len(x['attempts'])-1 for x in runs),readable_eye_text=False,recovery_credit=False)
save('SCIENCE_FINAL.json',science)
print(json.dumps(science,sort_keys=True),flush=True)
