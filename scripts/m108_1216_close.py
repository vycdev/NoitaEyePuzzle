"""Compact task report, owned artifact manifest and side-lane pending rows."""
from m108_1216_common import *
def optional(n,default=None):return read(R/(n+'.json')) if (R/(n+'.json')).exists() else default
def main():
 clock('closeout_start');hosts=read(R/'HOSTS1216.json')['hosts'];ads=read(R/'ADMISSION1216.json');rr=read(R/'ROOT1216.json');roots={x['name']:x for x in rr['rows']};ad={x['name']:x for x in ads['rows']};pil=optional('PILOT1216',dict(rows=[],POWERED=[]));s4=optional('STAGE4_1216',dict(gates=[],actual_calls=[]));s5=optional('STAGE5_1216',dict(rows=[]));calls=s4['actual_calls']+s5['rows'];gates=s4['gates']
 # Preserve engine/code/old receipts. Sealed Eye payload bytes are deliberately
 # not reopened by closeout; their verified Stage0/2 and actual-call pins stand.
 preserved=[];not_reopened=[]
 for p in read(R/'PINS1216.json')['pins']:
  if '/inputs/' in p['path']:not_reopened.append(p);continue
  assert pin(ROOT/p['path'])==p,('HISTORICAL_PIN_CHANGED',p['path']);preserved.append(p)
 dump('PRESERVATION1216',dict(utc=utc(),status='PASS',verified=preserved,sealed_payload_pins_retained_without_reopening=not_reopened,shared_owner_files_edited=False,protected_lane_implementation_inputs_opened=False,exception='Explicit Stage0 reservation metadata audit only'))
 # Every launched controller/numerical child has a corresponding reap receipt.
 events=[json.loads(s) for s in (R/'CHILDREN1216.jsonl').read_text().splitlines()];launched=[x for x in events if x['action']=='launch'];reaped=[x for x in events if x['action']=='reaped'];assert collections.Counter(x['pid'] for x in launched)==collections.Counter(x['pid'] for x in reaped),('OWN_CHILD_NOT_REAPED',launched,reaped)
 disks=[json.loads(s) for s in (R/'DISK1216.jsonl').read_text().splitlines()];times=[json.loads(s) for s in (R/'CLOCK1216.jsonl').read_text().splitlines()]
 data=dict(utc=utc(),start_utc=START.isoformat(),awake_seconds=clock('research_complete'),cap_seconds=14400,method='ConservativeUTCelapsed; never-sleepingMac; no power/event logs',worker_limit=2,library_threads=1,all_owned_children_reaped=True,owned_launches=len(launched),owned_reaps=len(reaped),disk_checks=len(disks),initial_free_bytes=disks[0]['free_bytes'],minimum_free_bytes=min(x['free_bytes'] for x in disks),deleted_bytes=0,proposals=16,new=8,extensions=8,admitted=len(ads['admitted']),retained=rr['retained'],Eye_root_counts=dict(collections.Counter(x['Eye'] for x in rr['rows'])),EYE_CONTRAST1216=rr['EYE_CONTRAST1216'],POWERED=pil['POWERED'],gate_PASS=[x['name'] for x in gates if x['status']=='PASS'],actual_verdicts=dict(collections.Counter(x['status'] for x in calls)),Eye_calls=[x for x in calls if '_parent' not in x['tag'] and '_contrast' not in x['tag']],no_long_job_submitted=True)
 dump('CLOSEOUT1216',data)
 seen={}
 for s in R.glob('SEAL_Eye_*.json'):
  x=read(s)
  for k in ('input','output'):
   if x.get(k):seen[x[k]['path']]=x[k]
 manifest=[]
 for p in sorted(G.rglob('*')):
  if not p.is_file():continue
  name=str(p.relative_to(ROOT))
  if p.name.startswith('Eye_') and '/inputs/' in name:
   assert name in seen;manifest.append(seen[name]|dict(reused_seal_hash_no_payload_reopen=True))
  else:manifest.append(pin(p))
 dump('GENERATED_MANIFEST1216',dict(utc=utc(),files=manifest,total_bytes=sum(x['bytes'] for x in manifest),retained_ignored=True,reproduction='python scripts/m108_1216_stage0.py; stage1.py; stage2.py; stage3.py prepare; stage3.py pilots; actual.py; close.py. Historical freezes must not be overwritten; use a new task folder for a replay.',python=sys.version,commands='Exact child commands inCHILDREN1216; image equations inHOSTS1216 and model source; public source URLs/hashes inSOURCES1216'))
 lines=['# MARATHON108 — step1216, lane2, 2026-11-09 UTC','']
 eye_sat=[x for x in calls if x['status']=='SAT' and '_parent' not in x['tag'] and '_contrast' not in x['tag']]
 lines += ['A complete legal Eye text was returned; every returned Eye string is printed verbatim below. Readability is not established by SAT alone.' if eye_sat else 'No readable Eye text appeared. Readable source text appears only in synthetic plants.','']
 lines += [f'Start **{START.isoformat()}**; research closeout **{data["utc"]}**; conservative awake charge **{data["awake_seconds"]:.3f}/14400 seconds**. All elapsed UTC time is charged on the never-sleeping Mac. At most two single-thread numerical workers; no long job, power/event-log access or unrelated-process intervention. Stage checkpoints and every actual freeze are pushed before their dependent calls.','',
 'Stage0 verifies engine P, SOUNDNESS1209, the sealed framed Eye and eight1209 parents. The origin reservation-only audit includes all tracked1204–1215 reservation metadata;1207 has no matching tracked reservation,1208/1210 have source-metadata substitutes. No protected-lane code or input is inspected. Twenty validated fresh source works are reserved: ten English Gutenberg books and ten Finnish Runeberg year volumes (eight calendar, two radio volumes), with raw/body hashes and original OCR/spelling. Earlier inherited unions reserve the entire Finnish Gutenberg catalog, so no PG Finnish work is reused. Provider IDs, work paths and available titles are checked. The source law is segmented word-boundary prose with imposed openings/mask/copied cores, not nine unedited continuous messages.','',
 'Pre-plant implementation corrections: the catalog audit initially found no unreserved Finnish PG candidates; calendar inventory initially supplied only eight fresh volumes and was supplemented from Radio. These failures precede all synthetic plants. The initial pilot freeze is preserved; a second pushed pre-input amendment enforces the50minute Stage3 deadline, orders bilingual plants before each null, and limits the actual packet loader to the frozen parent subset. Root/solver/model scientific semantics are unchanged by that loader amendment.','',
 'Eight unused persona domains: '+ '; '.join(read(R/'PERSONAS1216.json')['personas'])+'. One executor used these perspectives; no subagents or independent reviewers. Ledger/map title and mechanism searches credit eight scoped new whole geometric-atlas/state compositions and eight extensions. Standard homophones, finite automata and permutation primitives are credited as prior ideas; no worldwide novelty is claimed.','',
 'Every host is a complete83-card encoder with one A27 source character per cell. Sixteen orientation values give exactly4 nominal mechanical bits;83! shared glyph names add413.899301 bits. Aliases remain in this nominal count. All remove AF sites, rank/period menus, old body power charts and the fixed suffix-detent equation together; no CARRY S2 or STERN17/BEATTY17/COSTAS19 schedule is used. The same state/image law operates after49. Public resets at28,36 and copied-core entrances are retained and remain an explicit source/framing prior.','',
 'Admission uses200fresh plants per language per host and thirteen frozen features: the twelve1213 profile columns plus all18post49 copied-isomorph matches. Every target must lie in both2.5–97.5% bands with>=10/200joint+mask successes per language, plus counting, UNARY_SCREEN1100 F witness and a complete physical all83/no-double/opening/mask/isomorph witness. Copied synthetic cores in these hosts are literal as well as isomorphic; this is not evidence that Eye cores are literal. Profile admission is conditional on this declared source prior.','',
 '|Host|Credit|EN/FI joint /200|Admission|Eye root|Parent survive/reject /8|', '|---|---|---:|---|---|---:|']
 for d in hosts:
  a=ad[d['name']];r=roots.get(d['name']);pc=r['parent_counts'] if r else {};lines.append(f'|{d["name"]}|{d["credit"]}|{a["languages"]["EN"]["joint_pass"]}/{a["languages"]["FI"]["joint_pass"]}|'+('ADMITTED' if a['admitted'] else 'PROFILE_FAIL')+'|'+(r['Eye'] if r else 'NOT_RUN_ADMISSION_FAIL')+f'|{pc.get("SURVIVES",0)}/{pc.get("REJECTS",0)}|')
 lines += ['',f'**Counts:16 proposals,8 scoped new,8 extensions,{len(ads["admitted"])} admitted,{len(rr["retained"])} retained. EYE_CONTRAST1216={rr["EYE_CONTRAST1216"]}.** Retained: '+', '.join(rr['retained'])+'. Selection is Eye survivors first, then mechanical bits and frozen proposal order. Every admitted host has200fresh full-length iid planted controls, all surviving both the planted-key and unknown-key necessary filter:1200controls/2400checks.','',
 'The root filter exhausts16orientations when rejecting: each glyph must have one inverse name in the intersection of all occupied-image unions over exactly reachable states, with an injective Hall matching. This forgets coherent source/state paths; SURVIVES is not a full legal puzzle key or plaintext. Complete root rejection excludes only the specified host/framing. All six screens are disclosed Eye design-selection exposure, never held-out evidence. Rejection constraints and per-orientation domains are sealed under the root artifact hashes.','',
 'The exact CP-SAT fallback channels one83-variable inverse naming through every inverse image into a letter/context and exact finite-state transition. No language score, book, plaintext or naming is supplied to R. Sixteen equally budgeted orientations share a total call cap; any capped orientation prevents a complete UNSAT verdict. The independent C++ encoder matches32full-size synthetic packets/32864characters across all16hosts. Each qualified host passes12complete reduced key sets versus literal enumeration (unused naming completions quotiented), full1027cell supplied-key recovery, two proved faults, two ciphertext and two state mutants, and four design-legal tail-source contrasts preserving first49, openings and copied cores.','',
 'Pilot raw outputs are all sealed before answers. EN and FI use their reserved pilot works. One structural null per host preserves allfirst49, detected maximal rich isomorph spans/borders including literal copies, per-body histograms, and lengths. The50minute Stage3 hard deadline disallows a new1800second call when its whole cap cannot fit; such cases are UNRUN_STAGE_TIME_LIMIT, not solver or model rejections.','',
 '|Pilot host|EN status, correct /1027, seconds|FI status, correct /1027, seconds|Null|POWERED|','|---|---|---|---|---|']
 for p in pil['rows']:
  fs=[]
  for x in p['plants']:fs.append(f'{x["status"]}, {x["correct"]}, {x["seconds"]:.3f}')
  lines.append(f'|{p["name"]}|{fs[0]}|{fs[1]}|{p["null"]}|{p["POWERED"]}|')
 lines += ['', 'Owner gates: '+ ('; '.join(f'{g["name"]}: {g["status"]}, {g["successes"]}/4plants, cap{g["cap_seconds"]:.3f}s' for g in gates) if gates else 'none completed; POWERED hosts='+str(pil['POWERED'])+'.')+' Every launched gate uses a separately pushed4+4freeze, equal caps exactly8times the slower pilot, sealed outputs, >=3/4plants>=98% with two complete independent re-encryptions and all4nulls completeUNSAT. Gate queues ascend that derived cap, then proposal order, to complete full gate/Eye chains within the remaining time.','',
 'Stage4PASS authorizes one3600second Eye R call, four sealed parents and four design-legal contrasts at equal caps. Stage5 is the owner-explicit exact-legality tail for admitted hosts without an Eye call, with two parents and1800second equal caps. It freezes the entire queue before actual import and gives each host one Eye slot before parent queues. No language objective or source fitting occurs. The full cap plus25minute closeout must fit before launch.','',
 '|Actual call|Stage|Status|Seconds|Cap seconds|','|---|---:|---|---:|---:|']
 for x in calls:lines.append(f'|{x["tag"]}|{x["stage"]}|{x["status"]}|{x["seconds"]:.3f}|{x["cap_seconds"]:.3f}|')
 if eye_sat:
  for x in eye_sat:lines+=['',x['tag']+' (independently re-encrypted legal complete key):','```text',*x['plaintext'],'```']
 else:lines+=['','No Eye plaintext or prefix was returned.']
 lines += ['',f'Resources: minimum observed free disk **{data["minimum_free_bytes"]/2**30:.3f}GiB**, {data["disk_checks"]} disk checks, zero deletions. Disk is checked before solver/build launches and every30seconds while numerical children run; no launch below5GiB and only owned children stop below3GiB. {len(launched)} guarded launches and {len(reaped)} matching reap receipts; scalar independent replay uses synchronous reaped children. All task/temp/cache/bulk writes stay in this task repository paths. Ignored bulk hashes and exact child commands are retained in GENERATED_MANIFEST1216 and CHILDREN1216.','',
 'No private Finnish fixture or historical Eye answer, scratch search, game/save/Steam/login, external contact/research post, global installation, settings/power change, other-process intervention or power/event logs are used. No shared ledger/map/AGENTS/README or other pending file is edited. No new independent cipher SIGNAL or Tier2 promotion follows. REQUEST_DRAFT_1216 remains unsubmitted; completeUNSAT is scoped, every cap/unrun caseUNKNOWN.','']
 next_task='Develop a transition-aware inverse-name propagator for the admitted TROPICAL_GUARD83 host on fresh bilingual synthetic plants, before another recovery gate.'
 if any(x['status']=='SAT' for x in eye_sat):next_task='Independently audit the returned legal Eye text and its complete re-encryption witness without a new Eye fit.'
 lines += ['NEXT: '+next_task]
 (ROOT/'notes/MARATHON108_20261109.md').write_text('\n'.join(lines)+'\n')
 pending=[f'Marathon108 froze16complete hosts from8unused perspectives, with8scoped new compositions,8extensions,{len(ads["admitted"])}admissions and{len(rr["retained"])}retained hosts. The disclosed Eye/parent roots yield EYE_CONTRAST1216={rr["EYE_CONTRAST1216"]}; exact pilot, gate and actual-call outcomes are in the report, and '+('a legal Eye text is printed verbatim.' if eye_sat else 'no readable Eye text appeared.'),'', '|Tier|Idea / hypothesis|Test and key numbers|Disposition|','|---|---|---|---|']
 for d in hosts:
  a=ad[d['name']];r=roots.get(d['name']);p=next((p for p in pil['rows'] if p['name']==d['name']),None);actual_rows=[c for c in calls if c['tag']=='Eye_'+d['name']]
  verdict='PROFILE_FAIL' if not a['admitted'] else 'ROOT_'+r['Eye'];verdict+=';POWERED='+str(p['POWERED']) if p else '';verdict+=';Eye='+actual_rows[0]['status'] if actual_rows else ''
  pending.append(f'|1|1216/{d["name"]}/{d["credit"]}: complete new image/menu plus continuing-state host|4nominal mechanical bits+83!names;200EN+200FI; joint{a["languages"]["EN"]["joint_pass"]}/{a["languages"]["FI"]["joint_pass"]}; '+('200/200root controls;parents'+str(r['parent_counts']) if r else 'no Eye import after failed admission')+f'|{verdict}. [Report](../MARATHON108_20261109.md)|')
 pending += ['', 'NEXT: '+next_task]
 (ROOT/'notes/pending/step1216_IDEAS_ROWS.md').write_text('\n'.join(pending)+'\n')
 # Task-only staged checks; no research-map builder or shared-ledger writes.
 checkpoint('closeout complete report pending Tier1 rows preservation and artifact manifest')
 print('FINAL_COMMIT',subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),flush=True)
 print(json.dumps(data,indent=2),flush=True)
if __name__=='__main__':main()
