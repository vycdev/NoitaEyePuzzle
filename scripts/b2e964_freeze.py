"""Prepare concrete one-shot authorization. Must be committed/pushed before frame."""
from b2e964_own import *
setup()
def main():
 gate=read(R/'GATE_VERDICT_B2.json');v=read(R/'RUNNER_VALIDATION_B2.json');assert gate['independent_pass']and v['label']=='RUNNER_VALIDATED';assert read(R/'AUDIT_EQUIVALENCE_B2.json')['passed']
 assert not(R/'RAW_READ_STARTED.json').exists()
 files={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('b2e964_*.py'))}
 frozen=read(ROOT/'results/joint_longrun_962_20261103/STAGE_G_PINS.json')['pins']
 for row in frozen:files[row['path']]=row['sha256'];assert sha(ROOT/row['path'])==row['sha256']
 for name in ['scripts/a27_eye947_eye.py','scripts/a27_eye947_eyenulls.py','scripts/a27_eye947_recount.py','scripts/a27_eye947_gatecollect.py','scripts/c1k1_eye_frame933.py','scripts/a27_eye957_v3collect.py']:
  files[name]=sha(ROOT/name)
 for name in ['GATE_VERDICT_B2.json','RUNNER_VALIDATION_B2.json','NULL_BUILD.json','BOOK_PINS.json','STANDIN_PLAN.json','JOB_COPY_PINS.json','RUNNER_SOURCE_EQUIVALENCE.json','AUDIT_EQUIVALENCE_B2.json','V3_SCHEMA_REPAIR.json']:files[str((R/name).relative_to(ROOT))]=sha(R/name)
 package_path='results/a27_speed_20261102/PACKAGE_FREEZE_B2.json';files[package_path]=sha(ROOT/package_path)
 auth=dict(frozen_package_sha256=sha(ROOT/package_path),gate_config_sha256=sha(ROOT/'results/a27_speed_20261102/GATE_CONFIG_B2.json'),authorized_rules=['B2'],files=files,null_seeds=[964900000+i for i in range(4)],search_cap_seconds=900,numerical_workers=1,before_rule_eye_access=True,v3_sha256=gate['v3_sha256'])
 save(R/'AUTHORIZATION.json',auth)
 text='''# Step964 frozen B2 A27 single Eye run

Owner/orchestrator step964 explicitly authorizes B2 R3 after certified A27 gate pass. The independently checked gate, frozen957 package and unchanged full-text v3 (SHA cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69) govern this one search. Four gate plants require at least1007/1027 correct on at least3/4, every residual certified ciphertext-equivalent, every accepted key physically reencrypting, and all five frozen gate nulls empty. The gate verdict and runner validations are authenticated in AUTHORIZATION.json.

The new owned runner is a path-only copy of947's runner: search/acceptance/execute mathematical ASTs identical, with B2 actual-parent null seeds964900000..964900003. Two fresh separately seeded public-book stand-in parents (964801000/964801100) and eight nulls validate the runner before this freeze. These controls earn no additional gate credit. The owned independent recount uses an immutable T-model cache and the exact shared-v3-field comparison used by957; all ten audits equal the pinned947 reference after its diagnostic-schema projection is corrected. V3 features, score arithmetic and thresholds are unchanged; the failed unprojected engineering audit is retained in V3_SCHEMA_REPAIR.json.

Frame933: east1,west1,east2,west2,east3,west3,east4,west4,east5; drop only c0, retain1027characters, lengths98/102/117/101/136/123/118/119/113; affine initial naming. Raw source SHA b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08. The known packet SHA92163ee3 is prior framing evidence; all nine messages and eighteen discovered isomorph blocks are already exposed, with no held-out prediction claim. No raw access before this freeze is pushed.

Certify all four actual-parent nulls before fitting: exact body histograms, fixed opening values and36forks, all18detected blocks under common rich injective bijection, protected masks/positions/boundaries and no adjacent doubles. Fixed seeds; construction failure blocks fitting, no redraw. Search nulls before parent; an accepted null blocks the parent.

Unchanged27^6*82*83 nominal key space;729keyword[0:2]partitions; one numerical worker,900machine seconds/search including preparation; durable seals and one-shot sentinels. Same946engine, independent exact counts, full-text v3 and score/key tie ordering. No cribs, thresholds, new instrumentation or model changes. Task limits9000summed machine seconds/12600awake seconds including joint work; reserve900seconds for closeout. The unchanged947 outer budget guard receives an owned budget view that includes this reserve, any active sibling cube reservation, and the60-minute Stage1 wall cap; its900-second scientific search cap is unchanged. This is exactly one B2 parent attempt; no earlier Eye runner is rerun.

EYE_EMPTY requires all five searches complete and zero accepted keys. Any cap is INCOMPLETE, not rejection. EYE_CANDIDATE requires independent full physical re-encryption and four empty nulls, then Tier2 before other work, full texts/features/keys and plain reading verdict. NULL_ACCEPTS takes precedence. v3 admission alone does not prove prose. Report legal keys, v3 admissions and existing aggregate depth histogram; per-body depths are unavailable from frozen counters.

All hashes are in AUTHORIZATION.json. FREEZE_PUSHED.json must reference the pushed commit containing this document and AUTHORIZATION.json. EYE_RUN947.md is an identical owned compatibility alias only. No private fixture, historical Eye answer, other-lane write, game/login, contact/external research post or system/power intervention is authorized.
'''
 text=text.replace('The new owned runner',f"Pinned package SHA {sha(ROOT/package_path)}; config SHA {sha(ROOT/'results/a27_speed_20261102/GATE_CONFIG_B2.json')}; owned runner SHA {sha(ROOT/'scripts/b2e964_eye.py')}; reference runner SHA {sha(ROOT/'scripts/a27_eye947_eye.py')}.\n\nThe new owned runner")
 (R/'EYE_RUN964_B2.md').write_text(text);(R/'EYE_RUN947.md').write_text(text)
 print(json.dumps(dict(frozen=True,pins=len(files),protocol_sha256=sha(R/'EYE_RUN964_B2.md'))))
if __name__=='__main__':main()
