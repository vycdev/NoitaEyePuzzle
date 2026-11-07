"""Record completed frozen crib rungs without regrading or new searches."""
from tc1159_common import *

def main():
    clock('stage2_documentation_before');lad=read(R/'LADDER1159.json');assert lad['status']=='COMPLETE'
    rows=lad['rows']+([lad['structured']] if lad.get('structured') else [])
    note=ROOT/'notes/TCDEC3_20261107.md';s=note.read_text();s+='\n## Stage 2 checkpoint\n\n| Rung | Verdict | First-plant seconds | Correct characters |\n|---|---|---:|---|\n'
    for r in rows:
        p=r.get('plants',[]);g=r.get('grades',[])
        s+=f'| {r["rung"]["id"]} | {r["status"]} | {p[0]["seconds"]:.6f} | {g[0].get("correct") if g else "ungraded"} |\n' if p else f'| {r["rung"]["id"]} | {r["status"]} | — | not run |\n'
    s+=f'\nL*={lad["Lstar"]}; opening gate eligible={lad["gate_eligible"]}. Missing correct counts mean no selected plaintext, not zero correct letters. First-plant walls skip each rung\'s second plant and null solves, while retaining all generated inputs/seals. The two free-naming and two structured packets share only the predeclared matched source/action pairs; their generation follows the pushed decoder freeze. No Eye input has been opened or hashed.\n';note.write_text(s)
    diagnoses=[]
    for r in rows:
        for p in r.get('plants',[])+r.get('nulls',[]):
            log=ROOT/p['receipt']['log']['path'];message=log.read_text()[-500:]
            diagnoses.append(dict(name=p['name'],status=p['status'],reason=p['reason'],phase=p.get('progress',{}).get('phase'),nodes=p.get('nodes'),peak_rss_bytes=p['receipt']['peak_rss_bytes'],log=pin(log),message=message))
    write(R/'CAP_DIAGNOSES1159.json',dict(rows=diagnoses,interpretation='An allocation-limit abort is CAPPED and UNKNOWN; preprocessing has no available search decisions. These are diagnostics only, not new grading or a time-to-completion forecast.'))
    ledger=ROOT/'notes/IDEAS.md';s=ledger.read_text();s+='\n\n<!-- STEP1159_STAGE2_CHECKPOINT -->\n| Date / Tier1 / ID | Hypothesis, expected observation and test | Result and scope |\n|---|---|---|\n|2026-11-07 / Tier1 /1159-LADDER-CHECKPOINT|Fresh fixed crib information makes exact TC4 recovery practical.|'+ '; '.join(r['rung']['id']+' '+r['status'] for r in rows)+f'; L*={lad["Lstar"]}. No selected text means no correct-character score. No Eye access. [Report](TCDEC3_20261107.md).|\n';ledger.write_text(s)
    clock('stage2_documentation_checkpoint')

if __name__=='__main__':main()
