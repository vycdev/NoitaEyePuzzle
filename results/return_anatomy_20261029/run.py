from common import *
from anatomy import position_classes,counts,bc,measure,hazard
import collections, importlib.util
import numpy as np
from scipy.stats import mannwhitneyu

def cohorts():
    """Exact named sources only. Each historical cohort remains separate."""
    result={};skips=[]
    plans=[(L2/'results/finite_m_card_s2_20261029','main_packets.jsonl',[(f'92_A_m{m}',dict(law=f'm{m}',arm='A')) for m in [8,16]]),
      (L2/'results/finite_m_refine_20261029','main_packets.jsonl',[(f'94_A_m{m}',dict(law=f'm{m}',arm='A')) for m in [12,16,20]])]
    plans += [(L2/'results/finite_m_redteam_20261029',f'main_m{m}.jsonl',[(f'98_A_m{m}',{})]) for m in [8,12,16,20]]
    plans += [(ROOT/'results/return_onset_20261029',f'screen_m{m}_L3_packets.jsonl',[(f'106_BE_m{m}_L3',{})]) for m in [8,12]]
    plans += [(L3/'results/c3_shape_replication_20261029','main_packets.jsonl',[('100_C3_16',dict(arm='C3-16'))]),
      (L2/'results/marathon10_20261029','screen_packets.jsonl',[(f'101_screen_{id}',dict(id=id))for id in ['UR','SR']]),
      (L2/'results/marathon10_20261029','confirm_packets.jsonl',[(f'101_confirm_{id}',dict(id=id))for id in ['UR','SR']]),
      (L3/'results/marathon9_20261029','main_packets.jsonl',[('97_CH8',dict(id='CH8'))]),
      (L2/'results/route_lock_followup_20261029','default_data_packets.jsonl',[('89_S01',dict(id='S01',arm='default'))]),
      (ROOT/'results/s2_full_rejection_20261029','reference_T_v2_A_packets.jsonl',[('90_T_v2_A',{})])]
    for folder,filename,groups in plans:
        try:rows=authenticated(folder,filename)
        except (FileNotFoundError,AssertionError) as e:skips.append(dict(path=str(folder/'generated'/filename),reason=str(e)));continue
        for name,where in groups:
            a=[q for q in rows if all(q.get(k)==v for k,v in where.items())]
            if not a:skips.append(dict(cohort=name,status='empty selection',where=where));continue
            result[name]=a[:256]
    save('INPUT_COHORTS.json',dict(cohorts={k:dict(n=len(a),trials=[q.get('trial') for q in a]) for k,a in result.items()},skipped=skips,selection='First256 in stored order per exact cohort; no outcome selection.'))
    return result

def check_saved(groups):
    clock('Stage0 before saved identity verification');checks=[]
    spec=importlib.util.spec_from_file_location('unchanged106',ROOT/'results/return_onset_20261029/onset.py');o=importlib.util.module_from_spec(spec);spec.loader.exec_module(o)
    profiles={(r['cohort'],r['trial']):r['profile'] for r in [json.loads(s)for s in read(ROOT/'results/return_onset_20261029/generated/fresh_profiles.jsonl').splitlines()]}
    for name in ['92_A_m8','98_A_m16']:
        for q in groups[name]:
            p=position_classes(q['S']);z=o.recount(q['S']);old=profiles[(name,q['trial'])]
            for k in ['lag_counts','opportunities']:
                assert p[k]==z[k]==old[k],(name,q['trial'],k)
            h=hazard(p)
            for k in ['S2','bins']:assert h[k]==z[k]==old[k]
            b,c=map(float,bc(counts(q['S'])))
            if 'b' in q.get('values',{}):assert abs(b-q['values']['b'])<1e-8
            # Independent step93 written formula, centered counts / pair loop.
            cc=counts(q['S']);ns=cc.sum(1);n=ns.sum();d=cc-ns[:,None]/83
            cref=166*sum(float(np.dot(d[i],d[j])) for i in range(9)for j in range(i+1,9))/n
            assert abs(c-cref)<1e-10
            checks.append(dict(cohort=name,trial=q['trial'],b=b,C6=c,S2=h['S2']))
    save('SAVED_ORACLES.json',dict(status='PASS',packets=len(checks),cohorts=['92_A_m8','98_A_m16'],checks='All64lag counts/opportunities and bins/S2 exactly match independent106 and sealed106 profiles; independent centered-count C6 within1e-10.',examples=checks[:4]+checks[-4:]))
    clock('Stage0 saved identity checkpoint')

def eye():
    clock('Stage0 before sole Eye computation');verify_freeze()
    assert not (OUT/'EYE.json').exists() and not (GEN/'eye_input.json').exists(),'Never repeat sole Eye computation'
    raw=json.loads(read(ROOT/'data/derived/messages.json',eye=True))
    S=[raw['messages'][name]['values'][1:]for name in NAMES]
    (GEN/'eye_input.json').write_text(json.dumps(S)+'\n')
    p=position_classes(S);h=hazard(p);b,c=map(float,bc(counts(S)))
    assert list(map(len,S))==[98,102,117,101,136,123,118,119,113]
    assert b==110.9041095890411 and abs(c-32.50913242009133)<1e-10,(b,c)
    assert h['S2']==66 and h['bins']==[4,11,17,34,17],h
    # The baseline above verifies the authorized identities before computing masked values.
    q,ctrl=measure(S,108000000,classes=p)
    save('EYE.json',dict(status='SOLE_COMPUTATION_COMPLETE',values=q,identity_checks='b exact,C6 within1e-10 of historical full precision,S2/bins exact',framing='values[1:],zero-based c1',position_classes=p,raw_reads=1))
    (GEN/'eye_controls.json').write_text(json.dumps(ctrl)+'\n')
    save('EYE_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(OUT/'EYE.json'),pin(GEN/'eye_controls.json')],protocol_sha256=(OUT/'PROTOCOL.sha256').read_text().strip()))
    clock('Stage0 sole Eye checkpoint');print(json.dumps({k:q.get(k)for k in ['rho','rho_b','C6','C6_R','C6_ctrl','b_R','b_ctrl','status']}),flush=True)

def pilot(groups):
    clock('Stage1 before binding pilot');verify_freeze()
    A=groups['92_A_m8'][:64];B=groups['101_screen_UR'][:64]
    assert len(A)==len(B)==64
    arrays={};records=[];derived=[]
    for name,rows in [('m8',A),('UR',B)]:
        arrays[name]=[]
        for idx,q in enumerate(rows):
            seed=108010000+(0 if name=='m8' else 10000)+idx
            v,ctrl=measure(q['S'],seed);arrays[name].append(v['rho']);records.append(dict(cohort=name,trial=q['trial'],values=v))
            if name=='m8':
                p=position_classes(q['S']);S=[list(s)for s in q['S']];rng=np.random.default_rng(108030000+idx)
                for i in range(9):
                    S[i]=list(S[i]);draw=rng.choice(np.asarray(S[i][OPEN[i]:]),size=len(p['R'][i]),replace=True)
                    for t,a in zip(p['R'][i],draw):S[i][t]=int(a)
                w,cw=measure(S,seed,classes=p);arrays.setdefault('resampled',[]).append(w['rho']);records.append(dict(cohort='resampled',trial=q['trial'],values=w));derived.append(dict(trial=q['trial'],S=S,original_classes=p))
        clock('Stage1 '+name+' pilot checkpoint')
    def test(a,b):
        if any(x is None for x in a+b):return dict(status='UNAVAILABLE',p=None)
        z=mannwhitneyu(a,b,alternative='two-sided',method='asymptotic',use_continuity=True)
        return dict(U=float(z.statistic),p=float(z.pvalue),status='PASS'if z.pvalue<.01 else 'FAIL')
    tests=dict(UR_vs_m8=test(arrays['UR'],arrays['m8']),m8_vs_resampled=test(arrays['m8'],arrays['resampled']))
    ok=all(z['status']=='PASS'for z in tests.values())
    z=dict(status='PASS'if ok else 'TOO WEAK',tests=tests,cohorts={k:dist(v)for k,v in arrays.items()},resampled_closer_zero=abs(np.median(arrays['resampled']))<abs(np.median(arrays['m8'])) if all(x is not None for x in arrays['resampled']+arrays['m8']) else None,selection='First64 saved92m8 armA and101screenUR in original file order.',derived_control='Resample only original R labels IID from same message retained histogram,with replacement;freeze original R/N/opening and same matched-mask RNG for paired original/control.No legal cipher claim.',rule='Both raw two-sided asymptotic tie/continuity-corrected MW p<.01,else STOP.' )
    save('PILOT.json',z);(GEN/'pilot_scores.jsonl').write_text(''.join(json.dumps(r)+'\n'for r in records));(GEN/'derived_control_packets.jsonl').write_text(''.join(json.dumps(r)+'\n'for r in derived))
    clock('Stage1 binding pilot checkpoint');print(json.dumps(z),flush=True)

def main(groups):
    clock('Stage2 before cohort run');verify_freeze();assert obj(OUT/'PILOT.json')['status']=='PASS'
    eye=obj(OUT/'EYE.json')['values'];summaries={};fields=['rho','rho_b','C6_R','b_R']
    with (GEN/'cohort_scores.jsonl').open('w') as f:
        for number,(name,rows) in enumerate(groups.items()):
            vals=[]
            for idx,q in enumerate(rows):
                v,c=measure(q['S'],108100000+1000*number+idx);vals.append(v);f.write(json.dumps(dict(cohort=name,trial=q['trial'],values=v))+'\n')
            summary={k:dist([v[k]for v in vals],eye[k])for k in fields}
            for k in ['slope','sustained_share','sustained_primary_share']:
                summary[k]=dist([v['hazard'][k]for v in vals],eye['hazard'][k])
            # Aggregate rates are descriptive, with all opportunities retained.
            hits=np.sum([v['hazard']['lag_counts']for v in vals],axis=0);opp=np.sum([v['hazard']['opportunities']for v in vals],axis=0)
            summary.update(n=len(vals),unavailable=sum(v['status']!='OK'for v in vals),lag_counts=hits.tolist(),opportunities=opp.tolist(),b=dist([v['b']for v in vals]),C6=dist([v['C6']for v in vals]),S2=dist([v['hazard']['S2']for v in vals]))
            summaries[name]=summary;clock('Stage2 '+name+' checkpoint')
    deck={k:v for k,v in summaries.items() if '_A_m' in k or '_BE_' in k or k=='100_C3_16'}
    complete=all(v['rho']['n']==v['n']for v in deck.values())
    inside=sum(v['rho'].get('Eye',{}).get('inside',False)for v in deck.values())
    off=complete and len(deck)>0 and all(v['rho']['Eye']['below_2p5']for v in deck.values())
    reading='RETURN-CARRIED'if inside>=2 else 'OFF-RETURN'if off else 'MIXED'
    flat=bool(deck)and all(v['slope']['Eye']['above_97p5']for v in deck.values())
    save('COHORTS.json',dict(status='COMPLETE',cohorts=summaries,deck_cohorts=list(deck),complete_deck_rho=complete,inside_deck_count=inside,reading=reading,hazard_reading='FLAT'if flat else 'NOT FLAT BY FROZEN ALL-COHORT RULE',scope='Descriptive saved priors;dependent historical cohorts not independent replications;unavailable exact masks never dropped silently.'))
    clock('Stage2 cohort checkpoint');print(json.dumps(dict(reading=reading,flat=flat)),flush=True)

if __name__=='__main__':
    stage=sys.argv[1];verify_freeze()
    if stage=='validate':check_saved(cohorts())
    elif stage=='eye':eye()
    elif stage=='pilot':pilot(cohorts())
    elif stage=='main':main(cohorts())
