"""Finish Stage0 with bounded-memory receipts and an independently replayed SAT witness."""
import sys,json
from pathlib import Path
sys.dont_write_bytecode=True
from pr1380_run import *
def header_first(path):
 with Path(path).open() as f:head=f.read(65536)
 idx=head.index(',"texts":[');stats=json.loads(head[:idx]+'}');first,_=json.JSONDecoder().raw_decode(head[idx+len(',"texts":['):]);return stats,first

def helper_input(tag,p,q,banks,cap=30,crib=None):
 lines=[f'{p["n"]} {p["a"]} {cap}',' '.join(map(str,q))]
 for rows in banks:lines.append(str(len(rows)));lines.extend(' '.join(map(str,row)) for row in rows)
 lines.append(str(len(p['ciphertext'])))
 for ct,cr in zip(p['ciphertext'],crib if crib is not None else p['crib']):lines.append(' '.join(map(str,[len(ct),*ct,*[-1 if x is None else x for x in cr]])))
 ip=G/'inputs'/(tag+'.txt');ip.write_text('\n'.join(lines)+'\n');return ip

def run():
 clock('control_finish_before');stats={}
 for tag in ('DELETED_EXACT','ORACLE_EXACT'):
  h,t=header_first(G/'outputs'/(tag+'.json'));stats[tag]=h;checkpoint('EXACT_RECEIPT_'+tag,**h,output=pin(G/'outputs'/(tag+'.json')),retention='Huge text set remains ignored; compact header parsed from first64KiB; controller JSON summary serialization interrupted after native child was reaped')
 # Freeze the independent SAT checker before controls or the counterexample.
 checkpoint('SAT_HELPER_FREEZE',binary=pin(G/'toyfast'),source=pin(ROOT/'scripts/pr1380_toyfast.cpp'),purpose='Correctness counterexample only; native probing and frozen decoder untouched; first legal full text only; no scientific main-bank run')
 controls=[]
 for plant in ('EN1','EN_a','FI0','FI_a'):
  p=read(packet(plant));ans=truth(plant);tag='SAT_ROUND_'+plant;ip=helper_input(tag,p,ans['key']['q'],[[tuple(row)] for row in ans['key']['T']]);controls.append(dict(tag=tag,input=ip,cap=30,binary=G/'toyfast',args=['first'],plant=plant))
 for i in range(0,4,2):
  for x in calls(controls[i:i+2]):
   o=read(x['op']);assert o['status']=='SAT';w=o['witness'];assert w['plaintext']==truth(x['c']['plant'])['plaintext'];auditbatch([w],read(packet(x['c']['plant'])));assert physical(w['plaintext'],dict(q=w['q'],T=w['T']),29)==read(packet(x['c']['plant']))['ciphertext']
 p=read(packet('EN1'));h,target=header_first(G/'outputs/DELETED_EXACT.json');s=read(R/'PROBE_SEAL_DELETED_ORACLE.json');banks=bankread(ROOT/s['bank']['path']);ds=load_dom(ROOT/s['domains']['path']).reshape((-1,2,29));q=[int(mask).bit_length()-1 for mask in ds[27,0]]
 # Supplying the already sealed counterexample text here only finds its witness.
 # It is a correctness replay, never a decoder run or recovery credit.
 ip=helper_input('SAT_DELETION_WITNESS',p,q,banks,cap=120,crib=target);x=calls([dict(tag='SAT_DELETION_WITNESS',input=ip,cap=120,binary=G/'toyfast',args=['first'])])[0];o=read(x['op']);assert o['status']=='SAT';w=o['witness'];assert w['plaintext']==target;allowed=[set(b) for b in banks];auditbatch([w],p,allowed);assert physical(w['plaintext'],dict(q=w['q'],T=w['T']),29)==p['ciphertext'];ans=truth('EN1');assert w['T'][23]!=ans['key']['T'][23];correct=sum(a==b for row,old in zip(target,ans['plaintext']) for a,b in zip(row,old));words=[''.join(ABC[v] for v in row) for row in target]
 checkpoint('DELETION_SAT_CERTIFICATE',status='INDEPENDENTLY_VERIFIED_SAT',messages=9,characters=1027,correct=correct,true_row23_missing=True,legal_bank_member=True,all_prefixes_exact=True,all_nine_physical_reencrypt=True,checker_controls=dict(cases=4,messages=36,characters=4108),witness=pin(x['op']),sealed_target=pin(G/'outputs/DELETED_EXACT.json'),readable=True,manual_read='Substantial readable synthetic continuations outside supplied prefixes, with corrupted stretches;976/1027 correct below98%; this is a correctness counterexample, not a frozen decoder return or a null')
 # Extract complete assertions from the saved Stage0 evidence only.
 brute,keys,total=brute_toy(LB/'inputs/TOY_MULTI_BEAM.txt');assert len(brute)==15
 for tag in ('TOY7_OFF','TOY7_ON'):
  pseudo=dict(cp=G/'outputs'/(tag+'_census.gz'));assert textset(pseudo)==brute
 replays=[]
 for label in ('ORACLE','MAIN'):
  aa=read(G/'outputs'/(label+'_BASE_SLICE.json'));bb=read(G/'outputs'/(label+'_OFF_SLICE.json'));assert comparable(aa)==comparable(bb);fr=read(G/'outputs'/(label+'_FROZEN60.json'));off=read(G/'outputs'/(label+'_OFF60.json'));assert fr['certified_best']==off['certified_best'];replays.append(dict(input=label,common_expansions=aa['nodes'],expansion_hash=aa['expansion_hash'],copied_frozen_source_equals_probe_off=True,native60_same_best=True,native60_certificates=fr['distinct_texts'],probe_off60_certificates=off['distinct_texts']))
 truth_survived('ORACLE_NOLOSS','EN1')
 checkpoint('STAGE0',status='FAIL_REQUIRED_UNSAT_PREMISE',stop_required=True,checks=dict(toy7=dict(passed=True,texts=15,keys=keys,total_keys=total),roundtrips=dict(passed=True,cases=4,messages=36,characters=4108),no_loss=dict(passed=True),deletion_toy=dict(passed=False,reason='The prescribed deleted-row bank is SAT; independently verified legal full-ciphertext witness. Exact enumeration finds498261 distinct texts, so no sound probe can make it UNSAT. The frozen60s decoder abstained; no singleton wrong-text acceptance occurred.')),replays=replays,enumeration=stats,blocker='User Stage0 FAIL: stop and report rule forbids Stage1 and Stage2. This is a false UNSAT premise, not a proven probe soundness error.',seconds=clock('stage0_end'),hard_stage_cap_seconds=2400)
 checkpoint('STAGE1',status='NOT_RUN',blocker='Stage0 mandatory stop after independently disproved deleted-bank UNSAT premise')
 checkpoint('STAGE2',status='NOT_RUN',blocker='Stage0 mandatory stop; no target-bank decode or null verdict')
 checkpoint('STAGE3',status='NOT_RUN',blocker='No probed EN_a bank or Stage2 certificates exist because Stage0 mandatory stop applies; no truth-path trace or missing-row real-bank probe possible within that rule')
 checkpoint('HANDOFF_DECISION',written=False,reason='Mandatory Stage0 control did not pass; main-bank success conditions not measured',fresh_runs=0)
 print(json.dumps(dict(stage0='FAIL_REQUIRED_UNSAT_PREMISE',deleted_distinct=h['distinct_texts'],sat_witness_correct=correct,main_runs=0)))
if __name__=='__main__':run()
