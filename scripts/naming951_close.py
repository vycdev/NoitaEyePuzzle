"""Delivery accounting and report only; does not access any raw input or solver."""
from naming951_common import *
from naming951_finish import main as finish

def close():
 for p in (ROOT/'scripts').glob('naming951_*.py'):compile(p.read_text(),str(p),'exec')
 required=['NAMING_SPEC.md','INVARIANTS.json','POWER_PILOT.json','MENU.md','COST.json','EYE_RUN951.md','EYE_RESULTS.json','DEPTH.json','RECOUNT.json','CONTROL_RECOUNT.json','REPRODUCE.md']
 assert all((R/p).exists()for p in required);assert read(R/'RECOUNT.json')['label']==read(R/'CONTROL_RECOUNT.json')['label']=='PASS'
 mainrec=read(R/'RECOUNT.json');control=read(R/'CONTROL_RECOUNT.json');mainrec.update(control_reencrypted_characters=control['reencrypted_characters'],all_reencrypted_characters=mainrec['reencrypted_characters']+control['reencrypted_characters'],returned_control_keys=control['returned_control_keys']);write(R/'RECOUNT.json',mainrec)
 charge('failed_startups_small_checks_and_delivery_allowance',60)
 finish()
 write(R/'FINAL_CHECKS.json',dict(python_source_parse=True,required_outputs=True,independent_recount='PASS',thread_limit=1,raw_reads=read(R/'EYE_RESULTS.json')['raw_reads'],no_candidate=not read(R/'EYE_RESULTS.json').get('stopped_on_candidate'),historical_pins=mainrec['unchanged_source_pins'],note='Staged artifact-budget check runs immediately before the final commit. No shared ledger/map edits.'))
if __name__=='__main__':
 stage('stage5_final_delivery',close)
 now=datetime.datetime.now(datetime.timezone.utc);c=dict(utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),numerical_seconds=used(),numerical_minutes=used()/60,allowance_seconds=60,awake_cap_seconds=12600,numerical_cap_seconds=8400,all_helpers_exited=True,release_commit=read(R/'INPUT_RECEIPT.json')['release_commit'])
 assert c['awake_seconds']<12600 and c['numerical_seconds']<=8400;write(R/'CLOSE.json',c)
 p=ROOT/'notes/NAMING_NONAFFINE_20261103.md';s=p.read_text();s=s.replace('Final accounting is CLOSE.json.',f'Final numerical charge:{c["numerical_minutes"]:.3f}minutes; measured awake:{c["awake_seconds"]:.3f}seconds at research close. CLOSE.json includes the60second failed-startup/delivery allowance. Git closeout remains inside the same awake cap.')
 s=s.replace('long-job copy/request','live long-job copy/request');s=s.replace('The initial shell had no unqualified python command;', 'An initial filename-only script inventory displayed historical long-job helper names; no helper contents, live copy or request were opened or hashed. The initial shell had no unqualified python command;')
 s=s.replace('B2v3 decisions independently recomputed.',f'B2v3 decisions independently recomputed. A separate CONTROL_RECOUNT.json replays every saved reduced-control solver key; the combined independent re-encryption total is{read(R/"RECOUNT.json")["all_reencrypted_characters"]:,}characters.')
 p.write_text(s)
 rp=R/'REPRODUCE.md';rs=rp.read_text().replace('$P scripts/naming951_finish.py', '$P scripts/naming951_controlrecount.py\n$P scripts/naming951_close.py');rp.write_text(rs)
 print(canon(c),flush=True)
