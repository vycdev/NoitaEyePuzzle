"""Serialize and render the binding failed-control stop; never opens target inputs."""
import pathlib,json,datetime,hashlib,sys
from pipeline import P,G,R,put,get,pin,clock,verify,render

def report(data):
 f=data['failed_fixture'];lines=[
 '# Forced repeat coverage: Eye versus natural prose — step 524','',
 '**FAILED_CONTROL. No readable unknown text appeared or was sought.** The mandatory preparation rehearsal failed before natural-reference generation or any Eye cache access. The task explicitly orders a stop on this branch, so no replacement fixture, threshold repair, natural pilot or Eye application was attempted. The scoreboard receives no change.','',
 'The run started at 2026-10-30 05:56:34 UTC with a three-hour measured-awake cap. UTC elapsed is conservatively charged on the never-sleeping Mac; stage times are recorded in CLOCK.jsonl. All eight synthetic rehearsal packets passed independent inverse-location physical decode and exact re-encryption, covering 8,216 characters with no adjacent doubles. No helper remains running.','',
 'The positive-control selection was inadequate: I selected a fresh 52-endpoint packet and asserted that its detector output would contain an accepted window, without first having a fixture construction that guarantees this. This is a rehearsal-design failure, not evidence that the frozen estimator is invalid or that it lacks population power. A single 5% packet is not guaranteed to cross a threshold calibrated on groups. The task\'s explicit FAILED_CONTROL stop takes precedence over repairing that preparation mistake during this run.','',
 f"The selected packet is `{f['id']}`. Its one detector window has length {f['window']['length']} and strength {f['window']['strength']}, giving score {f['window']['score']}, below the unchanged acceptance cutoff 97. It contains exactly 52 planted endpoints in both domains, and TOTAL exact repeated-four-gram coverage is {f['total'][0]}/{f['total'][1]}. Raw and corrected detector coverage are both 0/0. The independent physical replay covers all 1,027 characters for this packet.",'',
 'The exact 498b detector and correction code were copied without modification and pinned in INSTRUMENT_FREEZE.json and INPUT_PINS.json. The correction remains q_all=0, q_post=48, with all/post domains 1,027/867. The fresh continuation of step 498, the independent recount in step 500 and the original 489 failure were read before preparation. Source files and the public pinned books were copied read-only from lane 7 into this clone\'s ignored generated/mirror; no other-clone write occurred. LF4-TC6 was selected as the second law at legal full dimensions N83/A27 or A30, with three-symbol reader history and the unchanged guard.','',
 '| Serialized fixture | True total all/post | Raw all/post | Corrected all/post | Accepted windows |',
 '|---|---:|---:|---:|---:|']
 for r in data['rows']:lines.append(f"| {r['id']} | {r['total'][0]}/{r['total'][1]} | {r['raw'][0]}/{r['raw'][1]} | {r['corrected'][0]}/{r['corrected'][1]} | {r['accepted_windows']} |")
 lines += ['',
 'The first four fixtures deliberately combine explicit arithmetic plaintexts with legal synthetic ciphertexts; they test serialized counters and reporting, not physical plaintext-to-ciphertext inference. Their true totals match 0/0, 8/8, 8/0 and 8/4 exactly. In particular, the cross-boundary fixture\'s 66/18 estimate is not a scientific validity failure, because its arithmetic plaintext was deliberately decoupled from the ciphertext. The fifth fixture is the actual physical 52-endpoint packet. These distinctions were declared in the frozen source before execution.','',
 'The actual exporter, unchanged detector, independent interval/set union counters, fixed correction and report renderer ran on all five serialized fixtures. The accepted-window assertion then failed. Consequently the mandatory pre-calibration empty detector-route rebuild and remaining report/branch rehearsals were not reached; no full preparation PASS is claimed. The generated fixture report uses UNPOWERED as an arithmetic renderer example, not as the scientific verdict. The separate closeout prose is rebuilt byte-for-byte from the serialized failure receipt, without rerunning any experiment.','',
 '| Required scientific output | Result |',
 '|---|---|',
 '| K0 natural median and central 95% all/post band | NOT GENERATED: prior preparation gate failed |',
 '| LF4-TC6 natural median and central 95% all/post band | NOT GENERATED: prior preparation gate failed |',
 '| K0 and LF4-TC6 pilot separation counts | NOT RUN; not 0/8 |',
 '| Eye corrected all/post coverage | NOT MEASURED; Eye read count 0 |',
 '| Equivalent planted dose and interval | NOT MEASURED; no Eye-minus-reference difference exists |',
 '| 200 protected-block shuffled Eye nulls | NOT RUN; requires prohibited downstream Eye access |',
 '| Scoreboard | No change for FAILED_CONTROL |','',
 'The frozen reference design was 32 whole groups per law, 16 English and 16 Finnish, starting at trial namespace 524000000. It preserves the exact 489 tree/fork source and inherited sharing, uses unerased prose and adds no new copies. The intended paired pilot was eight groups per law at 524010000+, unplanted and with 104 new endpoints, requiring at least six of eight post-domain values to exceed the unplanted maximum. No reference or pilot jobs were generated. The task could not reach the single Eye application because of the explicit preparation gate, not an external data or implementation blocker.','',
 'Only published geometry and prior report numbers were available to preparation; the authenticated 487 projection was neither opened nor hashed. No key, plaintext, letter names or class was recovered or fitted, and there is no recovery-gate credit or family exclusion. The 98% plus certified-equivalence owner gate is unchanged. No private fixture, historical Eye answer, game, saves, login, download, installation, external research post/contact, unrelated process, system setting, power setting or event log was accessed. All task writes, caches and bulk stay in this repository.','',
 'Lane 1 folded the incoming step 512 and 518 ledger handoffs and refreshed the current brief and map. Step 517 NO_DISCOVERY_GAIN is carried forward: no new solver-line work on lane 1 until at least step 527. The separate step 510 coset line remains UNINFORMATIVE and parked through step 527 inclusive. Neither line was reopened.','',
 'Receipts: [instrument freeze](../results/forced_repeat_eye_vs_natural_20261030/INSTRUMENT_FREEZE.json), [failed rehearsal](../results/forced_repeat_eye_vs_natural_20261030/REHEARSAL.json), [failure seal](../results/forced_repeat_eye_vs_natural_20261030/FAILURE_SEAL.json), [input pins](../results/forced_repeat_eye_vs_natural_20261030/INPUT_PINS.json), and [reproduction](../results/forced_repeat_eye_vs_natural_20261030/REPRODUCE.md).','',
 'NEXT: Build a deterministic accepted 52-endpoint physical fixture and complete the frozen exporter-to-report empty-rebuild rehearsal before a fresh natural-source study.','']
 return '\n'.join(lines)

if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='seal':
  verify();clock('stage1_failed_control_checkpoint')
  rows=get(G/'rehearsal/rows.json');ds=get(G/'rehearsal/detected.json');r=rows[-1];h=ds[-1]['H'][0]
  assert r['planted']==[52,52] and r['accepted_windows']==0 and h['length']*h['strength']==81
  data={'verdict':'FAILED_CONTROL','failure':'selected 52-endpoint physical packet has zero accepted windows; positive-control assertion failed','stage':'preparation rehearsal; stop before natural generation','failed_fixture':dict(r,window={'length':h['length'],'strength':h['strength'],'score':h['length']*h['strength']}),'rows':rows,'physical_packets':8,'physical_characters':8216,'Eye_read_count':0,'natural_groups_generated':0,'pilot_groups_generated':0,'nulls_generated':0,'full_empty_detector_rebuild':'NOT REACHED','repairs_or_replacement_trials':0,'scoreboard_change':0}
  put(P/'REHEARSAL.json',data);put(P/'FAILURE_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'verdict':'FAILED_CONTROL','files':{f:pin(P/f) for f in ['REHEARSAL.json','INSTRUMENT_FREEZE.json']},'generated_fixture_files':{f:pin(G/'rehearsal'/f) for f in ['exporter_input.json','detected.json','rows.json','report_input.json','report.md']}})
  (R/'notes/FORCED_REPEAT_EYE_VS_NATURAL_20261030.md').write_text(report(get(P/'REHEARSAL.json')))
 elif mode=='rebuild':
  verify();d=G/'closeout_empty_rebuild';d.mkdir(exist_ok=False);text=report(get(P/'REHEARSAL.json'));(d/'REPORT.md').write_text(text);note=R/'notes/FORCED_REPEAT_EYE_VS_NATURAL_20261030.md';assert text.encode()==note.read_bytes();put(P/'CLOSEOUT_REBUILD.json',{'status':'PASS','scope':'failure-receipt-to-closeout-prose only; does not repair failed scientific rehearsal','report':pin(note),'empty_report':pin(d/'REPORT.md'),'Eye_read_count':0});clock('closeout_rebuild_checkpoint')
 else:raise ValueError(mode)
