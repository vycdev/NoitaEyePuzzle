"""Prospective decoder ranking after completed census; no Eye access."""
from m103_1187_models import *
def main():
 clock('stage2_selection_before');a3=read(R/'A3_1187.json');rows=[]
 for r in a3:
  a4=read(R/f"A4_{r['name']}1187.json");ss=[x['last_sat'] for x in r['cases'] if not x['conditioned']];median_lower=sorted(ss)[len(ss)//2] if ss else 0;fully=r['verdict']=='FLEXIBLE' and a4['A4']=='PASS'
  rows.append(dict(name=r['name'],A3=r['verdict'],A4=a4['A4'],iid_median=r['iid_median'],sampled_median_survival_lower=median_lower,A4_seconds=a4['seconds'],admitted=fully,product=(max(0,(r['iid_median'] or 0)-254)/max(.000001,a4['seconds'])) if fully else 0,misses=[] if fully else ['A3exactmedianandmeasurability'] if a4['A4']=='PASS' else ['A3','A4']))
 survivors=sorted([r for r in rows if r['admitted']],key=lambda r:-r['product'])[:3]
 # Full SOW16-case measurement and the best bracketed second host are nearest
 # when no design has the joint bar. No missing A3 condition is waived.
 if survivors:selected=[r['name'] for r in survivors]
 else:
  ranked=sorted(rows,key=lambda r:(-r['sampled_median_survival_lower'],-next(x['iid_cases']+x['conditioned_cases'] for x in a3 if x['name']==r['name']),r['A4_seconds'],r['name']));selected=[r['name'] for r in ranked[:2]]
 write(R/'DECODER_FREEZE1187.json',dict(ranking=rows,selected=selected,joint_admitted=len(survivors),nearest_diagnostic_only=not bool(survivors),rungs=['C24','C12','C8'],R_omitted='TwoslotRladder3600splusallconditionalRgateceilings7200sdoesnotfitremainingStage3;noRpowerclaim',model=pin('scripts/m103_1187_models.py'),decoder=[pin('scripts/m103_1187_engine.py'),pin('scripts/m103_1187_solver.py'),pin('scripts/m103_1187_cp.py'),pin('scripts/m103_1187_native.cpp')],ladder='Perlistedrung2freshplants2nulls600swithnoplantearlystop;nextcohortmustfitbeforeStage3deadline;allwithLstargated',rule='NoA3barwaiver;nearestselectionpermitsdiagnosticcribladderasexplicitlydirectedbyowner.'))
 write(G/'ladder_spec.json',dict(names=selected,rungs=['C24','C12','C8']));clock('stage2_complete');checkpoint('stage2 completed admission census and frozen nearest diagnostic decoders')
if __name__=='__main__':main()
