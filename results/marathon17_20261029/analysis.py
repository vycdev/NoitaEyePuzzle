"""One production decision path, also called by every rehearsal branch."""
from common import *
import stats

def cell(ss):return stats.strata(ss)
def bound(c,t,adjusted=True):
 reasons=[]
 for k,x in c['card']['structure'].items():
  if x['pass'] is not True:reasons.append('floor '+k)
 if c['card']['doubles']:reasons.append('adjacent doubles')
 if not c['S2']['inside']:reasons.append('S2 interval excludes66')
 if c['card']['scalars']['b']['median']<110.904:reasons.append('b median below110.904')
 if t.get('mean_difference') is None or t['mean_difference']<=0:reasons.append('nonpositive E8 shift')
 if t.get('Holm_p' if adjusted else 'p',1)>=.01:reasons.append('E8 p>=.01')
 return dict(pass_binding=not reasons,reasons=reasons)
def pilot(ss):
 cells={a:cell([s for s in ss if s['id']==a and not s['control']]) for a in ARMS+['TB3']};controls={a:cell([s for s in ss if s['id']==a and s['control']]) for a in ARMS+['TB3']};tt=stats.paired(ss);passing=[];checks={}
 for a in ARMS:
  checks[a]=bound(cells[a],tt[a]);
  if checks[a]['pass_binding']:passing.append(a)
 selected=min(passing,key=lambda a:(tt[a]['Holm_p'],-tt[a]['mean_difference'],ARMS.index(a))) if passing else None
 return dict(status='COMPLETE',n=cells['TB3']['n'],cells=cells,controls=controls,paired_tests=tt,binding=checks,passing=passing,selected=selected)
def main(ss,selected):
 cells={a:cell([s for s in ss if s['id']==a and not s['control']]) for a in [selected,'TB3']};controls={a:cell([s for s in ss if s['id']==a and s['control']]) for a in [selected,'TB3']};t=stats.paired(ss,[selected])[selected];check=bound(cells[selected],t,False)
 return dict(status='COMPLETE',n=128,selected=selected,cells=cells,controls=controls,paired_test=t,binding=check,pass_binding=check['pass_binding'])
def route(cap,pil=None,main_result=None):
 if not cap['pass_capability']:return dict(label='CAPABILITY FAIL',pilot='NOT_RUN binding capability stop',main='NOT_RUN binding capability stop',selected=None)
 if pil is None:return dict(label='PENDING',pilot='AUTHORIZED',main='NOT_RUN',selected=None)
 if pil['selected'] is None:return dict(label='NONE',pilot='COMPLETE',main='NOT_RUN binding pilot stop',selected=None)
 if main_result is None:return dict(label='PENDING',pilot='COMPLETE',main='AUTHORIZED',selected=pil['selected'])
 return dict(label='CANDIDATE' if main_result['pass_binding'] else 'SHIFT ONLY',pilot='COMPLETE',main='COMPLETE',selected=pil['selected'])
def csv_export(ss):
 import csv,io
 f=io.StringIO();cols=['id','trial','control','stage','language','b','S2','E8','C6',*MARGINAL_NAMES,'Lmax','run13','onset_corner',*THRESHOLDS]
 w=csv.DictWriter(f,fieldnames=cols);w.writeheader()
 for s in ss:w.writerow({k:s.get(k) for k in cols})
 return f.getvalue()
def finalize(dest,notes,cap,pil,main_result,decision,verification,scores=()):
 dest=Path(dest);notes=Path(notes);dest.mkdir(parents=True,exist_ok=True);notes.parent.mkdir(parents=True,exist_ok=True)
 payloads={'CAPABILITY.json':cap,'PILOT.json':pil or dict(status=decision['pilot'],cells={},paired_tests={}), 'MAIN.json':main_result or dict(status=decision['main'],cells={}), 'DECISION.json':decision,'VALIDATION.json':verification}
 for name,z in payloads.items():(dest/name).write_text(json.dumps(clean(z),indent=2,allow_nan=False)+'\n')
 (dest/'CASES.csv').write_text(csv_export(scores));notes.write_text(report(cap,pil,main_result,decision,verification))
 return payloads

def report(cap,pil,m,d,v):
 cat=read('CATALOG.json');fold=read('LEDGER_FOLD.json');lines=['# Marathon17: late-return mass with concentration — October29,2026','',f'**No readable Eye text appeared or was sought. Label: {d["label"]}.** Synthetic capability/design study only; no Eye read/hash/fit, recovery-gate credit, cipher SIGNAL or family exclusion.','',f'Owner/orchestrator step238, lane2. UTC start{START.isoformat()},3.5-hour cap. One serial worker at inherited nice10, numerical pools1 (a further priority reduction is sandbox-denied). CLOCK.jsonl checks before stages and checkpoints afterward. Only task-owned report/results/pending files changed. No other-clone writes, external posts, login, game, installation, settings/power/event-log access or other-process intervention.','',f'Stage0 snapshot: {fold["new_handoffs"]} handoffs / {fold["new_research_rows"]} rows folded; {fold["deleted_pending"]} deletions. All{len(fold["entries"])} pending paths were explicitly excluded or modified within30minutes. A no-op replay passed; shared ledger/README/map remain unchanged. Stage0 was the specific exception to the generic side-lane rule, but no eligible fold existed. No map build was needed.','',f'Stage1: {cat["count"]} ideas, {cat["scoped_new"]} scoped new, {cat["outside_plain_deck"]} outside plain deck families. Five new reasoning personas: '+', '.join(cat['personas'])+'. All excluded marathon8–16 roles, full ideas, covariance/escape/13-run premises and precise prior overlaps are in CATALOG.json; OVERLAP.json pins the exact complete notes/ledger/map reads. New means a concrete prior not already tested, not a worldwide cipher invention. No subagents.','',f'Pre-draw catalogue SHA256 `{(OUT/"CATALOG.sha256").read_text().strip()}`. The final protocol hash is in protocol.sha256; the capability model was separately pinned before its saved-data calculation. No candidate law was changed after the catalogue seal.','']
 for a in ARMS:
  x=next(x for x in cat['ideas'] if x['id']==a);lines += [f'**{a} — {x["title"]}**: {x["mechanism"]} Escape hypothesis: {x["tradeoff_escape"]}13-run scope: {x["run13"]}','']
 lines+=['All three retain a41/42 reservoir split and a common eight-swap core to compensate for bounded context disturbances. LR4 is a semantic-to-physical reader alias, BC4 a sparse context perturbation, SG4 a hidden S3 gate. Exact key distributions, proof, limits and planning alternative: [theory](../results/marathon17_20261029/theory.md). Four common decoded letters synchronize auxiliary context; equal next semantic inputs then right-compose identical actions, preserving G2=sigma G1. BC4/SG4 fix the whole reader bank in their context factor, and LR4 permutes that bank; legal core conditioning proves no adjacent doubles without a guard. This proves a structural mechanism, not aggregate floor frequencies.','',f'Exhaustive tiny covariance: {read("TINY.json")["commuting_squares"]:,} commuting squares, {read("TINY.json")["exhaustive_context_pair_word_checks"]:,} context-pair/word checks,768 tiny roundtrips,486 legal context/letter checks and36 full S3 products. Tiny SG4 degenerates to S1/S2, explicitly; the algebraic proof covers full S3.','', '## Pre-draw capability and tied scores','', 'Saved229 DP2/GX and saved214 DP2 matched contrasts are fixed planning proxies for BC4/SG4/LR4. No candidate pilot effect is inferred from them. The alternative recenters each noisy paired score difference to expected E8 decrease.10 and S2 increase15, retaining paired noise and EN/FI balance. New S2 and early-return counts are integer stochastic roundings, satisfy saved early/late opportunity caps and define E8 in[0,1]. These are score-level power fixtures, not physical cipher packets.4096 replicates use the actual E8 Holm3 sign-test path, plus a separate S2 Holm3 detection diagnostic. The latter is not added to the scientific binding endpoint. A preliminary continuous-contrast planning preview is disclosed in PLANNING_PREVIEW.json; it selected no candidate and generated no fresh group.','', '| Proxy for arm | Saved actual E8 ties/nonzero | Raw / Holm3 conditional p floor |','|---|---:|---|']
 for a,z in cap.get('actual_tied_floors',{}).items():lines.append(f'| {a} | {z["ties"]}/{z["positive"]+z["negative"]} | {z["attainable_raw_floor"]:.9g} / {z["attainable_Holm3_floor"]:.9g} |')
 lines+=['','These are conditional attainable floors for the fixed observed ties, rather than2^-n regardless of ties. TB3 self-comparisons have32 ties and p floor1. Raw sign-test p-values assume independent groups and exchangeable signs under the no-shift null; exact arithmetic does not prove that assumption for machine priors.','', '| n | Arm proxy | E8 power | S2 power | Joint detections /4096 | Joint power | One-sided95% lower | Mean planted E8 decrease / S2 increase |','|---:|---|---:|---:|---:|---:|---:|---|']
 for n,z in cap.get('by_n',{}).items():
  for a,q in z['arms'].items():lines.append(f'| {n} | {a} | {q["E8_power"]:.6f} | {q["S2_power"]:.6f} | {q["joint_detections"]} | {q["joint_power"]:.6f} | {q["lower95"]:.6f} | {q["mean_E8_decrease"]:.6f} / {q["mean_S2_increase"]:.6f} |')
 lines+=['',f'Capability: **{cap.get("status", "REHEARSAL")}**. Every arm must reach lower95% power≥.80 at32, or64 after escalation. This is a conditional finite saved-proxy planning result; actual bounded-context candidates could have different variance. It is no family exclusion.','',f'## Pilot and main','',f'Pilot: **{d["pilot"]}**. Main: **{d["main"]}**.']
 if pil:
  lines+=['','| Arm | E8 mean decrease | Raw p | Holm3 p | S2 median [95%] | b median | E8 median | Six floors |','|---|---:|---:|---:|---|---:|---:|---|']
  for a in ARMS:
   c=pil['cells'][a];t=pil['paired_tests'][a];lines.append(f'|{a}|{t["mean_difference"]}|{t["p"]}|{t["Holm_p"]}|{c["S2"]["median"]} {c["S2"]["central95"]}|{c["card"]["scalars"]["b"]["median"]}|{c["E8"]["median"]}|'+ '/'.join(str(x['hits'][0]) for x in c['card']['structure'].values())+'|')
 else:lines+=['','No fresh238 pilot source/key groups, pilot shifts/p-values, S2/b/E8 medians, observed structure floors, C6/155 marginals, onset, maximal-run/13-run counts or main results exist. They are NOT_RUN under the binding capability stop, not zero effects or failed physical floors. Saved-data rehearsal fixtures earn zero pilot credit. No literal slots were used, so literal null ranks are not applicable.']
 lines+=['','The pre-registered pilot requires all six floors≥ceil(.1n), zero doubles, S2 central95 containment of66, b median≥110.904 and positive E8 decrease with Holm3 p<.01. Exactly one passing arm may advance, ranked by Holm p, then mean shift, then catalogue order. Main128 requires the same floors, S2/b and single-arm p<.01. Card-v3, cohort-v5 and onset are descriptive; onset is not tested. CANDIDATE/main pass, SHIFT ONLY/pilot pass then main fail, NONE/no pilot pass and CAPABILITY FAIL/power stop are separate rehearsed branches.','', '## Verification, access and delivery','',f'Verification: {v.get("status", "REHEARSAL")}. Detailed physical forward/decoder, independent scalar/155, saved replay, covariance and controller/export checks are in PRECHECK.json, TINY.json and REHEARSAL.json. All finalizer branches were exercised before protocol seal with saved or explicitly edited positive fixtures; none counts as a fresh experiment.','', 'ACCESS.json records exact code, public corpus and saved synthetic packet allowlists; runtime IO and pins are retained. Saved bulk in lane1 was read-only. No broad scratch/results/raw/truth search occurred. The forbidden Finnish fixture and historical Eye answer artifacts were not read, searched or hashed. Copies retain original public-language source controls; nothing was deciphered. The owner98% plus certified-equivalence gate remains unchanged and unpassed. Bulk is ignored under this task\'s generated directory with SHA256/size manifest and exact regeneration instructions. No step229 copy-provenance attribution was performed.','', 'NEXT: Design a paired E8 magnitude test with a saved-data validated power guarantee for a .10 decrease and +15 S2 shift at n64, then freeze it before any new bounded-context pilot.']
 return '\n'.join(lines)+'\n'
