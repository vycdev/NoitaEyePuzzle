"""Independent frozen/reset dictionary consequences from saved certificates only."""
import hashlib
import itertools
import json
import sys
from datetime import datetime,timezone
from pathlib import Path

OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[1]
PAIR=ROOT/'results/lzw_pair_root_v1/ACTUAL_RESULT.json'
CAP=ROOT/'results/dictionary_capacity_root_v1/ACTUAL_RESULT.json'
PEER=ROOT/'results/lzw_reset_design_v2/DESIGN_RESULT.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(name,value):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(value,f,indent=2);f.write('\n')

def conflicts(seq):
    # Only consecutive occurrences are needed; the peer enumerates all pairs.
    previous={};intervals=[]
    for i,p in enumerate(zip(seq,seq[1:])):
        if p in previous:intervals.append((previous[p]+1,i+1))
        previous[p]=i
    return intervals

def minimum_cuts_dp(seq):
    # Shortest path over valid literal segments, independent of interval greedy.
    n=len(seq);cost=[0]+[n+1]*n
    for end in range(1,n+1):
        seen=set()
        for start in range(end-1,-1,-1):
            if start<end-1:
                pair=(seq[start],seq[start+1])
                if pair in seen:break
                seen.add(pair)
            cost[end]=min(cost[end],cost[start]+1)
    return max(0,cost[n]-1)

def stab(intervals):
    points=[]
    for a,b in sorted(intervals,key=lambda x:(x[1],x[0])):
        if not points or points[-1]<a:points.append(b)
    return points

def phase_hits(intervals,period,phase):
    # First boundary in [a,b] congruent to phase; no boundary enumeration.
    return all(a+(phase-a)%period<=b for a,b in intervals)

def main():
    selected=[PAIR,CAP,PEER,ROOT/'results/lzw_reset_design_v2/STARTED.json',
        ROOT/'results/lzw_freeze_root_v1/STARTED.json',ROOT/'results/lzw_freeze_root_v1/RESULT.json',
        ROOT/'results/lzw_freeze_design_v1/STARTED.txt',ROOT/'results/lzw_freeze_design_v1/SYNTHETIC_CONTROLS.json']
    save('STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),'source_sha256':sha(Path(__file__)),
        'pins':{p.relative_to(ROOT).as_posix():sha(p) for p in selected},
        'menu':'All ternary words lengths0..8: literal segment dynamic programming versus consecutive-repeat interval minimum. Then saved 8body two-direction pair certificates: compare every minimum/witness and all periods1..136/allphases against peer; derive frozen-table m bounds for h0/1 and all C>=83 symbolically. No actual snapshot/input access.'})
    save('EXECUTION.json',{'utc':datetime.now(timezone.utc).isoformat()})
    cases=0
    for n in range(9):
        for word in itertools.product(range(3),repeat=n):
            assert len(stab(conflicts(word)))==minimum_cuts_dp(word),word
            cases+=1
    fs=read(ROOT/'results/lzw_freeze_root_v1/STARTED.json')
    fr=read(ROOT/'results/lzw_freeze_root_v1/RESULT.json')
    assert fs['source_sha256']==fr['source_sha256']==sha(ROOT/'results/lzw_freeze_root_v1/controls.py') and fr['status']=='PASS'
    fp=ROOT/'results/lzw_freeze_design_v1'
    assert sha(fp/'synthetic_freeze_controls.py') in (fp/'STARTED.txt').read_text(encoding='utf-8-sig').lower()
    assert read(fp/'SYNTHETIC_CONTROLS.json')['status']=='PASS'
    rp=ROOT/'results/lzw_reset_design_v2';rs=read(rp/'STARTED.json')
    assert sha(rp/'design.py')==rs['source_sha256'] and sha(rp/'MENU.json')==rs['menu_sha256']
    pair=read(PAIR)['bodies'];cap=read(CAP)['cases'];peer=read(PEER)['body_direction_pair_reset_analysis']
    summaries={};comparisons=0;phase_options=0
    for direction in ['forward','reverse']:
        bodies={};firsts=[]
        for row in pair:
            intervals=[]
            for w in row[direction]:
                firsts.append(w['positions'][0])
                for a,b in zip(w['positions'],w['positions'][1:]):intervals.append((a+1,b+1))
            points=stab(intervals);pr=peer[direction][row['body']]
            assert sorted(map(list,intervals))==pr['conflict_intervals']
            assert len(points)==pr['minimum_internal_reset_count']
            assert all(any(a<=x<=b for x in pr['one_minimum_boundary_set']) for a,b in intervals)
            bodies[row['body']]={'length':row['length'],'intervals':intervals,'minimum_resets':len(points)}
            comparisons+=1
        common_best=None;independent_best=None;feasible_common=[];feasible_ind=[]
        zero_phase_max=0;one_preceding_max=0
        for period in range(1,137):
            saved=peer[direction+'_periodic']['period_summaries'][period-1]
            assert saved['period']==period
            options=[];per_body={}
            for name,b in bodies.items():
                valid=[]
                for phase in range(period):
                    if phase_hits(b['intervals'],period,phase):
                        first=phase if phase else period
                        resets=0 if first>=b['length'] else 1+(b['length']-1-first)//period
                        valid.append((resets,phase))
                per_body[name]=valid
            for phase in range(period):
                if all(any(r==phase for _,r in choices) for choices in per_body.values()):
                    total=sum(next(count for count,r in choices if r==phase) for choices in per_body.values())
                    options.append({'phase':phase,'total_internal_resets':total})
                    trial=(total,period,phase)
                    if common_best is None or trial<common_best:common_best=trial
                    if phase==0:zero_phase_max=max(zero_phase_max,period)
                    if phase==(-1)%period:one_preceding_max=max(one_preceding_max,period)
            assert options==saved['common_phase_options']
            if options:feasible_common.append(period)
            phase_options+=period
            if all(per_body.values()):
                feasible_ind.append(period)
                choices=[{'body':name,'phase':min(v)[1],'internal_resets':min(v)[0]} for name,v in sorted(per_body.items())]
                total=sum(x['internal_resets'] for x in choices)
                assert {'total_internal_resets':total,'bodies':choices}==saved['body_specific_phase_option']
                trial=(total,period)
                if independent_best is None or trial<independent_best:independent_best=trial
            else:assert saved['body_specific_phase_option'] is None
        earliest=min(firsts);freeze=[]
        for h in [0,1]:
            old=next(x for x in cap if x['direction']==direction and x['prior_codes']==h)
            threshold=max(old['minimum_initial_entries_for_index_legality'],83-h-earliest)
            freeze.append({'preceding_codes':h,'old_index_bound':old['minimum_initial_entries_for_index_legality'],
                'minimum_initial_entries_at_C83':threshold,'general_bound':f'm >= max({old["minimum_initial_entries_for_index_legality"]}, C - {h+earliest}), C >= 83'})
        summaries[direction]={'earliest_first_repeated_pair_start_zero_based':earliest,'freeze':freeze,
            'per_body_reset_minima':{name:b['minimum_resets'] for name,b in bodies.items()},
            'total_pair_only_reset_lower_bound':sum(b['minimum_resets'] for b in bodies.values()),
            'common_phase_best':{'total_resets':common_best[0],'period':common_best[1],'phase':common_best[2]},
            'independent_phase_best':{'total_resets':independent_best[0],'period':independent_best[1]},
            'common_phase_feasible_periods':feasible_common,'independent_phase_feasible_periods':feasible_ind,
            'max_period_zero_phase':zero_phase_max,'max_period_one_preceding_code':one_preceding_max}
    assert [x['minimum_initial_entries_at_C83'] for d in summaries.values() for x in d['freeze']]==[60,59,79,78]
    assert all(d['total_pair_only_reset_lower_bound']==5 for d in summaries.values())
    save('RESULT.json',{'status':'PASS_SCOPED_REVIEW','previous_goal_turn':'PROGRESS','goal':'ACTIVE_UNSOLVED',
        'ternary_segmentation_controls':cases,'independent_body_direction_comparisons':comparisons,
        'period_phase_pairs_checked':phase_options,'summaries':summaries,
        'frozen_model':'Common injective code-label map; each body begins after h0/1 codes from reset; m initial entries; mandatory greedy extensions until capacityC then freeze; no internal reset/deletion/relabeling.',
        'reset_model':'Within each reset segment greedy canonical LZW always appends and never freezes. Hidden boundaries may break adjacent pairs. One boundary must hit [i+1,j+1] for each repeated pair at starts i<j.',
        'scope':['These are necessary conditions from saved certificates, not new input screens.',
            'Unknown m can equal C; a frozen table remains possible. No global compression exclusion.',
            'Hitting every reset interval is sufficient for the pair-uniqueness relaxation only, not canonical LZW or readable text.',
            'Periods above136 cannot satisfy the pair relaxation: west4 needs two boundaries within119codes.',
            'Reset peer v2 saved its result then failed printing; the original result was independently verified, not rerun or silently repaired.'],
        'source':'https://go.dev/src/compress/lzw/writer.go',
        'source_limit':'Go implements clear codes and a finite table; it defines a concrete contrast, not the custom hidden-reset/freeze model used here.',
        'eye_solution':False,'new_actual_input_access':False})
    print(json.dumps({'status':'PASS_SCOPED_REVIEW','controls':cases,'phase_pairs':phase_options,'freeze_minima':[60,59,79,78]}))

if __name__=='__main__':
    if sys.flags.optimize:raise ValueError('Optimized Python')
    main()
