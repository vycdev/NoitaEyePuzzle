"""Honest full-menu and censored sub-lock receipts; no decode or fitting."""
from cs1213_stage1 import *
def main():
 clock('stage1_close');packets=read(G/'inputs/core_packets.json');rows=[];total=6533760
 assert all(packets[n]['ct'][b][:49]==packets['Eye_PFXWORD7']['ct'][b][:49]for n in packets for b in range(9))
 for name in packets:
  for label,mode in MODES.items():
   base=label
   if label in('OFFSET_MENU_ONLY','DETENT_MULTIPLIER_ONLY'):base='ALIGN_ONLY'
   elif label=='AF_ONE_EXTRA_SITE':base='A27_ONE_EXTRA_IMAGE'
   source_name='Eye_PFXWORD7'if label=='PUBLIC_RANK_ONLY'else name
   p=G/f'outputs/{source_name}_{base}.json';full=G/f'outputs/full_{name}_ALIGN_ONLY.json'
   if base=='ALIGN_ONLY'and full.exists()and full.stat().st_size:p=full
   priority=G/f'outputs/priority_{name}_ALIGN_ONLY.json'
   if base=='ALIGN_ONLY'and priority.exists()and priority.stat().st_size:
    aa=read(priority);bb=read(p)
    if aa['tuples_tested']>bb['tuples_tested']:p=priority
   if label=='DETENT_MULTIPLIER_ONLY'and read(p)['surviving_tuples']:
    p=G/f'outputs/{name}_ALIGN_ONLY.json'
    assert read(p)['surviving_tuples']==0

   o=read(p);mult=label=='DETENT_MULTIPLIER_ONLY';tested=o['tuples_tested'];surv=o['surviving_tuples'];complete=tested==total and o['status']!='CAPPED';status='SURVIVES'if surv else'REJECTS_ALL'if complete else'UNKNOWN'
   rows.append(dict(packet=name,variant=label,status=status,complete_AF_count=complete,surviving_AF_tuples=surv if complete else None,surviving_AF_interval=[surv,surv+total-tested],tuples_tested=tested,seconds=o['seconds'],earliest_last_candidate_death=(1028 if surv else o.get('earliest_last_candidate_death')if complete and not mult else None),death_interval=([1028,1028]if surv else[25,o['earliest_last_candidate_death']]if mult and complete else[o.get('frontier_depth',24)+1,o['earliest_last_candidate_death']]if complete else[25 if mult else o.get('frontier_depth',24)+1,1028]),earliest_death_status='NO_DEATH_1028'if surv else'EXACT_FILTER_DEATH'if complete and not mult and o.get('earliest_last_candidate_death')else'UNKNOWN_CENSORED',source=pin(p),predicate_alias=('Necessary superset implication from ALIGN: multiplier retains original offset when v=0, and permits any phase when v!=0; global multiplier coupling is projected per body.'if mult else base if label!=base else None)))
 summaries=[]
 for label in MODES:
  eye=next(x for x in rows if x['packet']=='Eye_PFXWORD7'and x['variant']==label);ps=[x for x in rows if x['packet']!='Eye_PFXWORD7'and x['variant']==label];lower=sorted(x['surviving_AF_interval'][0]for x in ps);upper=sorted(x['surviving_AF_interval'][1]for x in ps);summaries.append(dict(variant=label,Eye=eye,parents_survive=sum(x['status']=='SURVIVES'for x in ps),parents_reject_all=sum(x['status']=='REJECTS_ALL'for x in ps),parents_unknown=sum(x['status']=='UNKNOWN'for x in ps),parent_median_surviving_interval=[(lower[3]+lower[4])/2,(upper[3]+upper[4])/2],parent_median_death_interval=[sum(sorted(x['death_interval'][0]for x in ps)[3:5])/2,sum(sorted(x['death_interval'][1]for x in ps)[3:5])/2]))
 chosen=next(x for x in summaries if x['variant']=='DETENT_CHANGES_1');assert chosen['Eye']['status']=='SURVIVES'
 contrast=any(x['Eye']['status']=='SURVIVES'and x['parents_reject_all']>=4 for x in summaries)
 dump('SUBLOCK1213',dict(utc=utc(),selected='DETENT_CHANGES_1',minimality='Smallest positive change budget on the requested0/1/2/4/free ladder. The fullconstant-detent0 case has the pinned1211full-menu rejection forEye+all8parents. Different chart/image relaxations are not mathematically ordered byset inclusion; onefreecell-time switch is the selected narrowmechanism.',EYE_CONTRAST=contrast,contrast_rule='AprovedEye survival with>=4completeparentrejections; full-menucount comparison only ifall9countscomplete. Partial count differences earn no contrast.',later_calls='Family exclusion only; no Eye-versus-parent discrimination established.'if not contrast else'Exposed cohort contrast only, noheldoutclaim.',rows=rows,summaries=summaries,host_necessity=dict(plants=200,variants=11,checks=2200,original=pin(R/'NECESSITY1213.json'),after_optimization=pin(G/'outputs/necessity_v2.jsonl'),fast=pin(G/'outputs/necessity_fast.jsonl')),incomplete='The50-minute Stage1limit prevents complete survivor counts for high-survival variants. Earliest filter death is exact where a complete one-sweep frontier receipt is present; otherwise it remains censored. Censored counts are intervals, not exclusions. No missing implementation is claimed as a blocker.',no_decode_no_fitting=True))
 checkpoint('stage1 sub-lock split positive controls counts and explicit stage-limit qualifications')
if __name__=='__main__':main()
