"""One-shot bounded launcher for the frozen leading-block actual screen."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib, json, re, subprocess, sys

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'results/leading_block_producer_v1'
PRODUCER=BASE/'producer.py'
ATTEMPT=BASE/'attempt_03'
START=ATTEMPT/'STARTED.json'
CONTROL=ATTEMPT/'CONTROL_COMPLETION.json'
CONTROL_RESULT=ATTEMPT/'CONTROL_RESULT.json'
ORACLE=ROOT/'results/variable_framing_design_v1/phase_screen_v2.py'
ROOT_SOURCE=ROOT/'scripts/leading_block_framing_audit.py'
ROOT_START=ROOT/'results/leading_block_root_actual_v1/STARTED.json'
INPUT=ROOT/'scratch/luna_first_eight_input_v1.json'
BRIEF=ROOT/'scratch/luna_breadth_brief_v3.md'
OUT=BASE/'actual_attempt_02'
EXPECTED_ROOT_SOURCE='2423b66a09d7ab9ec578829904175f3e5524310fff4bd46935f524b03e4a4784'
TIMEOUT=55.0

def sha(data): return hashlib.sha256(data).hexdigest()
def filehash(path): return sha(Path(path).read_bytes())
def save(path,obj):
    with Path(path).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(obj,f,indent=2); f.write('\n')

def main():
    if sys.flags.optimize!=0: raise RuntimeError('normal Python required')
    OUT.mkdir(exist_ok=False)
    producer_hash=filehash(PRODUCER)
    oracle_hash=filehash(ORACLE)
    root_source_hash=filehash(ROOT_SOURCE)
    root_start_hash=filehash(ROOT_START)
    control=json.loads(CONTROL.read_text(encoding='utf-8'))
    control_result_hash=filehash(CONTROL_RESULT)
    started=json.loads(START.read_text(encoding='utf-8'))
    expected_matches=re.findall(r'^SHA256:\s*([0-9a-f]{64})\s*$',BRIEF.read_text(encoding='utf-8-sig'),re.M)
    if len(expected_matches)!=1: raise ValueError('brief must contain one literal input SHA256')
    expected_input=expected_matches[0]
    checks={
      'producer_matches_attempt03_started':producer_hash==started['producer_sha256'],
      'producer_matches_control_receipt':producer_hash==control['producer_sha256'],
      'oracle_matches_attempt03_started':oracle_hash==started['pinned_scalar_oracle_sha256'],
      'oracle_matches_control_receipt':oracle_hash==control['pinned_scalar_oracle_sha256'],
      'control_result_matches_receipt':control_result_hash==control['result_sha256'],
      'controls_passed':control['status']=='PASS_SYNTHETIC',
      'root_independent_source_matches_frozen_hash':root_source_hash==EXPECTED_ROOT_SOURCE,
      'expected_input_hash_parsed_from_brief':expected_input==started['expected_input_sha256_parsed_from_brief']}
    record={'utc':datetime.now(timezone.utc).isoformat(),'wrapper_source_sha256':filehash(__file__),
      'producer_path':str(PRODUCER.relative_to(ROOT)),'producer_sha256':producer_hash,
      'producer_started_path':str(START.relative_to(ROOT)),'producer_started_sha256':filehash(START),
      'control_receipt_path':str(CONTROL.relative_to(ROOT)),'control_receipt_sha256':filehash(CONTROL),
      'control_result_sha256':control_result_hash,'oracle_path':str(ORACLE.relative_to(ROOT)),
      'oracle_sha256':oracle_hash,'root_independent_source_path':str(ROOT_SOURCE.relative_to(ROOT)),
      'root_independent_source_sha256':root_source_hash,'root_started_path':str(ROOT_START.relative_to(ROOT)),
      'root_started_sha256':root_start_hash,'input_path':str(INPUT.relative_to(ROOT)),
      'expected_input_sha256_from_brief':expected_input,'menu':'lexicographic six permutations; reverse False then True; B=1..n; q=0..B-1; body-local.',
      'digest_contract':'For each setting in loop order, hash bytes([perm_index,reverse,B,q,support])+bytes(full decoded vector).',
      'body_deadline_seconds':55,'wrapper_total_deadline_seconds':TIMEOUT,
      'decision':'Support cap30; any complete body minimum>30 excludes only the shared injective K<=30 codebook model. Any incomplete body is UNKNOWN.',
      'preflight_checks':checks,'launch_authorized_by_root':'Both implementations frozen; one run authorized.'}
    save(OUT/'STARTED.json',record)
    if not all(checks.values()):
        save(OUT/'COMPLETION.json',{'status':'NOT_LAUNCHED_PREFLIGHT_FAILURE','checks':checks})
        raise RuntimeError('preflight failed; actual producer not launched')
    try:
        completed=subprocess.run([sys.executable,str(PRODUCER),'actual'],cwd=ROOT,
          capture_output=True,text=True,timeout=TIMEOUT,check=False)
        save(OUT/'CHILD.json',{'returncode':completed.returncode,'stdout':completed.stdout,
          'stderr':completed.stderr})
        actual_completion=ATTEMPT/'actual'/'COMPLETION.json'
        if actual_completion.exists():
            child=json.loads(actual_completion.read_text(encoding='utf-8'))
            status=child.get('status','UNKNOWN_CHILD_COMPLETION')
        else:
            status='UNKNOWN_CHILD_FAILED_NO_COMPLETION'
        save(OUT/'COMPLETION.json',{'status':status,'child_returncode':completed.returncode,
          'child_completion_path':str(actual_completion.relative_to(ROOT)) if actual_completion.exists() else None,
          'child_completion_sha256':filehash(actual_completion) if actual_completion.exists() else None,
          'child_stdout_sha256':sha(completed.stdout.encode()),'child_stderr_sha256':sha(completed.stderr.encode())})
    except subprocess.TimeoutExpired as exc:
        # subprocess.run kills and waits for this exact direct child before raising.
        stdout=exc.stdout or b''; stderr=exc.stderr or b''
        save(OUT/'TIMEOUT.json',{'status':'UNKNOWN_TIMEOUT','timeout_seconds':TIMEOUT,
          'direct_child_terminated_and_waited':True,
          'stdout_sha256':sha(stdout if isinstance(stdout,bytes) else stdout.encode()),
          'stderr_sha256':sha(stderr if isinstance(stderr,bytes) else stderr.encode()),
          'partial_child_artifacts_retained':(ATTEMPT/'actual').exists()})
        save(OUT/'COMPLETION.json',{'status':'UNKNOWN_TIMEOUT','timeout_seconds':TIMEOUT,
          'direct_child_terminated_and_waited':True})

if __name__=='__main__': main()
