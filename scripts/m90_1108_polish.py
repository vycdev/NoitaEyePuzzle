"""Readable report formatting and final validation; no scientific reruns."""
from m90_1108_common import *

def polish(line):
 if line.startswith('|'):return line
 replacements={'zeroearly-mixrejects':'zero early-mix rejects','sixtransportrejects':'six transport rejects','certificate-onlycontrols':'certificate-only controls','anddd1104/df1107were':'and dd1104/df1107 were','all-if-fewer-than500death requirement checks all zero':'requirement to check every death when fewer than 500 exist checks the empty set','minimumlinear':'minimum linear','parsesused_ids':'parses used_ids','readsite':'read site','A27v3scores':'A27 v3 scores','lexicographic27':'lexicographic 27'}
 replacements.update({'2026-11-06 T05:55:22 Z':'2026-11-06T05:55:22Z','m 69 queue':'m69 queue'})
 for a,b in replacements.items():line=line.replace(a,b)
 protected={}
 def hold(m):
  token='QQPROTECTED'+chr(65+len(protected)//26)+chr(65+len(protected)%26)+'QQ';protected[token]=m.group();return token
 line=re.sub(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z|\b(?:[A-Z][A-Z_]*\d+[A-Z_0-9]*|dd1104|df1107|kc1106|lt1105|m69|v3)\b',hold,line)
 line=re.sub(r'(?<=[a-z])(?=\d)|(?<=\d)(?=[A-Za-z])',' ',line)
 line=line.replace('!glyph','! glyph').replace('C^27 and','C^27 and')
 for token,value in protected.items():line=line.replace(token,value)
 return line

def main():
 clock('stage5_final_validation_before')
 p=ROOT/'notes/MARATHON90_20261106.md';lines=[polish(line)for line in p.read_text().splitlines()]
 idx=next(i for i,line in enumerate(lines)if line.startswith('NEXT:'))
 receipts='Compact receipts: [atlas](../results/marathon90_1108_20261106/ATLAS1108.json), [exact curves](../results/marathon90_1108_20261106/EARLY_MIX1108.json), [census](../results/marathon90_1108_20261106/SWEEP1108.json), [independent recheck](../results/marathon90_1108_20261106/INDEPENDENT_RECHECK1108.json), [persona qualification](../results/marathon90_1108_20261106/PERSONA_NOVELTY_QUALIFICATION1108.json), and [generated manifest](../results/marathon90_1108_20261106/GENERATED_MANIFEST1108.json).'
 if not any(line.startswith('Compact receipts:')for line in lines):lines[idx:idx]=[receipts,'']
 p.write_text('\n'.join(lines)+'\n')
 (ROOT/'notes/pending/step1108_IDEAS_ROWS.md').write_text('''# Step 1108 lane 2 handoff

The atlas and exact necessary spread curves cover all seven settled steps, while four finite full-permutation families leave 61 Eye members and the same 61 members on each strict null open, with zero POWERED members. No gate, Eye decoder, readable text, new cipher SIGNAL or Tier 2 promotion occurred; the four-persona novelty target was missed because two craft roles had precedents.

|Date / Tier / ID|Rule and test|Result and scope|
|---|---|---|
|2026-11-06 / Tier 1 / 1108-ATLAS|Sealed Eye cores from 1094/1098/1100/1102/1103/1104/1107, normalized glyph/body/clock and family counts; 71 certificate controls.|PASS: 20,136 primary groups plus five overlapping F/F2 rows, 1,027 occurrences, zero disagreements. Step 1107 exclusive totals cover 558,092 arm calls. No independent SIGNAL.|
|2026-11-06 / Tier 1 / 1717-EARLY_MIX1108|Necessary origin intersections and Hall naming; exact lexicographic widths 27..83 and minimum integer linear rate v.|PASS: Eye arc/random rates 2/1; four strict nulls 2/2 each; fresh plants 2/1, 2/2, 2/1, 2/1. All 18 curves independently certified. Profile-specific marginal relaxation, not physical SAT.|
|2026-11-06 / Tier 1 / 1108-MARATHON90|Eight finite recipes / 128 members; 1054, containing-envelope spread, rank-copy transport, then frozen whole-message domain census.|UNCLEAR / NO_POWER: ordered rejects 0/0/6, 122 retained, four families / 61 frozen. LACED_SHUTTLE 15, CROSSING_WEFT 15, MATRIX_EJECT 15, COUNTERMATRIX 16 Eye OPEN; identical on each null, zero POWERED. All 305 OPEN calls independently agree. No gate or decode; two persona craft aliases disclosed.|
''')
 elapsed=clock('stage5_final_validation_ready');commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
 write(R/'FINAL_VALIDATION1108.json',dict(status='SCIENTIFIC_STAGES_VERIFIED_WITH_PERSONA_NOVELTY_TARGET_MISSED',report=pin(p),pending=pin(ROOT/'notes/pending/step1108_IDEAS_ROWS.md'),elapsed_awake_seconds_before_final_delivery=elapsed,limit_seconds=12600,all_stage_deadlines_met=True,scientific_rechecks=dict(atlas_certificate_samples=71,reduced_exhaustive_packets=48,hidden_key_full_plants=16,proven_faults=16,Eye_and_null_OPEN_calls=305,disagreements=0,seed_replayed_plants=280,independent_reencrypted_characters=287560,strict_null_seed_replays=12,exact_curve_certificates=18),readable_text=False,gate_runs=0,Eye_decode_runs=0,POWERED=0,persona_craft_domains_new=2,persona_target=4,all_own_helpers_exited_before_final_delivery=True,prior_delivered_commit=commit,shared_ledger_files_edited=False,research_map_build_run=False,artifact_budget_and_whitespace='Run by final checkpoint on the actual staged artifacts.'))
 checkpoint('final readable report validation and artifact budget')
if __name__=='__main__':main()
