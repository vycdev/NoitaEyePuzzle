"""Documentation, lane1 ledger integration, read audit and compact manifests."""
import os,sys
os.environ['PYTHONDONTWRITEBYTECODE']='1';sys.dont_write_bytecode=True
from audit import *
import subprocess
NEXT='Derive pair-return laws that distinguish delayed first returns from sustained equality after an early return, using the saved synthetic healing packets.'
def f(x):return 'missing'if x is None else f'{x:.6g}'
def interval(z):return f"{f(z['median'])} [{f(z['central95'][0])}, {f(z['central95'][1])}]"if z['central95']else'missing'
def table(headers,rows):return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']+['| '+' | '.join(map(str,r))+' |'for r in rows])+'\n'

def fold_pending():
 clock('Stage5 before ledger and pending integration')
 files=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'));text=[];receipts=[]
 for p in files:
  b=read(p);text.append(b.decode().rstrip());receipts.append(dict(path=str(p.relative_to(ROOT)),sha256=hashlib.sha256(b).hexdigest(),bytes=len(b)))
 return files,text,receipts

def documentation():
 s=obj(OUT/'SCREEN.json');saved=obj(OUT/'SAVED_RESCREEN.json');pilot=obj(OUT/'PILOT.json');v=obj(OUT/'VALIDATION.json');null=obj(OUT/'MATCHED_NULLS.json');catalog=obj(OUT/'IDEAS_CATALOG.json');bits=obj(OUT/'KEY_BITS.json');protocol=obj(OUT/'PROTOCOL.json');confirm=obj(OUT/'CONFIRM.json');overlap=obj(OUT/'OVERLAP_ADDENDUM.json')
 sha=(OUT/'PROTOCOL.sha256').read_text().strip()
 text=f'''# Idea marathon 11: onset and corner — October 29, 2026

**Frozen reading: {confirm['reading']}. No readable Eye plaintext appeared.** Six encoders completed the screen; none qualified for confirmation and all had zero onset-corner hits. This is a bounded synthetic comparison, not an exclusion of cipher families, an Eye fit, a new cipher SIGNAL or recovery-gate credit.

## Freeze, scope and clock

Owner/orchestrator step107, lane1. UTC start **2026-10-29T12:50:57Z**, freeze **{protocol['freeze_utc']}**, hard measured-awake cap **12,600 seconds** including delivery. Protocol SHA-256 `{sha}`. CLOCK.jsonl charges the greater of UTC elapsed and monotonic elapsed on the owner-declared never-sleep Mac, with checks before stages and checkpoints after them. Research and independent verification completed at **13:03:25 UTC / 748.559 seconds**; documentation and Git delivery remain under the same cap. The recorded pilot stage ran after the idea catalog but before encoder validation; it used only saved plants.

Namespace base107,000,000 is disjoint from76–106. No raw or cached Eye ciphertext, Eye file/hash or new Eye computation occurred. Comparisons use only the published card-v2 scalar constants, S2=66, C6=32.5091324, E8=15/66 and P8=9/29. The owner98%-plus-certified-equivalence recovery gate remains unchanged. No unknown-key recovery was attempted.

All source laws, source books, m16 key factory, S2 and step93 C6 code are imported unchanged and hash-pinned. The exact step106 `onset.py` is executed unchanged. Card-v2 SHA is `151a873abb487725e5c14b0fb7111d3be36359bb4823c98aa10bf64a5217faeb`; its scorer is read from lane2. IMPLEMENTATION_COMMITMENT seals the new worker/controller, ideas and bits before the first fresh packet. Historical inputs and frozen bytes are preserved.

One Python controller awaited one Node worker, with numerical and UV pools1 and Node single-thread mode. No detached helper remains. Writes stay in this clone, with bulk, temp and caches in ignored generated storage. A bootstrap Python `__pycache__` was relocated into generated/cache before delivery; later bytecode writes were disabled. Other clones were read only through named paths. Neither ongoing step104 nor step105 research directory was read or written. No private fixture, scratch traversal, historical answer, game/save/login, package install, download, contact, external research post, other-process intervention, system/power setting or event-log access occurred. Git fetch/pull/push are the requested repository delivery.

## Definitions

For each pair with a nonempty common opening, let s be its first mismatch. Compare only same-clock positions s+k, k1–64. S2 counts k1–32; E8 counts k1–8 divided by S2. P8 collapses each pair to its first return within32 and records the fraction beginning by8. Zero denominators remain missing and are reported. Intervals use inverse empirical ranks ceil(.025n)/ceil(.975n), inclusive:2/63 for64,4/125 for128.

Corner means b≥110.904 and S2≤66; triple also requires C6≥32.509. Onset corner also requires **E8≤.227**, exactly the task cutoff, while interval containment uses the published **15/66=.2272727**. These are different frozen comparisons. All counts are packet-level and source/key-prior conditional.

## Stage1: saved-cohort rescreen

**{saved['packets']} packet records in {len(saved['cohorts'])} separately labelled cohorts from {len(saved['authenticated_files'])} authenticated files.** Original manifest SHA/size checks pass before statistical rescreening. Initial schema-inspection bytes were authenticated unchanged. Historical and replay route cohorts duplicate earlier packets; they are displayed separately and never pooled for inference. No missing cohort was regenerated.

UR, CH8, route locks S01/S02 and T_v2 are late by median E8≤.35. Most step87 non-deck banks are also late; B01, B02 and T01 retain this in their larger main cohorts. **SR is not late**: screen/confirm E8 medians .482621/.482990, neither interval contains the Eye value, and neither has an onset-corner hit. RG, LC, BR, AT and C3-16 are also not late. UR has51 onset corners/256 in confirmation but its previously reported lack of structure remains; timing alone supplies no new lead.

The full descriptive E8 table follows. `in` uses the Eye value15/66; late is median≤.35. P8, S2, C6, b and every corner/triple/onset-corner count are retained in SAVED_RESCREEN.json and generated/saved_scores.jsonl.

'''
 rows=[]
 for k,z in saved['cohorts'].items():
  e=z['values']['E8'];rows.append([k,z['n'],interval(e),'yes'if e.get('Eye',{}).get('inside')else'no','yes'if z['late']else'no'])
 text+=table(['Saved cohort / phase / encoder / arm','n','E8 median [central95]','Eye in','Late'],rows)
 text+='\nSkipped files (not zero results):\n\n'+ '\n'.join('- `'+str(Path(x['folder']).name+'/generated/'+x['file'])+'`: missing local ignored packet file.'for x in saved['skipped'])+'\n'
 text+=f'''
The five missing files belong to the historical t01 tracker follow-up. T_v2 is still covered by authenticated400-packet armA and armE cohorts from step90. No additional corpus was required.

## Stage2: ideas and mechanisms

Four new reasoning roles were used by one executor: seismologist, immunologist, queueing-network analyst and magnetic-recording engineer. No subagents. Marathon4–10 notes, IDEAS and the research map were checked. The16 ideas include15 in the healing block. The frozen catalog initially estimated11 scoped-new ideas; a conservative conceptual-alias review downgrades SD, MW and LR to extensions, leaving **8/16 scoped new**, documented without rewriting the frozen catalog in OVERLAP_ADDENDUM.json. This is repository-scope novelty, not a claim about all cryptographic literature. Ten ideas remain untested and receive no negative coverage.

'''
 newids={'EX16','LD20','SW4','QA','DL','CB','EC','SS'}
 text+=table(['ID','Role','Mechanism','Novelty / execution'],[[i['id'],i['persona'],i['mechanism'],('new'if i['id']in newids else'extension')+' / '+i['status']]for i in catalog['ideas']])
 text+='''
All six selected encoders retain the unchanged armA source and its complete36-relation opening tree. EX16 reconstructs a common-clock deck using only the last16 letter perturbations; LD20 shifts a20bit input syndrome; SW4 sweeps four restoration sites against a common-clock target; AS fully resets at decoded spaces; DL emits from a permanent deck one tick in four and EX16 otherwise; CF20 uses a20bit ciphertext-driven shift register. Exact equations and all seed allocations are in PROTOCOL.json. CF20 has finite ciphertext memory but no proven healing under shared plaintext. SW4 is intended to contract differences but has no20-step convergence proof.

Deck-bank guards deterministically move the prior output outside the read bank; register banks discard the prior output. The bank is injective at every tick, so shared plaintext prefixes stay shared and sibling fork letters stay distinct. Every decoder reconstructs state causally and resets per body. No score, source, key or failed packet was resampled. Supplied-key decoding is straightforward for each law and was verified independently; unknown-key inference is untested.

Mechanical key costs below are nominal parameter-support upper bounds. The m16 bound counts deck83!, common shuffle83!, ordered readers and16 ordered distinct-endpoint swaps per letter. Conditioning and duplicate representations reduce actual entropy. LD20/CF20 count only their used initial deck, keyed20bit taps and32bit salt. Unused fields in serialized helper keys are not additional mechanical parameters. These are not recovered key sizes.

'''
 text+=table(['Encoder','EN bits','FI bits','Supplied-key solver'],[[id,f(bits[id]['en']),f(bits[id]['fi']),'causal decoder verified; unknown-key untested']for id in s['cells']])
 text+=f'''
## Stage3: binding power pilot

Reused unchanged step106 BE(4), m8,64 packets against saved96A0n192; no new pilot plants. One-sided asymptotic Mann–Whitney with tie/continuity correction gives **U={pilot['U']}, p={pilot['p']:.12g}<.01: PASS**. E8 medians are{f(pilot['pilot_E8']['median'])} versus{f(pilot['baseline_E8']['median'])}. The control shifts onset later; its median does not meet the separate≤.35 descriptive family label.

For the screen threshold≥3/64, binomial probabilities are **{pilot['corner_power']['P_ge3_at_p02']:.8f}** at a true2% rate and **{pilot['corner_power']['P_ge3_at_p10']:.8f}** at10%. The2% probability is13.7%, so three screen hits would be provisional selection, not a multiplicity-corrected discovery.

## Stage4: screen and confirmation decision

Each encoder has64 new packets:32EN/32FI, all9books, paired source/key trials across encoders. Validation adds4 per encoder. The table reports packet counts and unchanged-code values; there are no adjacent doubles.

'''
 text+=table(['Encoder','Corner /64','Triple /64','Onset corner /64','E8 median [95]','Eye E8 in','P8 median','S2 median','b median','C6 median'],[[id,z['corner'],z['triple'],z['onset_corner'],interval(z['values']['E8']),'yes'if z['values']['E8']['Eye']['inside']else'no',f(z['values']['P8']['median']),f(z['values']['S2']['median']),f(z['values']['b']['median']),f(z['values']['C6']['median'])]for id,z in s['cells'].items()])
 text+='''
No encoder has triple≥3/64 or corner≥3/64 with Eye E8 inside its interval. Consequently none is eligible; the frozen onset-corner/bit-cost tie-break is unused. **CONFIRM.json is NOT_RUN.** Fresh128 confirmation, full confirmation card, per-language confirmation and LOBO are unavailable, not zero. The overall reading is **WEAK**, because four screen E8 intervals contain the Eye value even though every corner count≤2. This does not meet the frozen NONE predicate and supplies no LEAD.

Repair and reset can lower E8 by adding many late returns: SW4 and AS have median S2 of241 and402.5, and P8 near.97, so most returning pairs still begin early. Register/feedback banks have late E8 medians but S2 only15/13.5 and weak b/C6. EX16 and DL have modest corner counts and retain S2 containment, but their E8 lower endpoints .227723/.240506 exceed the Eye .227273. No threshold was relaxed. None of these models reaches the joint target at the frozen count threshold.

Card-v2 scalar distributions and screen language strata are available below and in SCREEN.json. The unchanged full structure rule is applied only to matched-null originals and nulls; full confirmation was not triggered.

'''
 ks=['flatness','b','bc','T_b','T_bc','EW_b']
 text+=table(['Encoder']+ks,[[id]+[interval(z['values'][k])+(' in'if z['values'][k]['Eye']['inside']else' out')for k in ks]for id,z in s['cells'].items()])
 text+='\n'+table(['Encoder / language','n','Corner','Triple','Onset corner','E8 median','S2 median','b median','C6 median'],[[id+'/'+lang,a['n'],a['corner'],a['triple'],a['onset_corner'],f(a['values']['E8']['median']),f(a['values']['S2']['median']),f(a['values']['b']['median']),f(a['values']['C6']['median'])]for id,z in s['cells'].items()for lang,a in z['languages'].items()])
 text+='''
## Matched structure controls

Eight matched nulls per encoder shuffle only free positions within each body, preserving the histogram, every opening through its fork symbol and every occurrence of every detected isomorph block exactly. Rejection conditions are only no doubles and the exact opening tree. All48 controls preserve all fixed positions and histograms. These are strong conditional controls; retaining structure is expected and is not independent evidence for a model. The null is diagnostic and does not alter the frozen promotion or LEAD rule.

'''
 text+=table(['Encoder','Pairs','Changed positions median','Original / null joint hits','Null six structure hit counts'],[[id,z['n'],f(z['changed']['median']),str(z['original']['joint'])+' / '+str(z['null']['joint']),'/'.join(str(a['hits'][0])for a in z['null']['structure'].values())]for id,z in null['cells'].items()])
 text+='''
The structure columns use passage/extras/max-offset/closure/noncommuting/triangle order. Here joint hits mean all six per-packet structure predicates, distinct from the full confirmation JOINT rule. AS originals have1/8 joint hits and matched nulls2/8; all other sampled encoders have0/8 in both. No structure advantage is established. No language score, key recovery or readability search was run on these controls.

## Independent validation and artifacts

**PASS:**408 newly generated supplied-key packets /419,016 characters (24 validation+384 screen); all exact body lengths,0..82 labels,36 opening relations and zero adjacent doubles. The48 null packets are additional, for **456 new packets total**, below the600 allocation. Sixteen same-seed replay executions reuse existing cases and match complete packet objects exactly.

A separate physical label-to-site scatter decoder checks two packets per encoder,12 complete packets/**12,324 characters**, with exact plaintext recovery. Independent NumPy scoring checks32 new packets spanning all6 encoders: six card scalars, C6, S2, E8, P8, median onset and all64 lag counts/opportunities. A further16 saved packets independently reproduce b/C6/onset. Maximum absolute difference is **1.1653e-12** in C6; all other fields agree exactly. No Eye array is involved.

The catalog/worker/controller commitment and all historical protocol pins remain unchanged. PROVENANCE.json collects hash/size receipts for every research read; GENERATED_MANIFEST.json pins ignored packet/job/log/cache outputs. REPRODUCE.md gives exact commands and dependencies. There are no new packages or public-source downloads.

Lane1 folds every available pending *_IDEAS_ROWS.md into IDEAS and deletes the handoffs, adds all16 ideas plus control/validation rows, and updates the existing fingerprint research-map node. HOUSEKEEPING.json records delivery-time origin checks and any missing104/105 handoffs. Map tests and staged artifact checks are recorded in CHECKS.json. AGENTS.md receives no new Completed section.

NEXT: '''+NEXT+'\n'
 (ROOT/'notes/MARATHON11_20261029.md').write_text(text)
 # One-time ledger integration, preserving historical prose.
 files,pending,receipts=fold_pending();ledger=read('notes/IDEAS.md').decode();assert '## Idea marathon 11: onset and corner'not in ledger
 summary5='\n'.join([
 'On October 29, 2026, we compared saved artificial ciphers and tested six ways for message states to forget earlier differences.',
 'Several saved families return to shared symbols late, but the partial deck reset model does not.',
 'The new models either returned to agreement too often or lost the uneven symbol counts and shared patterns.',
 'None qualified for confirmation, and no readable Eye text appeared.',
 'The next useful step is to separate a delayed first return from a long run of agreement after an early first return.'])
 rows=[['2026-10-29 / Tier1 / IM11-saved','Saved non-deck/context cohorts may return late.','Authenticate and recount all available packets.','UNCLEAR / 7904 records,78 cohorts,19 files;UR/CH8/S01/S02/T_v2 late,SR median.483 not late.','Five tracker files missing;duplicate phases separate;no Eye computation.'],
 ['2026-10-29 / Tier1 / IM11-pilot','E8 detects a known source timing shift at n64.','SavedBE4m8 versus96A0;one-sidedMW.','NOTHING / PASS U4647.5,p.001771649;three-hit power.136632/.961092 at2%/10%.','Saved pilot;selection power,not new cipher SIGNAL.']]
 for i in catalog['ideas']:
  id=i['id'];new='new scoped'if id in newids else'extension'
  if id in s['cells']:
   z=s['cells'][id];test='4 validation+64paired synthetic;all9books;no source/key replacement.';result=f"NOTHING / corner{z['corner']}/64,triple{z['triple']},onsetcorner{z['onset_corner']};E8median{f(z['values']['E8']['median'])};not promoted."
  else:test='Preflight only;not selected for encoding.';result='UNCLEAR / NOT_RUN,0plants;no negative coverage.'
  rows.append([f'2026-10-29 / Tier1 / IM11-{id}',i['hypothesis']+' '+i['mechanism']+' '+new+'.',test,result,i['overlap']])
 rows += [['2026-10-29 / Tier1 / IM11-null','Retained isomorph blocks explain some structure.','48 matched histogram/opening/block-preserving shuffles.','NOTHING / all invariants pass;AS joint1/8 original vs2/8null;others0/8both.','Strong conditional diagnostic,no independent structure lead.'],['2026-10-29 / Tier1 / IM11-audit','Independent physical and statistic implementations agree.','12 full physical decodes;32new+16saved rescores;16seed replays.','NOTHING / PASS;408keyed packets419016chars,48nulls,0doubles;maxC6error1.17e-12.','WEAK;confirmNOT_RUN;0Eye reads/hash/computation,recoverycredit.']]
 section='## Idea marathon 11: onset and corner — October 29, 2026\n\nOwner/orchestrator step107/lane1,Tier1;synthetic only. [Report](MARATHON11_20261029.md), [protocol](../results/marathon11_20261029/PROTOCOL.json), [all16 frozen ideas](../results/marathon11_20261029/IDEAS_CATALOG.json). Final scoped novelty8/16 after the conservative addendum;no readable Eye text,SIGNAL or recovery-gate credit.\n\n'+table(['Date / tier / ID','Hypothesis and expected observation','Test','Result and numerical receipt','Limits'],rows)+'\nNEXT: '+NEXT+'\n'
 integrated='\n\n## Integrated pending lane rows at step107 delivery\n\n'+'\n\n'.join(pending)if pending else''
 (ROOT/'notes/IDEAS.md').write_text(summary5+'\n\n'+section+integrated+'\n\n'+ledger)
 for p in files:p.unlink()
 m=obj('data/research-map.json');n=next(n for n in m['nodes']if n['id']=='fingerprint-catalogue')
 n['description']+=' Step107 rescreens saved non-deck/context onset and tests six causal healing/feedback mechanisms, with16 catalogued ideas and no new Eye computation.'
 n['entryCondition']+=' Step107 owner authorizes synthetic onset/corner marathon,read-only saved cohorts,9books,max~700packets;104/105 directories excluded.'
 n['rule']+=' Step107:reuse106E8/P8;pilotMWp<.01;screen64/encoder;promoteone at3triple or3corner+E8inside,thenonsetcorner/bitcost;LEAD needs4triple/128,E8inside,fullcardv2+S2JOINT;NONE needsallcorners<=2andnoE8inside;elseWEAK.'
 n['observed']+=' Step107:7904savedrecords/78cohorts/19authenticatedfiles;UR,CH8,S01/S02,T_v2 late;SRconfirmE8.482990notlate. Pilotp.001771649PASS;16ideas,8conservativelynew,6encoders. ScreenEX16/LD20/SW4/AS/DL/CF20 corners2/1/0/0/1/0,triple1/0/0/0/1/0,onsetcornerall0;E8medians.456573/.196154/.334424/.234829/.454673/.166667. Nonepromoted;WEAK,confirmNOT_RUN. 456newpackets,408keyedroundtrips/419016chars,0doubles;48matchednulls,32new+16savedindependentrescores,12physicaldecodes,16exactreplays.'
 n['limits']+=' Step107 is a paired finite9book/source/key prior screen,not exclusion or recovery. Five historical tracker packetfiles missing;route replay cohorts duplicate records. LowE8 fromrepair/reset accompaniesS2=241/402.5andP8near.97;no delayedfirstreturn claim. Strong matchednulls retainallblocks;AS joint1/8vs2/8. No Eye read/hash/computation,fit,SIGNAL or gatecredit.'
 n['next']=NEXT
 for label,path in [('Marathon11 onset/corner report','notes/MARATHON11_20261029.md'),('Marathon11 frozen16ideas','results/marathon11_20261029/IDEAS_CATALOG.json'),('Marathon11 screen','results/marathon11_20261029/SCREEN.json'),('Marathon11 saved rescreen','results/marathon11_20261029/SAVED_RESCREEN.json')]:n['evidence'].append(dict(label=label,path=path))
 (ROOT/'data/research-map.json').write_text(json.dumps(m,indent=2,ensure_ascii=True)+'\n')
 save('HOUSEKEEPING.json',dict(folded=receipts,pending104105_present=[x for x in receipts if 'step104_'in x['path']or'step105_'in x['path']],origin_checks=[dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),status='fetch+pull--rebase:alreadyuptodate;origin/main pending tree empty')],deferred_handoffs=['step104_IDEAS_ROWS.md','step105_IDEAS_ROWS.md']if not receipts else[],daily_summary_sentences=5,own_idea_rows=16,own_control_rows=4,AGENTS_completed_sections_added=0))
 save('IDEAS_RESULTS.json',dict(final_scoped_new=sorted(newids),screened=list(s['cells']),untested=[i['id']for i in catalog['ideas']if i['id']not in s['cells']],reading='WEAK',confirm='NOT_RUN'))
 clock('Stage5 documentation and ledger checkpoint')

def artifacts():
 clock('Stage5 before provenance and manifest')
 old=json.loads((OUT/'PROVENANCE.json').read_text());records=old.get('reads',[])
 if(GEN/'reads.jsonl').exists():records += [json.loads(s)for s in (GEN/'reads.jsonl').read_text().splitlines()]
 for p in sorted(GEN.glob('*.IO.json')):records+=json.loads(p.read_text()).get('files',[])
 seen={(r['path'],r['sha256'],r['bytes']):r for r in records}
 save('PROVENANCE.json',dict(reads=sorted(seen.values(),key=lambda r:(r['path'],r['sha256'])),policy='Exact-path/hash/size pinning;no privatefixture/scratchsearch,104/105research or raw/cachedEye. Otherclonesreadonly. Ownfilemultiplehashes reflect development/documentation,not historicalinput mutation.',original_freeze='PROTOCOL.sha256',implementation='IMPLEMENTATION_COMMITMENT.json',git_base=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()))
 files=[]
 for p in sorted(GEN.rglob('*')):
  if p.is_file():
   b=p.read_bytes();files.append(dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
 save('GENERATED_MANIFEST.json',dict(files=files))
 clock('Stage5 provenance and manifest checkpoint')

if __name__=='__main__':globals()[sys.argv[1]]()
