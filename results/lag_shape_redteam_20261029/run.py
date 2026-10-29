"""Task-owned serial analysis. All Eye reads are confined to stage3's one pass."""
import os
for _name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[_name] = '1'
import csv
import datetime as dt
import hashlib
import json
import math
from pathlib import Path
import sys
import time
import numpy as np
from scipy.stats import rankdata
import counter as C

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
L = '/Users/vycdev/code/NoitaEyePuzzle-lane'
INV = Path(L+'7/results/saved_family_d66_census_20261029/INVENTORY.json')
CENSUS = Path(L+'7/results/saved_family_d66_census_20261029/generated/scores.jsonl')
SOURCES = {
    'TB': L+'2/results/tc_late_onset_20261029/generated/confirm_packets.jsonl',
    'O': L+'4/results/marathon12_20261029/generated/confirm_packets.jsonl',
    'Hb': L+'9/results/static_bias_redteam_completion_20261029/generated/confirm_packets.jsonl',
    'TC': L+'13/results/two_class_sequenced_redteam_20261029/generated/confirm_packets.jsonl',
    'UR': L+'2/results/marathon10_20261029/generated/confirm_packets.jsonl',
    '141': str(ROOT/'results/tc_be3_redteam_20261029/generated/confirm_packets.jsonl')}
COHORTS = ('TB3', 'TB6', '141', 'O3', 'O1', 'UR', 'Hb', 'TC')
STAT_NAMES = ('F_early', 'F_late', 'log_rate_slope', 'R_early_over_R_flat')


def read(path):
    return json.loads(Path(path).read_text())


def save(name, obj):
    (OUT/name).write_text(json.dumps(obj, indent=2, sort_keys=True, allow_nan=False)+'\n')


def rows(path):
    with Path(path).open() as f:
        for line in f:
            yield json.loads(line)


def pin(path):
    p = Path(path)
    return dict(path=str(p), bytes=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest())


def clock(stage):
    start = read(OUT/'START.json')
    now = dt.datetime.now(dt.timezone.utc)
    used = max((now-dt.datetime.fromisoformat(start['start_utc'])).total_seconds(),
               time.monotonic()-start['monotonic_anchor'])
    record = dict(stage=stage, utc=now.isoformat(), charged_awake_seconds=used, remaining_seconds=10800-used)
    with (OUT/'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(record)+'\n')
    assert used < 10800, 'Hard time cap'
    print(json.dumps(record), flush=True)


def verify():
    p = read(OUT/'PROTOCOL.json')
    assert pin(OUT/'PROTOCOL.json')['sha256'] == (OUT/'PROTOCOL.sha256').read_text().strip()
    for item in p['code_pins']:
        assert pin(item['path']) == item, item['path']
    return p


def freeze():
    clock('before freeze and input authentication')
    inv = read(INV)
    needed = set(SOURCES.values()) | {L+'2/results/tc_late_onset_20261029/generated/confirm_scores.jsonl',
          L+'2/results/tc_lag_profile_20261029/generated/saved_shape_scores.jsonl'}
    pins = [x for x in inv['files'] if x['path'] in needed]
    independent = read(ROOT/'results/tc_be3_redteam_20261029/GENERATED_MANIFEST.json')
    pins += [x for x in independent['files'] if x['path'] in needed]
    census_manifest = read(INV.parent/'GENERATED_MANIFEST.json')['files'][0]
    pins += [dict(census_manifest, path=str(CENSUS))]
    assert set(x['path'] for x in pins) == needed | {str(CENSUS)}
    checked = []
    for x in pins:
        actual = pin(x['path'])
        assert actual['bytes'] == x['bytes'] and actual['sha256'] == x['sha256'], x['path']
        checked.append(actual)
    p = dict(task=155, frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
        start_utc=read(OUT/'START.json')['start_utc'], cap_seconds=10800,
        stage0='Spec-written independent counter; first16 file-order TB3 and O3; compare full five bins/opportunities, S2 and D66. TB3 also compare all64 lags. Any mismatch stops all subsequent stages. No historical counter import.',
        eligibility='Positive common prefix, real aligned positions after first mismatch d; exclude d; lags1..64; five bins1-4/5-8/9-16/17-32/33-64. No padding.',
        stage1=dict(cohorts=['TB3', 'TB6', '141'], filter='S2>=20; same eligible peers',
          template='For j, r_j=(C1/O1)/(sum(C2:C4)/sum(O2:O4)); weights=(O1*r_j,O2,O3,O4), normalized. D_j(k)=2*S2_j*KL(C_k/S2_k || q_j). Every peer uses template_j and scale_j; thus the own-return scale cancels in ranks. Zero template components give infinite deviance for positive peer counts.',
          rank='1 + number of OTHER eligible packets with D_j(k)<=D_j(j), numerical tie tolerance1e-10. Rank1 requires strictly unique minimum. p_self=count(rank1)/eligible_n.',
          reading='p_self>=.05 SELECTION-EXPLAINED; p_self<.01 EVIDENTIAL; otherwise UNCLEAR. Per cohort; pooled summary descriptive only.'),
        stage2=dict(chosen_with_knowledge_of_Eye=True, stats=list(STAT_NAMES),
          definitions=['C1/S2','C4/S2','opportunity-weighted OLS slope log((C_i+0.5)/O_i) against bin midpoints2.5,6.5,12.5,24.5; .5 on every bin, no opportunity smoothing',
          '[(C1/O1)/(sum(C2:C4)/sum(O2:O4))] / [(C4/O4)/(sum(C2:C3)/sum(O2:O3))]; unsmoothed, positive/zero=+inf, undefined0/0 omitted and reported'],
          pilot='First32 TB3 and32 O3 in file order, 99999 label permutations, two-sided absolute centered pooled rank sum, tie-inclusive, add-one p. Fixed numpy PCG64 seed15520261029. At least one p<.01, else stop TOO WEAK; retain every statistic on pass. Pilot reused in saved main; no fresh validation claim.',
          cohorts=list(COHORTS), modes=['all', 'S2_40_100'],
          rank='inclusive lower add-one(1+#<=Eye)/(n+1), upper add-one similarly; p_two=min(1,2*min(tails)); invalid values excluded and reported.',
          correction='One Holm family of4 statistics*8 cohorts*2 modes=64, undefined p=1. Outside corrected central98 iff Holm p<=.02. OBSTRUCTION CONFIRMED only if TB3 and TB6 each outside on at least2 stats in same mode.',
          resolution='At n256 minimum two-sided add-one p=2/257; Holm64 cannot reject even the smallest p at .02. Do not extrapolate tails.'),
        stage3=dict(eye_path='data/derived/messages.json', access='Read ONCE after stage0 and binding pilot pass. values[1:] in engine order E1,W1,E2,W2,E3,W3,E4,W4,E5. Save pair count/opportunity tables only, no labels. Guard marker created before read; later analyses use table.',
          deletions='all36 single-pair deletions and9 single-message deletions; exactly corresponding synthetic pairs removed. Both all and recomputed S2[40,100]. D66 keeps14/31 and66 fixed.',
          pair_carried='Any single-pair deletion puts Eye inside TB3 central95 on EVERY Stage2 statistic, using two-sided inclusive add-one p>=.05, unconditioned. Undefined cannot qualify. Scanned deletions descriptive, no independent p claim.',
          run='E1/W1 fixed start at position36 zero-based c1 bodies, lags12..24 relative first mismatch24,13positions. Direct saved TB3 frequency of ciphertext equality throughout. Also count shared-plaintext and reader-outside-support throughout via physical relative decks; verify equivalence at each shared letter. This joint run is NOT product of first moments. Report shared-source subset and all-packet denominators; no Eye key inference.'),
        verdict_precedence='Stage0 mismatch STOP discrepancy; pilot failure TOO WEAK; otherwise PAIR-CARRIED if criterion met; otherwise corrected OBSTRUCTION CONFIRMED if met; otherwise SELECTION-EXPLAINED if every stage1 cohort p_self>=.05; otherwise UNCLEAR. Component verdicts always shown.',
        inputs=checked, code_pins=[pin(OUT/'counter.py'), pin(OUT/'run.py')],
        ownership=['results/lag_shape_redteam_20261029/', 'notes/LAG_SHAPE_REDTEAM_20261029.md', 'notes/pending/step155_IDEAS_ROWS.md'],
        resource='One serial process, numerical pools1. All writes repository-local. No generation, cipher mechanism search, decode or fitted key.',
        access_note='Initial filename-only data inventory included raw/generated filenames; no contents opened from those paths. All subsequent input reads exact allowlisted paths. Historical counter source was consulted but no code imported or copied.')
    save('PROTOCOL.json', p)
    (OUT/'PROTOCOL.sha256').write_text(pin(OUT/'PROTOCOL.json')['sha256']+'\n')
    clock('freeze checkpoint')


def cohort(q, src):
    if src == 'TB': return q['id'] if q['id'] in ('TB3','TB6') else None
    if src == 'O': return q['id'] if q['id'] in ('O3','O1') else None
    if src == 'Hb': return 'Hb' if q['w'] == 1.6 else None
    if src == 'TC': return 'TC' if q['level'] == 3 else None
    if src == 'UR': return 'UR' if q['id'] == 'UR' else None
    return '141'


def stage0():
    verify(); clock('stage0 before independent counter gate')
    fixtures = C.fixtures()
    refs = {(q['cohort'],q['trial']): q for q in rows(CENSUS)}
    saved = {(q['id'],q['trial']): q for q in rows(L+'2/results/tc_lag_profile_20261029/generated/saved_shape_scores.jsonl')}
    checks=[]
    for src, name in [('TB','TB3'),('O','O3')]:
        k=0
        for q in rows(SOURCES[src]):
            if cohort(q,src) != name: continue
            pairs=C.count_packet(q['S']); c,o=C.pool(pairs); old=refs[name,q['trial']]
            assert c==old['counts'] and o==old['opportunities'], (name,q['trial'],'bins')
            assert sum(c[:4])==old['S2'], (name,q['trial'],'S2')
            difference=abs(C.deviance(c,o)-old['shape'])
            assert difference<1e-9, (name,q['trial'],'D66')
            if name=='TB3':
                old64=saved[name,q['trial']]
                assert [sum(p['lag_counts'][i] for p in pairs) for i in range(64)]==old64['lag_counts']
                assert [sum(p['lag_opportunities'][i] for p in pairs) for i in range(64)]==old64['opportunities']
            checks.append(dict(cohort=name,trial=q['trial'],counts=c,opportunities=o,S2=sum(c[:4]),D66=C.deviance(c,o),absolute_error=difference))
            k+=1
            if k==16:break
        assert k==16
    save('STAGE0.json',dict(status='PASS',fixtures=fixtures,packets=checks,full64_TB3='PASS',O3_reference='Authenticated step144 saved five-bin counts/opportunities/S2/D66; O3 original scores do not store64-lag arrays'))
    clock('stage0 checkpoint PASS')


def prepare():
    verify(); assert read(OUT/'STAGE0.json')['status']=='PASS'
    clock('before synthetic pair table preparation')
    groups={name:[] for name in COHORTS}
    target=OUT/'generated/synthetic_pairs.jsonl'
    with target.open('w') as f:
        for src,path in SOURCES.items():
            for q in rows(path):
                name=cohort(q,src)
                if name is None:continue
                pairs=C.count_packet(q['S']);c,o=C.pool(pairs)
                z=dict(cohort=name,trial=q['trial'],language=q.get('language'),pairs=pairs,counts=c,opportunities=o,S2=sum(c[:4]))
                f.write(json.dumps(z,separators=(',',':'))+'\n');groups[name].append(z)
    assert all(len(x)==256 for x in groups.values()), {k:len(v) for k,v in groups.items()}
    save('SYNTHETIC_PREPARATION.json',dict(counts={k:len(v) for k,v in groups.items()},bulk=pin(target)))
    clock('synthetic pair tables checkpoint')


def groups():
    out={name:[] for name in COHORTS}
    for q in rows(OUT/'generated/synthetic_pairs.jsonl'):out[q['cohort']].append(q)
    return out


def stage1():
    verify(); clock('stage1 before self-template ranks')
    out={}; details=[]
    for name in ('TB3','TB6','141'):
        original=groups()[name]; a=[q for q in original if q['S2']>=20]
        for j,q in enumerate(a):
            c,o=q['counts'],q['opportunities']
            ratio=(c[0]/o[0])/(sum(c[1:4])/sum(o[1:4]))
            selfscore=C.deviance(c,o,ratio,q['S2'])
            scores=[C.deviance(z['counts'],z['opportunities'],ratio,q['S2']) for z in a]
            ties=sum(abs(v-selfscore)<=1e-10 for k,v in enumerate(scores) if k!=j)
            rank=1+sum(v<=selfscore+1e-10 for k,v in enumerate(scores) if k!=j)
            details.append(dict(cohort=name,trial=q['trial'],S2=q['S2'],template_early_ratio=ratio,self_deviance=selfscore,rank=rank,n=len(a),ties=ties))
        ds=[z for z in details if z['cohort']==name];extreme=sum(z['rank']==1 for z in ds);p=extreme/len(a)
        out[name]=dict(n=len(a),dropped=len(original)-len(a),extreme_rank1=extreme,p_self=p,
                      reading='SELECTION-EXPLAINED' if p>=.05 else 'EVIDENTIAL' if p<.01 else 'UNCLEAR',ties=sum(z['ties']>0 for z in ds))
    save('STAGE1.json',out)
    write_csv('self_ranks.csv',details)
    clock('stage1 checkpoint')
    print(json.dumps(out),flush=True)


def write_csv(name, data):
    with (OUT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)


def pilot():
    verify(); clock('stage2 before binding power pilot')
    g=groups(); a=[C.stats(q['counts'],q['opportunities']) for q in g['TB3'][:32]]
    b=[C.stats(q['counts'],q['opportunities']) for q in g['O3'][:32]]
    results=[];rng=np.random.default_rng(15520261029)
    for i,name in enumerate(STAT_NAMES):
        left=[x[i] for x in a if x[i] is not None];right=[x[i] for x in b if x[i] is not None]
        ranks=rankdata(left+right);n=len(left);m=len(right);center=n*(n+m+1)/2
        obs=abs(sum(ranks[:n])-center);exceed=0
        for _ in range(99999):
            exceed+=abs(sum(rng.permutation(ranks)[:n])-center)>=obs-1e-10
        results.append(dict(statistic=name,n_TB3=n,n_O3=m,absolute_rank_deviation=obs,p=(1+int(exceed))/100000))
    passed=any(x['p']<.01 for x in results)
    save('PILOT.json',dict(status='PASS' if passed else 'TOO WEAK',tests=results,permutations=99999))
    clock('stage2 pilot checkpoint '+('PASS' if passed else 'TOO WEAK'))
    print(json.dumps(results),flush=True)


def rank(value, values):
    a=[x for x in values if x is not None]
    if value is None or not a:return dict(n=len(a),dropped=len(values)-len(a),lower_num=None,upper_num=None,den=len(a)+1,p_two=1.)
    lo=1+sum(x<=value for x in a);hi=1+sum(x>=value for x in a)
    return dict(n=len(a),dropped=len(values)-len(a),lower_num=lo,upper_num=hi,den=len(a)+1,p_two=min(1.,2*min(lo,hi)/(len(a)+1)))


def holm(table):
    order=sorted(range(len(table)),key=lambda i:table[i]['p_two']);acc=0.
    for k,i in enumerate(order):
        acc=max(acc,(len(table)-k)*table[i]['p_two']);table[i]['p_holm']=min(1.,acc)


def main_ranks():
    verify();assert read(OUT/'PILOT.json')['status']=='PASS';clock('stage2 before main ranks')
    g=groups();eye=C.stats([4,11,17,34,17],[144,144,288,576,1152]);table=[]
    for name,a in g.items():
        for mode in ('all','S2_40_100'):
            subset=[q for q in a if mode=='all' or 40<=q['S2']<=100]
            v=[C.stats(q['counts'],q['opportunities']) for q in subset]
            for k,s in enumerate(STAT_NAMES):table.append(dict(cohort=name,mode=mode,statistic=s,eye=eye[k],**rank(eye[k],[x[k] for x in v])))
    holm(table)
    confirmed=any(all(sum(z['p_holm']<=.02 for z in table if z['cohort']==name and z['mode']==mode)>=2 for name in ('TB3','TB6')) for mode in ('all','S2_40_100'))
    save('STAGE2.json',dict(status='OBSTRUCTION CONFIRMED' if confirmed else 'UNCLEAR',eye_statistics=dict(zip(STAT_NAMES,eye)),tests=table,holm_family_size=len(table)))
    write_csv('rank_tables.csv',table);clock('stage2 main checkpoint')


def eye_once():
    clock('stage3 before sole authorised published Eye read')
    marker=OUT/'generated/EYE_READ_ONCE.json'
    with marker.open('x') as f:f.write(json.dumps(dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),access='sole published input pass, no labels retained'))+'\n')
    # Sole read of this published file. No separate raw hash read.
    raw=(ROOT/'data/derived/messages.json').read_bytes(); data=json.loads(raw)['messages']
    names=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
    bodies=[data[n]['values'][1:] for n in names]
    assert [len(x) for x in bodies]==[98,102,117,101,136,123,118,119,113]
    pairtable=C.count_packet(bodies);c,o=C.pool(pairtable)
    assert c==[4,11,17,34,17] and o==[144,144,288,576,1152]
    q=pairtable[0]
    assert q['first_mismatch']==24 and q['S2']==18
    assert q['lag_counts'][11:24]==[1]*13
    save('EYE_PAIR_TABLE.json',dict(status='PASS',read_count=1,input_path='data/derived/messages.json',input_sha256=hashlib.sha256(raw).hexdigest(),counts=c,opportunities=o,pairs=pairtable,
        E1W1_run=dict(start_body_index=36,lags=[12,24],length=13,mask_prefix='24=,4!=,4=,4!=,13=')))
    compact=[{k:q[k] for k in ('pair','first_mismatch','S2')} | {f'C{i+1}':v for i,v in enumerate(q['counts'])} | {f'O{i+1}':v for i,v in enumerate(q['opportunities'])} for q in pairtable]
    write_csv('pair_table.csv',compact)


def deletions():
    verify();assert read(OUT/'PILOT.json')['status']=='PASS'
    if not (OUT/'EYE_PAIR_TABLE.json').exists():eye_once()
    clock('stage3 before deletion ranks')
    eye=read(OUT/'EYE_PAIR_TABLE.json');g=groups();table=[];profiles=[]
    cuts=[('drop_pair_'+p['pair'].replace('/','_'),[i]) for i,p in enumerate(eye['pairs'])]
    cuts += [('drop_message_'+name,[k for k,(i,j) in enumerate(C.PAIRS) if m in (i,j)]) for m,name in enumerate(C.NAMES)]
    for cut,remove in cuts:
        keep=[k for k in range(36) if k not in remove]
        c,o=C.pool([eye['pairs'][k] for k in keep]);v=C.stats(c,o)+[C.deviance(c,o)]
        profiles.append(dict(cut=cut,counts=c,opportunities=o,S2=sum(c[:4]),statistics=v))
        for name,a in g.items():
            values=[]
            for q in a:
                sc,so=C.pool([q['pairs'][k] for k in keep]);values.append((sum(sc[:4]),C.stats(sc,so)+[C.deviance(sc,so)]))
            for mode in ('all','S2_40_100'):
                subset=[x for s,x in values if mode=='all' or 40<=s<=100]
                for k,s in enumerate((*STAT_NAMES,'D66')):
                    table.append(dict(cut=cut,cohort=name,mode=mode,statistic=s,eye=v[k],**rank(v[k],[x[k] for x in subset])))
    # One correction over all deletion comparisons is also supplied, diagnostic.
    holm(table)
    carried=[]
    for cut,_ in cuts[:36]:
        tests=[z for z in table if z['cut']==cut and z['cohort']=='TB3' and z['mode']=='all' and z['statistic']!='D66']
        if all(z['lower_num'] is not None and z['p_two']>=.05 for z in tests):carried.append(cut)
    save('STAGE3.json',dict(status='PAIR-CARRIED' if carried else 'NOT PAIR-CARRIED',carrying_pairs=carried,profiles=profiles,comparisons=len(table),diagnostic_Holm_family=len(table)))
    write_csv('deletion_rank_tables.csv',table)
    clock('stage3 deletion checkpoint')


def saved_runs():
    verify();clock('stage3 before fixed E1W1 run direct count')
    result=[];identity=np.arange(83)
    for q in rows(SOURCES['TB']):
        if q['id']!='TB3':continue
        pt=q['pt'];key=q['key'];actions=np.array(key['actions']);readers=np.array(key['read'])
        decks=[np.array(key['deck']),np.array(key['deck'])];shared=[];avoid=[];equals=[];support=[]
        for t in range(49):
            a,b=pt[0][t],pt[1][t]
            if 36<=t<49:
                inv=np.argsort(decks[0]);delta=inv[decks[1]]
                same=a==b;eq=bool(decks[0][readers[a]]==decks[1][readers[b]])
                outside=bool(delta[readers[a]]==readers[a])
                if same:assert eq==outside
                shared.append(same);avoid.append(outside);equals.append(eq);support.append(int(sum(delta!=identity)))
                assert eq==(q['S'][0][t]==q['S'][1][t])
            decks=[decks[0][actions[a]],decks[1][actions[b]]]
        result.append(dict(trial=q['trial'],all13_equal=all(equals),all13_shared=all(shared),reader_avoids_support13=all(avoid),shared_positions=sum(shared),support_at_start=support[0]))
    assert len(result)==256
    nshared=sum(z['all13_shared'] for z in result);both=sum(z['all13_shared'] and z['all13_equal'] for z in result)
    total=sum(z['all13_equal'] for z in result)
    save('RUN13.json',dict(n=256,fixed_window=[36,48],all13_equal=total,direct_probability=total/256,
        fully_shared_backgrounds=nshared,shared_and_equal=both,shared_conditional_probability=both/nshared if nshared else None,
        interpretation='Direct frequency on the256 saved TB3 key/source pairs at one frozen location. Shared-reader support identity checked physically at every shared token; future differing tokens require the two-reader condition. Not iid p^13, not an Eye-key probability or exact population probability.',packets=result))
    clock('stage3 run13 checkpoint')


if __name__=='__main__':
    commands={'freeze':freeze,'stage0':stage0,'prepare':prepare,'stage1':stage1,'pilot':pilot,'stage2':main_ranks,'stage3':deletions,'runs':saved_runs}
    try:commands[sys.argv[1]]()
    except Exception as e:
        with (OUT/'FAILURES.jsonl').open('a') as f:f.write(json.dumps(dict(command=sys.argv[1],utc=dt.datetime.now(dt.timezone.utc).isoformat(),error=repr(e)))+'\n')
        raise
