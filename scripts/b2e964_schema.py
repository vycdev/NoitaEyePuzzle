"""Confirm947's whole-dictionary assertion is diagnostic-schema only."""
from b2e964_own import *
setup()
from a27_eye957_v3collect import Readability
base=G/'standin_B2_0/PARENT_SEARCH';o=read(base/'OUTPUT.json');h=o['hits'][0];r=Readability(ROOT);f=r.features(h['plaintext']);differences={k:[f[k],h['features'].get(k)]for k in f if f[k]!=h['features'].get(k)}
assert not differences
save(R/'V3_SCHEMA_REPAIR.json',dict(label='ENGINEERING_SCHEMA_REPAIR',all_independent_v3_fields_identical=True,shared_fields=sorted(f),extra_production_diagnostics=sorted(set(h['features'])-set(f)),production_accepts=r.accepts(f),original_sha256=sha(ROOT/'scripts/a27_eye947_recount.py'),failed_owned_sha256=read(R/'RUNNER_SOURCE_EQUIVALENCE.json')['owned_sha256'],thresholds_changed=False,failed_log_sha256=sha(G/'VALIDATE_CONTROLLER.log'),reason='947 compares compact independent features with extended production diagnostics; use exact shared-field comparison as957 cold collector does; preserve all search seals'))
# Charge the failed engineering stage conservatively from its first receipt
# through this explicit diagnosis, including any uncertainty after its exit.
starts=[json.loads(x)for x in(R/'CLOCK.jsonl').read_text().splitlines()if json.loads(x)['stage']=='B2_runner_validation_before'];secs=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(starts[0]['utc'])).total_seconds();charge('B2_failed_reference_schema_audit',secs,conservative_through_diagnosis=True)
print(json.dumps(dict(shared_equal=True,extra=sorted(set(h['features'])-set(f)),charged_seconds=secs)))
