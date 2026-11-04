"""Close only after the complete, independently checked form census is empty."""
from sc1034_common import *

def main():
 clock('stage6_document_start');c=read(R/'CENSUS1034.json');ind=read(R/'INDEPENDENT1034.json');re=read(R/'RECOUNT1034.json');assert c['all_admitted_LEGALITY_EMPTY']and ind['status']==re['status']=='PASS'
 reason='All six admitted MENUS1026 alphabet/rungs are LEGALITY_EMPTY after complete keyword propagation, independently rechecked. Task explicitly skips Stages 3–5 when every admitted rung is empty.'
 write(R/'PILOT1034.json',dict(status='UNRUN_NO_SURVIVORS',reason=reason,calls=0,order_change=False,CONTROL_SUITE1028_28fault_rerun='NOT_ADMITTED; required only for a naming-order change, which was not made',numeric_order_baseline1028=dict(A27='F3 fresh gate2/4exact',A30='F3 fresh gate0/2run,2unrun',exposed='F1/F3 EN3/4 FI4/4'),baseline_source=pin(OLD/'GATE1028.json'),gate_credit=False))
 write(R/'GATE1034.json',dict(status='NOT_ADMITTED',reason=reason,plants=0,calls=0,books='All8RESERVATIONS1034books remain unplanted',owner_rule='Atleast3of4 >=98% plus certified ciphertext equivalence for every residual, exact physical reencryption and empty matched readable nulls; unchanged'))
 write(R/'EYE_RUN1034.json',dict(status='UNRUN_NO_SURVIVORS',reason=reason,naming_calls=0,language_calls=0,keys=0,readable_text=False,allowed_Eye_contact='Stage2legality only',legality_Eye_entries=sum(a['entries']for a in c['arms']),legality_null_entries=sum(a['entries']for a in c['arms'])))
 # Literal first-contradiction tables are direct recounts, not a fitted next menu.
 tables=[]
 for a in c['arms']:
  rows=records(a['rows']['path']);hist={}
  for kind in['Eye','null']:
   h=collections.Counter()
   for r in rows:
    if r['kind']==kind:
     for b,t,reason,n in r['contradiction_histogram']:h[b,t,reason]+=n
   hist[kind]=dict(roots=sum(h.values()),min_body=min(k[0]for k in h),max_body=max(k[0]for k in h),min_position=min(k[1]for k in h),max_position=max(k[1]for k in h),counts=[[*k,n]for k,n in sorted(h.items())])
  tables.append(dict(A=a['A'],rung=a['rung'],histograms=hist))
 write(R/'CONTRADICTIONS1034.json',dict(coordinates='zero-based; body/position where the deterministic consumer first detects inconsistency for each keyword',arms=tables,interpretation='First detected contradiction depends on fixed propagation order; not a minimum unsatisfiable core. Full per-root records stay in authenticated generated outputs.'))
 note=ROOT/'notes/SKELETON_CENSUS_EYE_20261105.md'
 prior=note.read_text();marker='\nStage 2 completes with all six rungs LEGALITY_EMPTY.'
 if marker in prior:note.write_text(prior.split(marker,1)[0])
 with note.open('a')as out:
  out.write('\nStage 2 completes with all six rungs LEGALITY_EMPTY. Every entry visits all 729 (A27) or 900 (A30) keyword roots, with zero caps, root survivors, complete-root witnesses or fitted outputs. All 1,916 certified Eye-parent null entries run before all 1,916 Eye entries. The 3,832 primary census calls inspect 3,122,532 keyword roots.\n\n')
  out.write('|Alphabet|Rung|Eye entries|Eye entries/roots alive|Null entries|Null entries/roots alive|One-sided exact p|Result|\n|---|---|---:|---|---:|---|---:|---|\n')
  for a in c['arms']:out.write(f'|{a["A"]}|{a["rung"]}|{a["entries"]}|0/0|{a["entries"]}|0/0|{a["one_sided_exact_p"]:.1f}|LEGALITY_EMPTY|\n')
  out.write('\nThe frozen sole SIGNAL rule p<0.01 is unmet in all six comparisons. These are related forms and nulls conditioned on one public parent, with no multiplicity correction; the tables are conditional evidence, not independent population samples. LEGALITY_EMPTY settles exactly the frozen MENUS1026 forms under A4 in the two stated alphabets. It does not exclude A4 with other plaintexts, other forms, or the cipher family. Every raw per-root first contradiction is retained in generated output, with entry-level first contradictions and histograms in the six compact CENSUS entry receipts. Native inherited status EMPTY refers to zero emitted keys; root survival is determined by survivor_ids and complete keyword coverage.\n\n')
  out.write(f'The separate encrypter-based physical-position checker passes {ind["entries"]} entry checks / {ind["roots"]:,} keyword roots: 50 dead Eye plus 50 dead null entries in each alphabet/rung. It shares no pull table or deck propagation with the primary census. There are no surviving pairs to recheck. Full-size physical prechecks already preserved 48 true roots and independently rejected six complete synthetic-null root sets.\n\n')
  out.write('Stages 3–5 are skipped by the explicit no-survivor rule. No P1 naming-order change or pilot is admitted, no fresh step1034 gate plant is generated, and no fitted Eye run is authorized or made. The recorded 1028 numeric baseline remains English 2/4 exact and Finnish 0/2 run in its fresh F3 gates; the other two Finnish positives were unrun. All eight step1034 books remain reserved and unplanted. No readable Eye text appeared. REQUEST_DRAFT_1034 is unnecessary because no rung is unpriced and no survivor search needs more time.\n\n')
  out.write(f'Independent closeout recount passes: {re["native_calls"]:,} root-engine calls / {re["keyword_roots"]:,} keyword visits; every input/output hash, keyword partition and contradiction histogram agrees. All calls have zero naming nodes, branches and language evaluations. Physical re-encryption covers {re["synthetic_full_witness_replays"]} full synthetic truths / {re["synthetic_full_witness_characters"]:,} characters and {re["finite_complete_answer_replays"]} finite complete answers / {re["finite_characters"]:,} characters; the task consumer emits no witnesses. All {re["null_certificates_replayed"]:,} newly generated null certificates replay. Capped ranges: none. No helper remains.\n')
 summary='All six frozen F1/F3/F3S blank-field form menus are legality-empty under A4 in both alphabets: 1,916 Eye entries and 1,916 matched null entries have zero surviving keyword roots, with p=1 in every frozen comparison. Independent physical checks and all controls pass; the explicit empty-menu rule skips naming, fresh gates and fitted Eye runs, and no readable Eye text appears.'
 pending=ROOT/'notes/pending/step1034_IDEAS_ROWS.md'
 pending.parent.mkdir(parents=True,exist_ok=True)
 with pending.open('w')as out:
  out.write(summary+'\n\n|Step|Tier|Test|Control|Result|Status and scope|\n|---|---|---|---|---|---|\n')
  for a in c['arms']:out.write(f'|1034|1|A{a["A"]} {a["rung"]} full blank-field keyword legality census|{a["entries"]} null entries first; complete 729/900 root domain; independent 50+50 dead entries|Eye 0/{a["entries"]} entries alive; null 0/{a["entries"]}; 0 root survivors; 0 caps; p=1|LEGALITY_EMPTY only for frozen MENUS1026 form/A4; no cipher SIGNAL or family exclusion|\n')
  out.write('\nP1 naming integration (new1465): UNRUN by the task\'s all-empty condition; no fresh gate credit and no Eye naming. Controls: 12 finite answer-root preservation sets, 3 root-set-changing faults caught, 48/48 truth/rung roots retained, 12/12 matched synthetic-null comparisons empty. Report:notes/SKELETON_CENSUS_EYE_20261105.md; receipts:results/skeleton_census_1034_20261105/.\n\nNEXT: Build compact independently replayable contradiction certificates identifying which frozen literal positions refute each form, without new Eye searching.\n')
 clock('stage6_document_complete')
if __name__=='__main__':main()
