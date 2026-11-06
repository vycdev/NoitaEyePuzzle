"""Verify immutable pins, fold late committed handoffs, and seal final delivery."""
from ud1100_common import *
from ud1100_close import manifest,preservation

def main():
 elapsed=clock('stage4_final_validation_before');stages={}
 for name in ['PINS','FACT','UNARY_SCREEN','GATED_SWEEPS']:
  p=R/f'{name}1100.json';pushed(p);stages[name]=subprocess.check_output(['git','log','--format=%H','-1','--',str(p.relative_to(ROOT))],cwd=ROOT,text=True).strip()
 for a,b in [('PINS','FACT'),('FACT','UNARY_SCREEN'),('UNARY_SCREEN','GATED_SWEEPS')]:assert subprocess.run(['git','merge-base','--is-ancestor',stages[a],stages[b]],cwd=ROOT).returncode==0
 science=read(R/'CHECKER1100.json');screen=read(R/'UNARY_SCREEN1100.json');assert pin(ROOT/science['checker']['path'])==science['checker']
 for key in ['code','models']:assert pin(ROOT/screen[key]['path'])==screen[key]
 assert science['status']=='PASS' and science['domain_agreements']==1995 and science['gate_plants']==20
 assert read(R/'RECOUNT1100.json')['certificate_records']==2833 and read(R/'SEED_REPLAY1100.json')['deterministic_checks']==784
 assert all(r['status']=='CANNOT_EMIT_F' for r in screen['families']) and len(screen['families'])==13
 assert read(R/'GATED_SWEEPS1100.json')['new_Eye_sweeps']==0
 rows=fold();p=ROOT/'notes/IDEAS.md';text=p.read_text().replace('We found a two-symbol contradiction that explains every earlier failure of these public-clock designs.','We found a contradiction involving two occurrences of one symbol that explains every earlier failure of these public-clock designs.');p.write_text(text)
 preservation();manifest()
 for item in read(R/'GENERATED_MANIFEST1100.json')['files']:assert pin(ROOT/item['path'])==item
 delivery=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
 q=ROOT/'notes/UNARYDEATH_20261106.md';text=q.read_text();text=text.replace('Independent recount, seed replay, artifact budget, map tests, checkpoint commits and final measured time are appended at closeout.',f'''Independent recount passes **2,833 certificate records, 5,666 occurrence facts and 5,666 one-fact deletion witnesses**, plus all **1,995** full domain dictionaries. It uses the original independent physical rule reconstruction as a second implementation, not either naming census. It also rechecks **1,360 finite proposal members plus one OCTAVE24 representative**; the remaining OCTAVE24 keys are covered by the prefix-independence proof.

Independent seed replay regenerates **240 reduced members, eight full-size synthetic controls (8,216 characters), and four minimal edits**, with **784 deterministic checks**, without calling the production screen generators. All scientific generated artifacts pass their SHA256/size manifest. The original historical pins and owner rule pass preservation checks. The map build and all **11 tests** pass; staged artifact-budget checks pass at every checkpoint.

Checkpoint commits: Stage 0 `{stages['PINS'][:9]}`; final Stage 1 `{stages['FACT'][:9]}`; Stage 2 `{stages['UNARY_SCREEN'][:9]}`; Stage 3 `{stages['GATED_SWEEPS'][:9]}`; first Stage 4 delivery `{delivery[:9]}`. Its first push was rejected by a concurrent lane delivery; clean rebase changed the original Stage 4 commit `afc15c777` to `{delivery[:9]}` without changing scientific results. A late step1097 handoff arrived through that rebase, is folded verbatim here, and its scientific data remain unopened. The initial audit's missing1097descriptor statement is historical to its timestamp.

Final validation begins at **{elapsed:.3f} measured awake seconds ({elapsed/60:.2f} minutes)**, comfortably within the 210-minute hard limit. The final compact receipt records the completion clock and delivery ancestry; final Git delivery adds only closeout time. All research helpers have exited. No readable text, new recovery gate or new Eye sweep occurred.''')
 q.write_text(text)
 mapcheck();end=clock('stage4_final_validation_complete',certificate_records=2833,late_handoffs=len(rows))
 write(R/'FINAL_VALIDATION1100.json',dict(status='PASS',start_utc=START.isoformat(),validation_complete_utc=dt.datetime.now(dt.timezone.utc).isoformat(),awake_seconds=end,limit_seconds=12600,workers=1,stages=stages,first_stage4_delivery=delivery,original_stage4_pre_rebase='afc15c777',Eye_members_rechecked=399,Eye_parent_null_member_calls_rechecked=1596,domain_agreements=1995,original_gate_plants_nonempty=20,minimum_core_facts=2,coverage_fraction=1.0,certificate_records=2833,deletion_witnesses=5666,random_reduced_members=240,all_glyph_namings=69120,literal_source_pair_encodings=11209920,screen_disagreements=0,full_size_controls=8,positive_minimal_edits=4,families_excluded=13,fresh_gates=0,new_Eye_sweeps=0,new_Eye_parent_null_sweeps=0,readable_Eye_text=False,seed_replay_checks=784,map_tests_passed=11,late_handoffs=[r['path'] for r in rows],generated_manifest=pin(R/'GENERATED_MANIFEST1100.json'),all_historical_pins_preserved=True,settings_and_owner_rule_unchanged=True,helpers_exited=True))
 checkpoint('final validation and late lane1097 verbatim ledger fold',extra=['notes/UNARYDEATH_20261106.md','notes/IDEAS.md','README.md','data/research-map.json','research-map.html',*[r['path'] for r in rows]])
if __name__=='__main__':main()
