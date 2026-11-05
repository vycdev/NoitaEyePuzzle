"""Independent saved-output recount and small artifact manifest for puzzle1056."""
from jq1056_common import *
import importlib.util
import subprocess
from lj1050_canonical import canonical_sha256, parse_raw
from lj1050_tt1015 import parse_packet

def main():
    clock('closeout_before')
    ready = read(OUT/'REQUEST_DRAFT_1021_READY.json')
    for path,expected in ready['hashes'].items():assert sha(ROOT/path) == expected,path
    assert ready['workers'] == 2 and ready['max_hours'] == 40 and isinstance(ready['command'],list)
    assert not(G/'production').exists(),'No local production call/output permitted'
    assert not(OUT/'FAILED_CONTROL1056.json').exists()
    spec = importlib.util.spec_from_file_location('verify_physical1056',ROOT/'scripts/wm1021_physical.py')
    physical = importlib.util.module_from_spec(spec);spec.loader.exec_module(physical)
    replay = read(G/'controls/REPLAY_LIST.json');witnesses = 0;characters = 0
    for i,item in enumerate(replay['calls']):
        saved = read(G/'controls/replay/calls'/f'{i:06d}.json')
        original = parse_raw((ROOT/item['output_path']).read_text())
        actual = parse_raw((G/'controls/replay'/saved['output_path']).read_text())
        assert sha(ROOT/item['input_path']) == item['input_sha256']
        assert sha(ROOT/item['output_path']) == item['output_sha256']
        assert canonical_sha256(original) == canonical_sha256(actual)
        p = parse_packet((ROOT/item['input_path']).read_text())
        for h in [r for r in actual if 'q' in r]:
            assert physical.encrypt('M61_A4',h['w'],h['q'],h['text'],27) == p['ct']
            assert physical.decode('M61_A4',h['w'],h['q'],p['ct'],27) == h['text']
            witnesses += 1;characters += sum(map(len,h['text']))
    kr = read(OUT/'KILL_RESUME1056.json')
    for i in range(kr['checkpointed_at_stop']):
        assert len(list((G/'controls/interrupted/attempts').glob(f'{i:06d}_*.start.json'))) == 1
    for mode in ['interrupted','uninterrupted']:
        final = read(G/f'controls/{mode}/RESULT.json')
        assert final['done'] == 24 and final['final_state_sha256'] == kr['final_state_sha256']
        for i in range(24):
            r = read(G/f'controls/{mode}/calls'/f'{i:06d}.json')
            rows = parse_raw((G/f'controls/{mode}'/r['output_path']).read_text())
            assert r['exhaustive'] and r['status'] == 'EMPTY' and not r['hits']
            assert sha(G/f'controls/{mode}'/r['output_path']) == r['output_sha256']
            assert canonical_sha256(rows) == r['semantic_output_sha256']
    decoys = read(OUT/'DECOY_RESULTS1056.json');assert decoys['complete']
    for item in decoys['results']:
        rank = item['rank'];original = parse_packet((G/f'decoys/r{rank}_60.in').read_text())
        actual = parse_packet((ROOT/item['input_path']).read_text())
        assert actual | {'cap':60.0} == original and actual['cap'] == 900
        assert sha(ROOT/item['output_path']) == item['output_sha256']
        rows = parse_raw((ROOT/item['output_path']).read_text())
        assert canonical_sha256(rows) == item['canonical_sha256']
        assert rows[-1] == item['summary']
        for h in [r for r in rows if 'q' in r]:
            assert physical.encrypt('M61_A4',h['w'],h['q'],h['text'],30) == actual['ct']
            assert physical.decode('M61_A4',h['w'],h['q'],actual['ct'],30) == h['text']
            witnesses += 1;characters += sum(map(len,h['text']))
    scripts = sorted((ROOT/'scripts').glob('jq1056_*.py'))
    for path in scripts:compile(path.read_text(),str(path),'exec')
    attempts = sum(len(list((G/f'controls/{mode}/attempts').glob('*.start.json')))
                   for mode in ['replay','interrupted','uninterrupted'])
    # Every generated output stays ignored. Commit one compact root receipt;
    # the full per-file inventory itself stays in generated storage.
    manifest = [dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))
                for p in sorted(G.rglob('*')) if p.is_file() and p.name != 'MANIFEST1056.json']
    write(G/'MANIFEST1056.json',manifest)
    write(OUT/'GENERATED_MANIFEST1056.json',dict(path=str((G/'MANIFEST1056.json').relative_to(ROOT)),
          sha256=sha(G/'MANIFEST1056.json'),files=len(manifest),bytes=sum(r['bytes'] for r in manifest),
          regeneration=[PYTHON+' -B scripts/jq1056_'+name+'.py'
                        for name in ['prepare','build','controls','decoys','queue','verify','report']],
          python=PYTHON,dependencies='Python standard library; pinned native1021/1015 engines and tables;git',
          rule='Use a fresh task generated output scope for full reproduction. Never delete or overwrite historical scientific outputs to rerun. Copy only exact authenticated source paths from lane2 when needed.'))
    observation = subprocess.check_output(['/Users/vycdev/eyeloop/longjob_runner.sh','status'],text=True).strip()
    write(OUT/'FINAL_RECOUNT1056.json',dict(status='PASS',canonical_replays=16,completed_control_calls=64,
          control_engine_attempts=attempts,diagnostic_calls=3,new_eye_menu_calls=0,
          physical_witnesses=witnesses,physical_characters=characters,
          repeated_completed_calls=0,all_request_hashes_pass=True,script_syntax_checks=len(scripts),
          production_output_directory_absent=True,slot_observation=observation,
          decoy_outcomes={str(x['rank']):x['status'] for x in decoys['results']},
          code_hashes={str(p.relative_to(ROOT)):sha(p) for p in scripts}))
    clock('closeout_checkpoint',status='PASS',control_attempts=attempts,diagnostic_calls=3)

if __name__ == '__main__':main()
