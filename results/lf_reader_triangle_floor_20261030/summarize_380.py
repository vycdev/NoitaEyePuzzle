"""Group bootstrap, null support provenance, and compact stop-branch report."""
from common_380 import *
import collections
import copy
import csv
import math
import statistics
import numpy as np
from anatomy_380 import C, analyze, triangle_audit

ARMS=('LF4','K0','LF4_NULL','K0_NULL')

def integrity(qs,ss):
    trials=read(OLD/'MAIN_PROTOCOL.json')['trials']
    expected={(t,a) for t in trials for a in ARMS}
    assert len(qs)==len(ss)==len(expected)
    assert {(q['trial'],q['id']) for q in qs}=={(s['trial'],s['id']) for s in ss}==expected
    for q,s in zip(qs,ss):
        assert (q['trial'],q['id'])==(s['trial'],s['id'])
        z=triangle_audit(q)
        assert z['best']==s['triangle_agreements'] and z['bad']*6==s['triangle_failures']
        assert all(s['hits'][k]==(s[k]>=v and not(k=='triangle_agreements' and s['triangle_failures']) and not(k=='closures' and s['closure_status']=='UNKNOWN')) for k,v in FLOORS.items())
        assert s['joint']==all(s['hits'].values())

def controls(qs,ss):
    integrity(qs,ss);faults=[]
    for kind in ('missing','duplicate','changed_support','changed_arrow'):
        a,b=copy.deepcopy(qs),copy.deepcopy(ss)
        if kind=='missing':a.pop();b.pop()
        elif kind=='duplicate':a[-1]=copy.deepcopy(a[0]);b[-1]=copy.deepcopy(b[0])
        elif kind=='changed_support':b[0]['triangle_agreements']+=1
        elif kind=='changed_arrow':
            x=a[0]['H'][0]['arrows'][0];x[1]=(x[1]+1)%83
        try:integrity(a,b)
        except (AssertionError,KeyError,IndexError):faults.append(kind)
        else:raise AssertionError('accepted '+kind)
    save('CONTROLS.json',dict(status='PASS',rejected=faults,production_stop_finalizer=True,variant_branches='NOT REACHED: Stage1 conflict-tag gate fails; no variant exporter or reader was implemented.'))

def nulls(qs):
    by={(q['trial'],q['id']):q for q in qs};out=[]
    for q in qs:
        if not q['control']:continue
        p=by[q['trial'],q['parent_id']];perm=q['null_receipt']['P']
        assert sorted(perm)==list(range(83))
        for i,(a,b) in enumerate(zip(p['S'],q['S'])):
            assert collections.Counter(a)==collections.Counter(b)
            assert a[:C.OPEN[i]+1]==b[:C.OPEN[i]+1]
            assert all(x!=y for x,y in zip(b,b[1:]))
        inherited=[]
        for h in p['H']:
            hh=copy.deepcopy(h);hh['arrows']=sorted([[perm[x],perm[y]] for x,y in h['arrows']])
            inherited.append(hh)
            for body,lo,hi in [(h['i'],h['start'],h['end']),(h['j'],h['other_start'],h['other_end'])]:
                assert q['S'][body][lo:hi]==[perm[x] for x in p['S'][body][lo:hi]]
        original=triangle_audit(p);preserved=triangle_audit(dict(S=q['S'],H=inherited));redetected=triangle_audit(q)
        assert preserved['best']==original['best'] and preserved['bad']==original['bad']==0
        assert len(preserved['triangles'])==len(original['triangles'])
        out.append(dict(trial=q['trial'],id=q['id'],original_support=original['best'],inherited_support=preserved['best'],redetected_support=redetected['best'],original_triangles=len(original['triangles']),redetected_triangles=len(redetected['triangles']),gain=redetected['best']-original['best'],floor_gain=original['best']<25<=redetected['best'],floor_loss=redetected['best']<25<=original['best']))
    save('NULL_PROVENANCE.json',dict(status='PASS',packets=len(out),all_inherited_triangle_supports_unchanged=True,arms={a:dict(gained_floor=sum(x['floor_gain'] for x in out if x['id']==a),lost_floor=sum(x['floor_loss'] for x in out if x['id']==a),support_gains=sum(x['gain']>0 for x in out if x['id']==a),support_losses=sum(x['gain']<0 for x in out if x['id']==a)) for a in ('LF4_NULL','K0_NULL')},rows=out,interpretation='The common block relabelling preserves support on every inherited exact triangle. Higher support in the null uses its redetected geometry, not removal of original conflicts.'))

def interval(vals):
    lo,hi=np.quantile(vals,[.025,.975])
    return [float(lo),float(hi)]

def bootstrap(ss,aa):
    trials=read(OLD/'MAIN_PROTOCOL.json')['trials'];by={(s['trial'],s['id']):s for s in ss};ab={(a['trial'],a['id']):a for a in aa}
    en=np.array([i for i,t in enumerate(trials) if by[t,'LF4']['language']=='en'])
    fi=np.array([i for i,t in enumerate(trials) if by[t,'LF4']['language']=='fi'])
    assert len(en)==len(fi)==16
    r=np.random.default_rng(380030000)
    idx=np.concatenate([r.choice(en,(10000,16),replace=True),r.choice(fi,(10000,16),replace=True)],axis=1)
    metrics={};samples={};arrays={}
    for arm in ARMS:
        z=[by[t,arm] for t in trials];a=[ab[t,arm] for t in trials]
        arr={k:np.array([s[k] for s in z],dtype=float) for k in ['S2','E8','triangle_agreements',*list(FLOORS)[:-1]]}
        arr.update(joint=np.array([s['joint'] for s in z],dtype=float),triangle_conflicts=np.array([s['triangle_failures'] for s in z],dtype=float),doubles=np.array([s['doubles'] for s in z],dtype=float),triangles=np.array([s['triangles'] for s in a],dtype=float),max_overlap=np.array([s['max_overlap'] for s in a],dtype=float))
        for k in FLOORS:arr['floor_'+k]=np.array([s['hits'][k] for s in z],dtype=float)
        arrays[arm]=arr;metrics[arm]={};samples[arm]={}
        for k,v in arr.items():
            fun=np.mean if k=='joint' or k.startswith('floor_') else np.sum if k in ('doubles','triangle_conflicts') else np.median
            reps=fun(v[idx],axis=1);point=float(fun(v));samples[arm][k]=reps
            metrics[arm][k]=dict(estimate=point,bootstrap95=interval(reps),statistic='proportion' if fun==np.mean else 'sum' if fun==np.sum else 'median')
    paired={}
    for arm,ref in [('K0','LF4'),('LF4_NULL','LF4'),('K0_NULL','K0')]:
        paired[arm+'_minus_'+ref]={k:dict(estimate=metrics[arm][k]['estimate']-metrics[ref][k]['estimate'],bootstrap95=interval(samples[arm][k]-samples[ref][k])) for k in metrics[arm]}
    m=np.array([by[t,'K0']['joint'] and not by[t,'LF4']['joint'] for t in trials])
    tri=np.array([m[i] and not by[t,'LF4']['hits']['triangle_agreements'] for i,t in enumerate(trials)])
    sole=np.array([tri[i] and sum(not x for x in by[t,'LF4']['hits'].values())==1 for i,t in enumerate(trials)])
    denominator=np.sum(m[idx],axis=1);keep=denominator>0
    attribution={name:dict(estimate=float(num.sum()/m.sum()),bootstrap95=interval(np.sum(num[idx],axis=1)[keep]/denominator[keep])) for name,num in [('triangle_failed',tri),('triangle_only',sole)]}
    shortage={a:dict(no_geometric_triangle=sum(ab[t,a]['triangles']==0 for t in trials),max_overlap_below25=sum(ab[t,a]['max_overlap']<25 for t in trials),support_below25_despite_overlap_atleast25=sum(ab[t,a]['support']<25<=ab[t,a]['max_overlap'] for t in trials)) for a in ARMS}
    paired_cases=[]
    for i,t in enumerate(trials):
        if m[i]:paired_cases.append(dict(trial=t,LF4_support=ab[t,'LF4']['support'],K0_support=ab[t,'K0']['support'],LF4_max_overlap=ab[t,'LF4']['max_overlap'],LF4_triangles=ab[t,'LF4']['triangles'],only_triangle=bool(sole[i])))
    save('SUPPORT_ANATOMY.json',dict(all_groups=shortage,lf4_only_joint_failure_cases=paired_cases,note='Post-anatomy descriptive decomposition of the support deficit, not a replacement frozen conflict tag and not a cause attribution to guard events.'))
    save('BOOTSTRAP.json',dict(replicates=10000,seed=380030000,unit='Whole paired group, stratified16EN/16FI; identical group indices across all four arms and endpoints',method='Percentile95, descriptive conditional on saved source/key cohort. Degenerate intervals for invariants do not bound novel systems.',metrics=metrics,paired_differences=paired,attribution=attribution,excluded_empty_attribution_resamples=int((~keep).sum()),triangle_conflict_tag_share=None))

def val(z,d=3):
    return f"{z['estimate']:.{d}g} [{z['bootstrap95'][0]:.{d}g}, {z['bootstrap95'][1]:.{d}g}]"

def render():
    a=read(OUT/'ANATOMY.json');b=read(OUT/'BOOTSTRAP.json');n=read(OUT/'NULL_PROVENANCE.json');t=read(OUT/'TOY.json');s=read(OUT/'SUPPORT_ANATOMY.json');g=read(OUT/'GEOMETRIC_TOYS.json')
    lines=['# LF reader triangle floor — step380, October30,2026','',
    '**DIFFUSE under the requested stop rule. No readable unknown text appeared or was sought.** LF4 loses the sixth floor through too little distinct-label support, with zero triangle conflicts. No derived reader, pilot or fresh main was run: the required nonvacuous conflict-tag gate fails. This is a definition-level correction to the motivating conflict explanation, not a cipher SIGNAL, Eye fit, or recovery result.','',
    f"All 32 step370 main groups were rebuilt from the unchanged factory/seeds. The 64 LF4/K0 originals and their 64 own block nulls match the saved packet records byte for byte; all 128 score records match field for field. Independent face-to-site decode/re-encryption checks {a['physical_characters']:,} original characters. The separate aligned-strip detector reproduces all passage arrays. A new geometric triangle counter checks {a['independent_geometric_triangles']:,} unordered passage triangles, with zero failures; the canonical six-orientation counts also remain zero.",'',
    f"K0 passes jointly where LF4 fails in **{a['lf4_only_joint_failures']} groups**. The triangle floor fails in **{a['triangle_failed_among_lf4_only']}/{a['lf4_only_joint_failures']} (100%)**, and it is the sole failed floor in **{a['triangle_only_among_lf4_only']}/{a['lf4_only_joint_failures']} (85.7%)**. Their whole-group bootstrap95 intervals are {val(b['attribution']['triangle_failed'])} and {val(b['attribution']['triangle_only'])} as proportions. Thus attribution passes both the inclusive reading and a stricter triangle-only reading of the 75% requirement. There is **no dominant conflict tag: its share is undefined (0 conflict triples)**, so the 70% tag requirement cannot pass. The mandatory label DIFFUSE describes the protocol stop; the measured deficit itself is concentrated on triangle support.",'',
    '## Exact anatomy','',
    '|Arm|Six floor hits in fixed order|Joint|Conflicts|Median triangle support [bootstrap95]|E8 median [bootstrap95]|S2 median [bootstrap95]|','|---|---|---|---|---|---|---|']
    for arm in ARMS:
        c=a['cells'][arm];v=b['metrics'][arm]
        lines.append(f"|{arm}|{'/'.join(str(c['floors'][k]) for k in FLOORS)}|{c['joint']}/32|{c['triangle_conflicts']}|{val(v['triangle_agreements'])}|{val(v['E8'],6)}|{val(v['S2'],5)}|")
    lines.extend(['','Floor order is passages≥18, extras≥13, offsets≥4, closure certificate≥69, noncommuting≥119, triangle support≥25 with zero conflicts. Closures at69 are sufficient lower-bound certificates. [PAIRED.csv](../results/lf_reader_triangle_floor_20261030/PAIRED.csv) gives all six numerical floor values, conflict counts, E8/S2 and joint status for every paired group. [BOOTSTRAP](../results/lf_reader_triangle_floor_20261030/BOOTSTRAP.json) also gives intervals for all six floor hit rates, joint rates, numerical floor medians, triangle counts/overlaps and paired endpoint differences. Resampling uses 10,000 stratified whole groups (16EN/16FI), with shared indices across arms; it does not treat bodies, labels or triangles as independent observations.','',
    f"LF4's joint rate is {val(b['metrics']['LF4']['joint'])}; K0's is {val(b['metrics']['K0']['joint'])}. S2 is compared with the supplied Eye scalar 66 only descriptively: LF4 median 47.5, K0 median 78. The respective E8 medians are .234286 and .468027; this saved LF4 cohort itself exceeds .227. No Eye arrays, files, hashes or fitted keys were accessed.",'',
    f"LF4 has {s['all_groups']['LF4']['no_geometric_triangle']} groups with no geometric triangle, {s['all_groups']['LF4']['max_overlap_below25']} with every triangle overlap shorter than 25, and {s['all_groups']['LF4']['support_below25_despite_overlap_atleast25']} further groups with an overlap of at least 25 but fewer than 25 distinct labels on every overlap. These are a post-anatomy description, not replacement predeclared mechanistic tags. The saved best-triangle receipts include the three recorded partial maps, intervals, distances to guard events, selected exclusions, history alignment and starts relative to the source fork. The file of conflicting triples is correctly empty.",'',
    f"Every inherited triangle retains exactly its original support under its parent's block-null common relabelling. LF4 nulls gain the triangle floor in {n['arms']['LF4_NULL']['gained_floor']} groups and lose it in {n['arms']['LF4_NULL']['lost_floor']}; their support improvement comes from newly detected or extended closing overlaps. The null does not repair an inconsistent inherited map. Exact histograms, protected openings/forks, no doubles and all original block arrows were independently checked. Nulls remain feasibility-conditioned controls without a mixing/uniformity certificate.",'',
    '## Why the maps compose','',
    'If exact AB and BC passage offsets add to the AC offset, choose any actual A position in their common overlap. Following AB then BC reaches the same C position as AC directly. Their relabellings must therefore agree on every label observed there. The floor counts those labels, so zero conflicts follows for every reader and even arbitrary output sequences. LF history or exclusion can destroy a passage or reduce its support; it cannot make three exact, geometrically closing maps disagree there. [THEORY.md](../results/lf_reader_triangle_floor_20261030/THEORY.md) supplies the formal proof and exact off-overlap failure condition.','',
    'For the conditional 198 covariance statement, LF4 histories must agree and both the deck and previous face must transform by the same full label permutation. Equal reader coordinates and equal exclusion coordinates then preserve the relation under a common input. Three states related to one base state give composing full maps. History agreement alone retains the 343/356 caveat. This stronger conditional statement does not supply a 25-label support floor.','',
    f"The theory held in all finite toy checks: N5–7, A2–3, LF4/K0, two explicit positional-action laws per size, every ordered length-two prefix triple and every common word of lengths 0–6. There were {t['totals']['ordered_triples']:,} ordered triple/word checks, including {t['totals']['composable_triples']:,} with all three pairwise isomorphs; **0 composition conflicts**. The independent equality-kernel counter agrees on {t['totals']['pair_kernel_checks']:,} pairs, two physical engines agree for {t['totals']['physical_ticks']:,} ticks, and {t['totals']['covariance_checks']:,} full-label-permutation one-step symmetry checks pass. These are all words for the two stated toy key laws, not all possible keys; arbitrary initial face namings are quotiented by the proved symmetry. Off-overlap physical witnesses in TOY explicitly show why unrestricted composition is a different claim.",'',
    f"A separately frozen geometric supplement exhausts all aligned contiguous subintervals of every shared word through length 3 under the same 24 toy keys: {g['alignments']:,} alignments, {g['compatible']:,} valid exact triangles, of which {g['nonzero_offset_compatible']:,} have nonzero offsets. Independent canonical-pattern and pairwise equality-matrix counters agree, with **0 composition conflicts**. This covers shifted as well as equal-clock overlap geometry; it does not assert arbitrary-history LF settling.",'',
    '## Stage decision and reproduction','',
    'Stage1 and Stage2 completed within their targets. Stages3/4 are **NOT RUN by the explicit Stage1 stop rule**: there is no observed conflict to tag, and the sufficient zero-conflict condition is already satisfied by LF4 and K0. There are no variants to grade READER_REPAIRED/PARTIAL/NONE, no pilot power estimate, no new namespaces consumed and no six-swap dose curve. Implementing a support-oriented reader now would change the authorized conditional experiment. The finalizer/report stop branch was exercised, with missing/duplicate records, altered support and corrupted arrows rejected.','',
    'Start UTC 2026-10-30T00:01:05Z; CLOCK.jsonl records before-stage and checkpoint UTC/charged elapsed times under the 14,400-second cap. One serial worker and one numerical thread were used. The own-controller nice+10 request was denied by the sandbox; no system settings or other processes were touched. Generated/temp/cache files stay in this clone. The first filename-only discovery included results; it opened no Eye/private content. All subsequent scientific reads used exact named task paths, the frozen 370 dependency closure and the nine pinned public books through the explicitly permitted main-checkout root. No running steps 374/375/379 output was opened.','',
    'Historical inputs and all shared ledgers/maps/scripts are preserved. The 98% plus proven-equivalence recovery gate is unchanged and untested. No readable unknown text, source download, package install, private fixture access, game/save/login, external contact/post, or power/event-log access occurred. Only the new task directory, this note, and step380 pending handoff are written.','',
    '[Reproduction](../results/lf_reader_triangle_floor_20261030/REPRODUCE.md), [packet replay](../results/lf_reader_triangle_floor_20261030/PACKET_REPLAY.json), [anatomy](../results/lf_reader_triangle_floor_20261030/ANATOMY.json), [toys](../results/lf_reader_triangle_floor_20261030/TOY.json), [null provenance](../results/lf_reader_triangle_floor_20261030/NULL_PROVENANCE.json), and [manifest](../results/lf_reader_triangle_floor_20261030/GENERATED_MANIFEST.json) retain compact receipts. Every packet, per-group table and report regenerates from the unchanged seeds.','',
    'NEXT: Trace LF4 support loss on K0 triangle witnesses with supplied-state history-only and exclusion-only counterfactual replays.',''])
    return '\n'.join(lines)

def main():
    clock('before support/null/bootstrap stage')
    qs=rows(GEN/'main_packets.jsonl');ss=rows(GEN/'scores.jsonl');aa=rows(GEN/'triangle_audits.jsonl')
    controls(qs,ss);nulls(qs);bootstrap(ss,aa)
    save('VERDICT.json',dict(verdict='DIFFUSE',readable=False,stages=dict(anatomy='COMPLETE',theory='COMPLETE',derived_reader='NOT RUN: explicit Stage1 conflict-tag stop rule',pilot='NOT RUN: explicit Stage1 conflict-tag stop rule',main='NOT RUN: explicit Stage1 conflict-tag stop rule'),variants=[],dominant_tag=None,dominant_tag_share=None,no_triangle_conflicts=True,owner_rule='Otherwise report DIFFUSE, skip Stage4 design and write up the anatomy.'))
    text=render();(ROOT/'notes/LF_READER_TRIANGLE_FLOOR_20261030.md').write_text(text)
    assert text==render()
    clock('support/null/bootstrap and report checkpoint')

if __name__=='__main__':main()
