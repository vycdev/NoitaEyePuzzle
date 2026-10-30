"""Independent saved-packet audit after the binding estimator stop."""
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[key]='1'
import collections,datetime as dt,hashlib,json,math,subprocess
from pathlib import Path
import study489 as S
D=S.D;G=S.G;ROOT=S.ROOT
def invert(p):
    q=[None]*len(p)
    for i,j in enumerate(p):q[j]=i
    assert None not in q
    return q
def replay(q):
    k=q['key'];actions=[invert(p) for p in k['actions']];chars=0
    assert sorted(k['deck'])==list(range(83)) and len(set(k['read']))==len(k['read'])
    for a,U in enumerate(k['actions']):assert sorted(U)==list(range(83)) and all(U[x]!=k['read'][a] for x in k['read'])
    for p,c in zip(q['pt'],q['S']):
        # Two independently advanced physical representations: deck for emit,
        # label-to-site for inverse-decoding and reconstructed ciphertext.
        deck=k['deck'][:];position=invert(k['deck']);last=-1
        for a,v in zip(p,c):
            assert deck[k['read'][a]]==v and k['read'].index(position[v])==a and v!=last
            assert position.index(k['read'][a])==v
            deck=[deck[x] for x in k['actions'][a]]
            position=[actions[a][x] for x in position];last=v;chars+=1
    return chars
def independent_union(q,threshold):
    starts=[];n=0
    for p in q['pt']:starts.append(n);n+=len(p)
    endpoints=set();adj=collections.defaultdict(set);direct=set()
    for h in q['H']:
        if h['length']*h['strength']<threshold:continue
        for t in range(h['length']):
            a=(h['i'],h['start']+t);b=(h['j'],h['other_start']+t)
            endpoints.update((a,b));adj[a].add(b);adj[b].add(a);direct.add(tuple(sorted((a,b))))
    seen=set();sizes=[]
    for a in endpoints-seen:
        if a in seen:continue
        todo=[a];seen.add(a);size=0
        while todo:
            v=todo.pop();size+=1
            for w in adj[v]-seen:seen.add(w);todo.append(w)
        sizes.append(size)
    return dict(all=len(endpoints),post=sum(t>S.OPEN[i] for i,t in endpoints),direct_pairs=len(direct),closure_pairs=sum(k*(k-1)//2 for k in sizes),merges=sum(k-1 for k in sizes))
def audit():
    S.clock('closeout_audit_before');S.checkseal('CALIBRATION_FREEZE.json');S.checkseal('PILOT_FREEZE.json')
    assert (D/'detector.cjs').read_bytes()==(ROOT/'results/marathon28_game_dev_ciphers_20261030/detector.cjs').read_bytes()
    N=chars=0;maxima=[];pilot_summaries={};diagnostics=[];io=set()
    for name in ('calibration','pilot1','pilot2'):
        for f in S.read(D/(name+'_SEAL.json'))['files']:assert S.pin(ROOT/f['path'])==f
        io.update(S.read(G/name/'packets.jsonl.IO.json'))
        threshold=S.read(D/'CALIBRATION.json')['threshold'] if name!='pilot2' else S.read(D/'REPAIR_FREEZE.json')['threshold']
        saved={r['trial']:r for r in S.read(G/(name.upper()+'_rows.json'))} if name!='calibration' else {}
        for q in S.rows(G/name/'packets.jsonl'):
            N+=1;chars+=replay(q)
            if name=='calibration':
                words=collections.defaultdict(list)
                for i,p in enumerate(q['pt']):
                    for t in range(3,len(p)):words[tuple(p[t-3:t+1])].append((i,t))
                assert all(len(v)==1 or all(t<=S.OPEN[i] for i,t in v) for v in words.values())
                maxima.append(max(map(S.score,q['H']),default=0));continue
            row=saved[q['trial']];e=independent_union(q,threshold)
            assert all(e[k]==row[k] for k in e)
            mask=set()
            for ev in q['events']:
                assert q['pt'][ev['body']][ev['at']:ev['at']+ev['length']]==ev['tokens']
                cells={(ev['body'],t) for t in range(ev['at'],ev['at']+ev['length'])}
                assert not (mask&cells);mask.update(cells)
            assert len(mask)==q['planted_all']
            if row['all']>row['truth_all'] or row['post']>row['truth_post']:
                accepted=[h for h in q['H'] if S.score(h)>=threshold];aligned=true=0;true_endpoints=set();false_endpoints=set()
                for h in accepted:
                    for t in range(h['length']):
                        a,b=h['start']+t,h['other_start']+t;aligned+=1;ok=q['pt'][h['i']][a]==q['pt'][h['j']][b];true+=ok
                        dest=true_endpoints if ok else false_endpoints;dest.update(((h['i'],a),(h['j'],b)))
                diagnostics.append(dict(stage=name,trial=q['trial'],level=q['level'],bound=e['all'],comparator=row['truth_all'],accepted_spans=len(accepted),aligned_positions=aligned,true_aligned_positions=true,true_aligned_endpoints=len(true_endpoints),false_aligned_endpoints=len(false_endpoints),planted_endpoint_overlap=len(mask&true_endpoints),actual_repeat_ge4_coverage=q['actual_repeat']['all']))
        if name!='calibration':
            z=S.aggregate(list(saved.values()));old=S.read(D/(name.upper()+'.json'))
            assert all(z[k]==old[k] for k in z)
            assert S.verdict(z)==old['final_verdict'];pilot_summaries[name]=z
    cal=S.read(D/'CALIBRATION.json');assert len(maxima)==1999 and sorted(maxima)[1979]+1==cal['threshold']
    assert sum(x>=cal['threshold'] for x in maxima)==cal['calibration_exceedances']
    assert N==2079 and chars==2135133
    pins=[]
    for p in sorted(io):
        p=Path(p);assert p.is_relative_to(ROOT) and '/scratch/' not in str(p)
        assert not any(s in str(p) for s in ('w1_e2_coset_global_completion_20261030','eye_size_unicity_k0_wf11_20261030','/data/derived/messages.json'))
        pins.append(S.pin(p))
    S.dump(D/'ACTUAL_INPUT_PINS.json',dict(files=pins,Eye_reads=0,other_clone_writes=0))
    S.dump(D/'VALIDITY_DIAGNOSTICS.json',dict(existing_packet_only=True,rows=diagnostics,interpretation='Equality matches count synthetic truth only; numerical failure against planted-only dose can include genuinely repeated inherited material. This audit does not repair or replace the failed gate.'))
    # Node runs only after Python's physical calculations have finished.
    subprocess.run(['nice','-n','10','node','--single-threaded','--v8-pool-size=1',str(D/'audit489.cjs')],check=True,cwd=ROOT,timeout=S.clock('closeout_detector_audit_before')-180)
    S.dump(D/'AUDIT.json',dict(physical_packets=N,physical_characters=chars,independent_deck_and_inverse_scatter=True,repeat_erasure_audits=1999,pilot_union_BFS_audits=80,nonoverlap_plant_audits=80,calibration_rank_reproduced=True,serialized_pilot_aggregates_reproduced=True,detector=S.read(D/'DETECTOR_AUDIT.json'),code_seals_unchanged=True,doubles=0,Eye_reads=0,new_plants=0,helpers_remaining=0))
    final=S.read(D/'PILOT2.json')
    assert final['verdict']=='ESTIMATOR_INVALID'
    S.dump(D/'FINAL.json',dict(overlap='NEW_SCOPED',verdict=S.verdict(final),binding_stage='second pilot validity failure',pilot=final,Eye_R_all=None,Eye_R_post=None,natural_reference_percentiles=None,forced_pair_count=None,crib_bits=None,stages3_4='NOT_RUN: owner requires stop after second validity failure; no Eye read',readable_Eye_text=False,recovery_gate_credit=0))
    S.clock('closeout_audit_checkpoint')
if __name__=='__main__':audit()
