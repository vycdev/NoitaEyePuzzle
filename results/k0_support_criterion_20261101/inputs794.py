print('794_INPUTS_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common794 import *
H = ROOT/'results/arc_parity_20261101'
CONSTRUCTORS = [
 ROOT/'results/eye_map_source_20261030/machine740.cjs',
 ROOT/'results/eye_map_source_20261030/generated/closure/vendor/results/marathon31_delayed_commit_20261030/core.cjs',
 ROOT/'results/eye_map_source_20261030/generated/closure/vendor/results/marathon31_delayed_commit_20261030/tc109.cjs',
 ROOT/'results/eye_map_source_20261030/generated/closure/vendor/results/lf4_k0_fresh_replication_20261030/encoders.cjs',
 H/'keys788.cjs',
]
def run():
    checkpoint('input_precheck_before')
    pins=read(H/'INPUT_PINS.json')
    extra=read(H/'ADDITIONAL_PINS.json')
    print('PIN_TOP_KEYS',list(pins),list(extra),flush=True)
    matches=[]
    def walk(x,path=''):
        if isinstance(x,dict):
            if 'sha256' in x:
                matches.append((path,x))
            for k,v in x.items():
                walk(v,path+'/'+str(k))
        elif isinstance(x,list):
            for i,v in enumerate(x):walk(v,path+'/'+str(i))
    walk(pins);walk(extra)
    manifest=read(H/'GENERATED_MANIFEST.json')
    manifest_path=ROOT/manifest['path']
    assert manifest_path.exists() and sha(manifest_path)==manifest['sha256']
    saved_entries={}
    with manifest_path.open() as f:
        for line in f:
            r=json.loads(line)
            saved_entries[r['path']]=r
    require_pins=H/'generated/precheck_rehearsal_attempt2/part0/keys1/pins.json'
    pin_entry=saved_entries[str(require_pins.relative_to(ROOT))]
    assert sha(require_pins)==pin_entry['sha256']
    require_rows=read(require_pins)
    for r in require_rows:
        matches.append((r['path'],r))
    final_code_manifest=read(H/'FINAL_CODE_PINS.json')
    matches.append((str(H/'keys788.cjs'),final_code_manifest['files']['keys788.cjs']))
    out=[]
    for p in CONSTRUCTORS:
        h=sha(p)
        m=[(s,v) for s,v in matches if (str(p) in s or str(p.relative_to(ROOT)) in s or v.get('path')==str(p)) and v.get('sha256')==h]
        # keys788 is named by the generated require-import manifest, not all INPUT_PINS versions.
        out.append(dict(path=str(p.relative_to(ROOT)),sha256=h,bytes=p.stat().st_size,pin_matches=[s for s,v in m]))
        assert m,('constructor not named with matching hash in exact historical manifests',str(p))
    census=read(H/'K0_FRAME_CENSUS.json')
    for x in (census,manifest):
        p=ROOT/x['path']
        assert p.exists() and sha(p)==x['sha256']
    print('CENSUS_META',{k:v for k,v in census.items() if k not in ('cycle_types','plain_RA12_attempts')},flush=True)
    with (ROOT/census['path']).open() as f:
        first=json.loads(next(f))
    print('FIRST_FRAME_KEYS',list(first),flush=True)
    allow=[]
    with (ROOT/manifest['path']).open() as f:
        for line in f:
            r=json.loads(line)
            p=str(r.get('path',''))
            if 'K0_frames' in p or p.endswith('/keys1/pins.json') or p.endswith('/keys1/keys.jsonl'):
                allow.append(r)
    write(D/'INPUT_PINS.json',dict(constructors=out,
       historical_receipts=[dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size)
          for p in [H/'K0A_ATTEMPTS_REPLAY.json',H/'K0_FRAME_CENSUS.json',H/'INPUT_PINS.json',H/'ADDITIONAL_PINS.json',H/'REPRODUCE.md',H/'GENERATED_MANIFEST.json']],
       census_input={k:v for k,v in census.items() if k in ('n','path','sha256','bytes','scope')},
       generated_manifest=manifest,constructor_require_manifest=pin_entry))
    write(G/'manifest_frame_candidates.json',allow)
    print('MANIFEST_CANDIDATES',canonical(allow[:6]),flush=True)
    checkpoint('input_precheck_complete',constructors=len(out),census_rows=census['n'])
if __name__=='__main__':run()
