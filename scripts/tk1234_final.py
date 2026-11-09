"""Final serial audits and owner-loop closeout; no new recovery fit."""
from tk1234_common import *
def main():
    from tk1234_audit import resource,pins,keys,manifest
    from tk1234_report import report
    from tk1234_ledger import update
    clock('final_closeout_start',True);resource();pins();keys()
    # Preserve the first replay receipt for the explicit helper-overlap audit.
    destination='generated/tk1234/reproduction_final';attempt=1
    while (ROOT/destination).exists():
        attempt+=1;destination=f'generated/tk1234/reproduction_final_v{attempt}'
    subprocess.run([PY,'-B','scripts/tk1234_reproduce.py','--destination',destination,'--receipt','INPUT_REPRODUCTION_FINAL1234'],check=True,timeout=300)
    plants=[json.loads(s) for s in (R/'PLANTS1234.jsonl').read_text().splitlines()];assert not any(p['role']=='gate' for p in plants)
    panels=[read(p) for p in sorted(R.glob('OPEN_PANEL_*_1234.json'))];powers=[dict(version=d['version'],rung=d['rung'],solved=d['solved'],cap=d['cap']) for d in panels if d['passed']]
    dump('CONDITIONAL_STATUS1234',dict(utc=utc(),frozen_L_star=read(R/'STAGE2_1234.json')['L_star'],later_powered_panels=powers,owner_gate_calls=0,Eye_calls=0,Eye_menu_calls=0,Eye_bytes_read_or_hashed=0,readable_Eye=False,job_submitted=False,gate_books_unused=True,scope='All required actual-input calls remain conditional on successful fresh recovery power and a separately frozen owner gate; the current records authorize none. Known-text-only power cannot authorize an Eye call.'))
    report('final');update('final');manifest();resource()
    dump('FINAL1234',dict(utc=utc(),charged_awake_seconds=clock('final_science_done'),hard_deadline=DEADLINE.isoformat(),readable_Eye=False,Eye_calls=0,owner_gates=0,job_submitted=False,frozen_partial_L_star=read(R/'STAGE2_1234.json')['L_star'],open_panels=[dict(version=p['version'],rung=p['rung'],solved=p['solved'],cap=p['cap']) for p in panels],report=pin(ROOT/'notes/TCKEY_20261109.md'),next='Add short chart/action conflict explanations and backjumping to the parameter-based native TC2solver, then power-test fresh full-size known-plaintext puzzles.'))
    checkpoint('final receipts preservation replay ledger and report',True)
if __name__=='__main__':main()
