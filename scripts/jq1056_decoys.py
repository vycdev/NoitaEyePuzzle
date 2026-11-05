"""Owner-directed900-second diagnostics of three frozen1015 puzzle decoys."""
from jq1056_common import *
import importlib.util
import os
import subprocess
import time
from lj1050_tt1015 import parse_packet, validate_packet, check_witness
from lj1050_canonical import canonical_sha256, parse_raw

def main():
    clock('stage2_before')
    assert read(OUT/'RUNNER_CONTROLS1056.json')['status'] == 'PASS'
    r15 = ROOT/'results/tolerant_windows_1015_20261104/generated'
    hashes = read(ROOT/'results/longjob_handover_1045_20261105/HASHES1015.json')
    for name in ['results/tolerant_windows_1015_20261104/generated/engine',
                 'results/tolerant_windows_1015_20261104/generated/tables/30_M61_A4.actions',
                 'scripts/tol1001_physical.py']:
        expected = next(x['expected'] for x in hashes['files'] if x['path'] == name)
        assert sha(ROOT/name) == expected,name
    spec = importlib.util.spec_from_file_location('decoy_physical1056',ROOT/'scripts/tol1001_physical.py')
    physical = importlib.util.module_from_spec(spec);spec.loader.exec_module(physical)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS',
                'NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:env[key] = '1'
    for name in ['tmp','cache']:(G/'decoys'/name).mkdir(parents=True,exist_ok=True)
    for key in ['TMPDIR','TMP','TEMP']:env[key] = str(G/'decoys/tmp')
    env['XDG_CACHE_HOME'] = str(G/'decoys/cache')
    results = []
    for item in sorted(read(OUT/'DECOY_INPUTS1056.json'),key=lambda x:x['rank']):
        rank = item['rank'];state = clock('stage2_decoy_before',rank=rank)
        assert state['awake_seconds']+920 < 6900,'stage2 deadline leaves insufficient diagnostic cap'
        source = ROOT/item['input_path'];assert sha(source) == item['input_sha256']
        raw = source.read_text();p = validate_packet(raw,30)
        words = raw.split();words[4] = '900';changed = ' '.join(words)+'\n'
        p900 = parse_packet(changed)
        assert p900 | {'cap':60.0} == p and p900['cap'] == 900
        ip = G/f'decoys/r{rank}_900.in';op = G/f'decoys/r{rank}_900.jsonl'
        assert not op.exists(),'Diagnostic output exists; no automatic repeat'
        ip.write_text(changed)
        cmd = [str(r15/'engine'),str(r15/'tables/30_M61_A4.actions')]
        began = time.monotonic()
        with ip.open('rb') as fi,op.open('wb') as fo:
            cp = subprocess.run(cmd,stdin=fi,stdout=fo,stderr=subprocess.PIPE,env=env,timeout=920)
        assert cp.returncode == 0,cp.stderr.decode(errors='replace')
        rows = parse_raw(op.read_text());summary = rows[-1]
        assert summary.get('summary') and summary['hits'] == sum('q' in row for row in rows)
        witnesses = [check_witness(row,p900,physical) for row in rows if 'q' in row]
        status = 'KEY' if witnesses else 'EMPTY' if summary['status'] == 'EMPTY' and summary['exhaustive'] else 'UNKNOWN'
        if status == 'EMPTY':assert summary['words'] == 900
        result = dict(rank=rank,arm='TT_A30',kind='D1',status=status,
             exhaustive=summary['exhaustive'],hits=len(witnesses),engine_status=summary['status'],
             wall_seconds=time.monotonic()-began,summary=summary,cap_seconds=900,workers=1,
             only_setting_changed='cap60to900',input_path=str(ip.relative_to(ROOT)),input_sha256=sha(ip),
             output_path=str(op.relative_to(ROOT)),output_sha256=sha(op),canonical_sha256=canonical_sha256(rows),
             engine_sha256=sha(r15/'engine'),table_sha256=sha(r15/'tables/30_M61_A4.actions'),
             witnesses=witnesses,
             null_clause='Engine emits keys on this null/decoy; a legal key alone does not establish readable Eye text.'
                         if witnesses else 'No key emitted by this diagnostic; historical gate/null verdicts unchanged.',
             historical60_second_verdict='UNKNOWN preserved without regrading')
        results.append(result);write(OUT/f'DECOY_R{rank}_1056.json',result)
        write(OUT/'DECOY_RESULTS1056.json',dict(results=results,complete=len(results)==3))
        clock('stage2_decoy_checkpoint',rank=rank,status=status,hits=len(witnesses))
        print(json.dumps(dict(rank=rank,status=status,text=[h['full_bodies'] for h in witnesses])),flush=True)
    clock('stage2_checkpoint',outcomes={str(r['rank']):r['status'] for r in results})

if __name__ == '__main__':main()
