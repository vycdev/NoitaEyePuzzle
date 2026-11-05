"""Pin and copy only allowlisted frozen puzzle packages; no new Eye calls."""
from jq1056_common import *
import shutil
import subprocess

R21 = ROOT/'results/whole_message_1021_20261104'
L2 = Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')
R50 = ROOT/'results/longjob_refill_1050_20261105'

def main():
    clock('stage0_before')
    pins = []
    def pin(path, expected=None):
        path = Path(path)
        actual = sha(path)
        pins.append(dict(path=str(path), expected=expected or actual, sha256=actual,
                         bytes=path.stat().st_size, passed=expected is None or expected == actual))
        if expected is not None and actual != expected:
            write(OUT/'PINS1056.json', dict(status='HASH_MISMATCH', files=pins))
            raise RuntimeError('HASH_MISMATCH: '+str(path))
        return path
    def load(path, expected=None):
        return read(pin(path, expected))
    def copy(path, dest, expected):
        pin(path, expected)
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists():
            shutil.copy2(path, dest)
        pin(dest, expected)
        return str(dest.relative_to(ROOT))
    for name in ['AGENTS.md', 'notes/LONGJOB_REFILL_20261105.md',
                 'notes/WHOLE_MESSAGE_DESIGNS_20261104.md']:
        pin(ROOT/name)
    code = load(R50/'CODE1050.json')
    for name in ['scripts/lj1050_tt1015.py', 'scripts/lj1050_canonical.py']:
        pin(ROOT/name, next(r['sha256'] for r in code['files'] if r['path'] == name))
    load(R50/'DETREPLAY1050.json')
    meta_names = ['REQUEST_DRAFT_1021', 'GATE1021', 'GATE_RESULT1021', 'GATE_PUBLISHED1021',
                  'EYE_RUN1021', 'EYE_RESULT1021', 'EYE_NULL_CERTIFICATES1021',
                  'GATE_OUTPUT_SEAL1021', 'EYE_OUTPUT_SEAL1021', 'PINS1021', 'RECOUNT1021',
                  'GATED_BUILD1021', 'GATE_INPUT_SEAL1021']
    meta = {name: load(R21/(name+'.json')) for name in meta_names}
    gate, proto, draft = (meta[k] for k in ['GATE1021','EYE_RUN1021','REQUEST_DRAFT_1021'])
    assert sha(R21/'GATE1021.json') == proto['gate_sha256'] == meta['GATE_PUBLISHED1021']['gate_sha256']
    assert sha(R21/'EYE_RUN1021.json') == meta['GATE_PUBLISHED1021']['eye_sha256']
    assert meta['GATE_RESULT1021']['passed'] and meta['GATE_RESULT1021']['plant_passes'] == 4
    for path, expected in gate['files'].items(): pin(ROOT/path, expected)
    manifest = {}
    for n in range(3):
        manifest.update({x['path']:x for x in load(R21/f'BULK_MANIFEST1021_0{n}.json')})
    prefix = 'results/whole_message_1021_20261104/generated/'
    package = {}
    def old(name, dest=None):
        rel = prefix+name
        package[name] = copy(L2/rel, G/'package1021'/(dest or name), manifest[rel]['sha256'])
        return ROOT/package[name]
    old('gated', 'engine')
    old('tables/A27.actions', 'tables/27_M61_A4.actions')
    old('EYE_MENU1021.json'); old('REQUEST_DRAFT_1021.json'); old('calls1021.jsonl')
    old('EYE_INPUT1021.json')
    assert sha(ROOT/package['gated']) == gate['binary_sha256']
    assert sha(ROOT/package['EYE_MENU1021.json']) == proto['mapped_menu_sha256'] == draft['mapped_menu_sha256']
    assert sha(ROOT/package['REQUEST_DRAFT_1021.json']) == draft['bulk_sha256']
    original = Path(proto['original_menu_path'])
    package['original_menu'] = copy(original, G/'package1021/original_menu.json', proto['original_menu_sha256'])
    rows = [json.loads(l) for l in (ROOT/package['calls1021.jsonl']).read_text().splitlines()]
    byname = {r['tag']:r for r in rows}
    selected = [r for r in rows if r['tag'].startswith('GATE_p')]
    assert len(selected) == 12
    selected += [byname['EYE_PARENT_R'+r] for r in ['0001','0200','0400','0638']]
    spec = dict(mode='COMPLETED1021_REPLAY', calls=[])
    null_seal = {r['tag']:r['sha256'] for r in meta['EYE_OUTPUT_SEAL1021']['outputs']}
    historical = []
    # Authenticate all completed Eye-parent nulls and completed parent ranks.
    for r in rows:
        if not r['tag'].startswith(('EYE_NULL','EYE_PARENT_')): continue
        ip, op = old('inputs/'+r['tag']+'.in'), old('outputs/'+r['tag']+'.jsonl')
        assert sha(ip) == r['input_sha256'] and sha(op) == r['output_sha256'] == null_seal[r['tag']]
        out = [json.loads(l) for l in op.read_text().splitlines()]
        assert out[-1]['status'] == 'EMPTY' and out[-1]['exhaustive'] and out[-1]['hits'] == 0
        historical.append(dict(tag=r['tag'], input_sha256=sha(ip), output_sha256=sha(op)))
    assert sum(r['tag'].startswith('EYE_NULL') for r in historical) == 400
    assert sum(r['tag'].startswith('EYE_PARENT') for r in historical) == 638
    for r in selected:
        ip, op = old('inputs/'+r['tag']+'.in'), old('outputs/'+r['tag']+'.jsonl')
        assert sha(ip) == r['input_sha256'] and sha(op) == r['output_sha256']
        spec['calls'].append(dict(source_name=r['tag'], A=r['A'],
             input_path=str(ip.relative_to(ROOT)), output_path=str(op.relative_to(ROOT)),
             input_sha256=sha(ip), output_sha256=sha(op)))
    write(G/'controls/REPLAY_LIST.json', spec)
    write(OUT/'HISTORICAL_NULLS1056.json', dict(status='PASS', calls=400, all_exhaustive_empty=True,
          completed_parent_calls=638, completed_parent_caps=0, authenticated=historical))
    package['replay_list'] = str((G/'controls/REPLAY_LIST.json').relative_to(ROOT))
    # Pin the unchanged1015 engine and the terminal collection before diagnostic use.
    h15 = load(ROOT/'results/longjob_handover_1045_20261105/HASHES1015.json')
    for r in h15['files']:
        if r['path'].endswith(('generated/engine','30_M61_A4.actions','scripts/tol1001_physical.py')):
            pin(ROOT/r['path'], r['expected'])
    collected = load(R50/'COLLECTED1015.json')
    load(R50/'RECOUNT_COLLECTED1015.json')
    cm = load(R50/'generated/COLLECTED_MANIFEST1015.json', collected['manifest_sha256'])
    cmap = {x['path']:x['sha256'] for x in cm}
    source = Path(collected['source'])
    decoys = []
    # The terminal1015 copy is unrelated to the protected running1009 copy.
    for row in cm:
        p = Path(row['path'])
        if p.parent.name != 'calls': continue
        c = load(p, row['sha256'])
        if c['arm'] == 'TT_A30' and c['rank'] in [2078,2946,3898]:
            assert c['kind'] == 'D1' and not c['exhaustive'] and not c['hits']
            op = source/c['output_path']; pin(op,c['output_sha256'])
            ip = op.with_suffix('.in'); pin(ip,cmap[str(ip)])
            dest = G/f'decoys/r{c["rank"]}_60.in'
            decoys.append(dict(rank=c['rank'], source_call=str(p), source_output_sha256=sha(op),
                              input_path=copy(ip,dest,sha(ip)), input_sha256=sha(ip)))
    assert sorted(x['rank'] for x in decoys) == [2078,2946,3898]
    write(OUT/'DECOY_INPUTS1056.json', decoys)
    essential = ['gated','tables/A27.actions','EYE_MENU1021.json','REQUEST_DRAFT_1021.json',
                 'calls1021.jsonl','EYE_INPUT1021.json','original_menu','replay_list']
    package = {k:package[k] for k in essential}
    write(OUT/'PACKAGE1056.json', dict(paths=package,
          payload_hashes={v:sha(ROOT/v) for v in package.values()},
          settings=dict(cap=60,limit=1,A=27,e=1,orth=True),
          metadata={str((R21/(n+'.json')).relative_to(ROOT)):sha(R21/(n+'.json')) for n in meta_names}))
    observation = subprocess.check_output(['/Users/vycdev/eyeloop/longjob_runner.sh','status'],text=True).strip()
    write(G/'ALL_PIN_CHECKS1056.json', pins)
    write(OUT/'PINS1056.json', dict(status='PASS',start_utc=START,pin_checks=len(pins),
          files_path=str((G/'ALL_PIN_CHECKS1056.json').relative_to(ROOT)),
          files_sha256=sha(G/'ALL_PIN_CHECKS1056.json'),
          running_slot_observation=observation,workers_local=1,awake_cap_seconds=9000,
          protected1009_access='status only; no copy or other protected alias read',
          owned=['scripts/jq1056_*','results/jobqueue_1056_20261105/',
                 'notes/JOBQUEUE_READY_20261105.md','notes/pending/step1056_IDEAS_ROWS.md']))
    clock('stage0_checkpoint',pin_checks=len(pins),replay_calls=len(selected),decoy_inputs=len(decoys))

if __name__ == '__main__': main()
