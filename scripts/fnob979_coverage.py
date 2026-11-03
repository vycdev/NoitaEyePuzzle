"""Recount completed call coverage and authenticate inherited menu selectors."""
from fnob979_common import *
def main():
 rows=read(R/'PILOT_ROWS.json');tab=read(R/'CELL_TABLE.json');expected=[]
 for rule in RULES:
  for A in [27,30]:
   for pi in range(2):
    for kind,rung in [('plant','1x'),('plant','0x'),('null0','0x'),('null1','0x'),('wrong0','1x'),('wrong1','1x')]:expected.append(f'{rule}_A{A}_{pi}_B131072_{kind}_{rung}')
 ran={f"{r['plant']}_B{r['B']}_{r['kind']}_{r['rung']}"for r in rows};missing=[n for n in expected if n not in ran]
 write(R/'WIDE_COVERAGE.json',dict(baseline_calls=sum(r['B']==16384 for r in rows),completed_wide_calls=sum(r['B']==131072 for r in rows),expected_wide_calls=144,missing_calls=missing,reason='110machine-minute frozen pilot budget: a new complete64second call plus guard cannot fit. Never count unrun calls as solver rejection.',all_completed_calls=len(rows)))
 # The cached width summary closes the pilot before later verification charges.
 end=read(R/'PILOT_END.json')if(R/'PILOT_END.json').exists()else{}
 end.update(machine_seconds=read(R/'PILOT_START.json')['machine_seconds']+tab['pilot_machine_seconds'],pilot_machine_seconds=tab['pilot_machine_seconds'],completed_calls=len(rows),additional_verification_excluded_from_pilot_budget=True)
 write(R/'PILOT_END.json',end)
 if not(R/'TRANSITIVE_INPUT_PINS.json').exists():
  head=read(R/'START.json')['head'];menu=OG/'MENU.json';h=read(OLD/'PILOT_FREEZE.json')['menu_sha256'];assert sha(menu)==h
  files={str(menu.relative_to(ROOT)):dict(sha256=h,pin_basis='menu_sha256 inside972PILOT_FREEZE, itself hashed in979stage0PINS')}
  for rule in RULES:
   for A in [27,30]:
    p=OLD/f'PILOT_{rule}_A{A}.json';rel=str(p.relative_to(ROOT));raw=subprocess.check_output(['git','show',head+':'+rel]);assert hashlib.sha256(raw).hexdigest()==sha(p);files[rel]=dict(sha256=sha(p),pin_basis='Tracked exact bytes in979START pre-pilot Git commit',prepilot_commit=head)
  write(R/'TRANSITIVE_INPUT_PINS.json',dict(files=files,checked_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),timing='Explicit transitive identity verification; original979did this during widening. No menu selection or solver change.'))
 for rel,x in read(R/'TRANSITIVE_INPUT_PINS.json')['files'].items():assert sha(ROOT/rel)==x['sha256']
 print(canon(dict(completed=len(rows),wider=sum(r['B']==131072 for r in rows),unrun=len(missing))))
if __name__=='__main__':main()
