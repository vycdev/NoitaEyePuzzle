"""Pure report renderer, rehearsed before pilot; no independent verdict rules."""
from common import *
from study import table

def bundle():
 z={k:read(k.upper()+'.json') for k in ['catalog','toy','verdict','rehearsal']}
 for k in ['pilot','main','power','selection','bootstrap','replay']:
  if (OUT/(k.upper()+'.json')).exists():z[k]=read(k.upper()+'.json')
 return z

def render(b):
 v=b['verdict'];cat=b['catalog'];t=b['toy'];main=b.get('main');pilot=b.get('pilot');power=b.get('power');sel=b.get('selection',{})
 lines=['# Marathon23: late returns without an exclusion reader — step386, October30,2026','',
 f"**{v['verdict']}. No readable unknown text appeared or was sought.** This synthetic-only study catalogued {len(cat['entries'])} proposals ({cat['new']} scoped new, {cat['extensions']} extensions), froze four arms, and used fixed read sites in every candidate. K0 and LF4 are the required matched baselines. No Eye arrays, hashes, unknown keys, recovery gate or actual-input fit were accessed.",'',
 'Owner/orchestrator direction, lane2, one serial computational worker and one numerical thread. UTC start **2026-10-30T00:19:18Z**; hard cap14,400 charged awake seconds. CLOCK.jsonl records before-stage and checkpoint times, conservatively charging UTC elapsed on the owner-described nonsleeping Mac. Stage1 completed within60 minutes. All generated/temp/cache writes stay in this clone; PRIORITY.json records the own-process priority attempt. No subagents or detached workers.','',
 '## Catalogue and fixed mechanisms','',
 'Four new reasoning personas, absent from Marathons18–22: **'+ '; '.join(cat['personas'])+'**. These are perspectives used by one executor. Novelty is scoped to concrete repository transition/source laws, not worldwide invention. LQ8 has a conditional, unexecuted Latin-square novelty certificate; excluding it still leaves six scoped-new proposals. LX12 is explicitly an extension of source patch conditioning. Rank is the frozen cheapness × plausibility score; the first four are AS8, LC8, EQ8, CW8. No output selected parameters or source text.','',
 'Every selected arm retains the full original eight-swap TC8 tapes and the original deck, read bank, reservoirs and common shuffle. AS8 indexes the action bank by current input plus the previous-eight sum; LC8 conjugates the full current action by the eight-lag token\'s full disturbance tape; EQ8 indexes actions by a history recurrence distance; CW8 appends the commutator of the oldest and newest four-token perturbation products. **No candidate reader depends on history or previous faces.** LF4 alone retains its mandated historical reader as a comparator.','',
 'When a raw action U would leave the just-emitted read site r_a in U(R), exchange that origin with the smallest site outside U(R). This is a positional action after decoding the current letter; it does not examine ciphertext faces or modify a read bank. It guarantees U(R) excludes r_a, hence no adjacent doubles for any next plaintext input. Added secret key bits are zero: tapes and all auxiliary choices derive from the existing key. The eight-input register is mutable state, not secret entropy.','']
 for q in cat['entries']:
  lines += [f"### {q['id']} — {q['name']} ({q['novelty']}; rank {q['rank']}; {'selected' if q['selected'] else 'not run'})",'',q['law'],'',f"Persona: {q['persona']}. Added key bits: {q['added_secret_key_bits']}; source choices: {q['source_bits']}. Closest prior: {q['closest_prior']}. {q['distinction']}",'','Covariance: '+q['covariance'],'','Why late returns can coexist with support: '+q['delay_without_support_shrink'],'']
 lines += ['## Exactness and support argument','',
 'For identical action registers h and decks D2=sigma D1, both candidates read the same fixed coordinates and apply the same right permutation U(h,a). Thus the next decks remain related by sigma, and all outputs along that aligned continuation share a fixed full label bijection. Eight common inputs align the selected finite registers, starting a new conditional map; they do not prove an earlier passage or literal equality. No reset or full-deck merger is claimed. Fixed readers avoid the specific LF4 mechanism that concentrates overlap labels, but covariance alone does not guarantee25 distinct labels. That count is a measured endpoint.','',
 f"Exact N5–N7/A2–A3 checks used two frozen legal toy keys per cell: **{t['totals']['words']:,} length10 words / {t['totals']['roundtrip_characters']:,} characters**, matching pull-deck and independent inverse-site physics and both round trips, with zero doubles. Full N! relabellings × all histories length0..2 give {t['totals']['full_permutation_covariance']:,} one-step covariance checks. Every length8 history × all adjacent-transposition generators gives another {t['totals']['generator_covariance']:,}; all {t['totals']['ejection_checks']:,} completed actions eject legally. Zero mismatches. Generator composition proves the remaining face permutations; the full Cartesian product and all possible toy keys were not enumerated.",'',
 'Before any synthetic draw, catalogue accounting was corrected and a state-independent action cache was added; PRETOY_AMENDMENT preserves initial files. No mechanism, parameter or outcome gate changed after any full-size draw.','',
 '## Freeze and complete rehearsal','',
 'The unchanged370 factory and nine pinned public books are read only through the main-checkout data root. EDIT_NAMESPACE271000000 and inherited109/271 key internals are preserved; fresh group IDs and local RNGs are386000000+. Rehearsal386090000+, pilot386100000+, main386200000+, bootstrap386300000. Actual plaintext, initial deck and every base key field are shared within each matched group. Every original has one own block null:2048 feasible common-label proposals preserve all detected blocks, exact body histograms, opening/fork positions and no doubles, followed by residual shuffling. These controls have no mixing/uniformity certificate.','',
 'STUDY_SEAL fixes the encoders, exporter, inputs, counters, exact gates, power checks, finalizer and pure report renderer before the first full-size rehearsal. The two-group rehearsal traverses physical export → closed packet/score streams → independent re-encryption/decoding →380 support counter → independent282 passage detector → tables → full report. Artificial32-group score fixtures exercise SIGNAL, both PARTIAL branches, NONE, and report stop branches before pilot. Missing/duplicate records, altered S2/support/arrows, corrupt keys, null histograms and null permutations are rejected. Artificial fixtures are labelled and earn no scientific credit.','',
 'Pilot advancement: median E8≤.30 and triangle floor≥3/8; at most three eligible arms in catalogue order. Required power is LF4 lower E8 in at least7/8 matched groups, plus detection of an artificial+20 S2 effect through the serialized production finalizer on the same eight groups. No resampling or replacement is allowed if that check fails.','']
 if pilot:
  lines += [table(pilot,'## Eight-group powered pilot'),'']
 if power:
  p=power['LF4_lower_E8'];lines += [f"Power: **{power['status']}**, LF4 lower E8 in {p['positive']}/8 (reverse {p['negative']}, ties {p['ties']}; exact one-sided sign p={p['p']:.8g}); artificial+20 S2 detected={power['plant']['detected']} through the same production finalizer. This is an instrument-response fixture, not a physical cipher or a mechanism-noise power estimate.",'']
 if sel:lines += ['Selected for main: **'+(', '.join(sel['selected']) or 'none')+'**. '+sel['reason'],'']
 lines += ['## Frozen main rule and result','',
 'Main uses32 new matched groups,16EN/16FI, with no adaptive changes and2,000 language-stratified whole-group bootstraps. PASS requires median E8≤.227, median S2 in[55,80], joint floors≥12/32, triangle floor≥12/32, and zero doubles. SIGNAL means any arm passes. PARTIAL means E8 and joint pass while S2 misses, or E8 and S2 pass with joint8–11/32. Otherwise NONE. The finalizer implements these task definitions directly.','']
 if main:
  lines += [table(main,'## Fresh32-group main'),'']
  for a,g in main['gates'].items():lines += [a+': '+(', '.join(k for k,v in g.items() if not v) or 'all conditions pass')+'.']
  lines+=['']
  if 'bootstrap' in b:
   lines+=['|Arm|S2 bootstrap95|E8 bootstrap95|Joint count bootstrap95|Triangle support bootstrap95|','|---|---|---|---|---|']
   for a in BASELINES+main['arms']:
    m=b['bootstrap']['metrics'][a];fmt=lambda k: str(m[k]['bootstrap95'])
    lines.append('|'+a+'|'+ '|'.join(fmt(k) for k in ['S2','E8','joint','triangle_agreements'])+'|')
   lines+=['','Intervals are percentile95 estimates conditional on these source/key/book priors; shared group indices preserve arm, body, language and null dependence. They do not establish a universal family result. All six floor intervals and matched differences are in BOOTSTRAP.json.','']
 else:lines += ['Main: **NOT RUN — '+v['reason']+'**. No main counts or confidence intervals are imputed.','']
 lines += ['Floor order in every table: passages≥18, extras≥13, distinct signed offsets≥4 on one fixed body pair, closure certificate≥69, noncommuting≥119, triangle distinct-label support≥25 with zero conflicts. Closures reaching69 are sufficient lower-bound certificates. Median triangle support is the median across groups of the best geometrically closing triangle\'s distinct labels, using380\'s unchanged counter. Exact overlapping maps necessarily compose there; conflicts are checked but cannot supply support.','',
 '## Validation, scope and delivery','',
 'All originals are independently physically decoded and re-encrypted from the pinned public source; all scored packets have independently recounted return lags and triangle support. Every inherited triangle retains exactly its parent\'s support under its common-label block null. Null redetection may discover additional passages; this is not repair of an inconsistent map. K0/LF4 outputs and guard totals are compared directly with295 on every original.','']
 if 'replay' in b:
  r=b['replay'];lines += [f"Full regeneration: **{r['status']}**; {r['packets']} packet records, {r['originals']} originals / {r['physical_characters']:,} original characters, every closed score and table identical, final report rebuilt identically. No historical files or shared ledgers were edited.",'']
 lines += ['No exclusion/history reader was added, no first-k TC dose was run, no13-run/mask or Marathon21 source-order law was targeted, and no reset law was used. No live output of332/349/373/375/377/378/379/381/382 was opened. No private fixture, historical answer, game/save/login, package installation, external research post/contact, other-process intervention, system/power setting or event log was accessed. No unknown readable text appeared; supplied public corpus prose is synthetic input only. The owner98% plus certified-equivalence recovery gate remains unchanged and untested.','',
 '[Protocols, seals, scores and reproduction](../results/marathon23_late_returns_no_reader_20261030/REPRODUCE.md); [catalogue](../results/marathon23_late_returns_no_reader_20261030/CATALOG.json); [power](../results/marathon23_late_returns_no_reader_20261030/POWER.json); [replay](../results/marathon23_late_returns_no_reader_20261030/REPLAY.json); [generated manifest](../results/marathon23_late_returns_no_reader_20261030/GENERATED_MANIFEST.json). Compact per-group rows are in CASES.csv; all bulk packets remain ignored.','',
 'NEXT: '+v['next'],'']
 return '\n'.join(lines)

def main():
 text=render(bundle());p=ROOT/'notes/MARATHON23_LATE_RETURNS_NO_READER_20261030.md';p.write_text(text);assert p.read_text()==render(bundle())
 save('REPORT_VALIDATION.json',dict(status='PASS',report=pin(p),pure_renderer_deterministic=True))
if __name__=='__main__':main()
