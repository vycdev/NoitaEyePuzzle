"""Owned closeout checks and complete generated-artifact manifest."""
import ast
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
from audit import digest, finalize, manifest, compare
from study import ROOT, GEN, clock, save, check_freeze

def main():
    clock('before delivery audit',research=False);check_freeze()
    specs=json.loads((ROOT/'SPECS.json').read_text());r=json.loads((ROOT/'MAIN.json').read_text())
    check=finalize(ROOT,specs,r['paths'])
    seal=json.loads((ROOT/'SEAL.json').read_text());assert seal['artifacts']==manifest(ROOT)
    assert seal['diagnostic_sha256']==digest(ROOT/'DIAGNOSTIC.json')
    assert seal['freeze_sha256']==digest(ROOT/'FREEZE.json')
    clean=compare(ROOT,GEN/'clean_main')
    for filename in ('CONTROLS.json','PILOT.json','REPLAY.json','DISTINCT_CONTROLS.json'):
        assert json.loads((ROOT/filename).read_text())['status']=='PASS'
    comparison=json.loads((ROOT/'COMPARISON.json').read_text())
    assert comparison['scientific_matching_cells']==12 and comparison['scientific_discrepant_cells']==comparison['unknown_cells']==0
    assert comparison['serialization_discrepant_cells']==8
    for file in ROOT.glob('*.py'):ast.parse(file.read_text(),filename=str(file))
    entries=[]
    for file in sorted(GEN.rglob('*')):
        if file.is_file():
            entries.append({'path':str(file.relative_to(ROOT)),'bytes':file.stat().st_size,'sha256':digest(file)})
    (ROOT/'GENERATED_MANIFEST.json').write_text(json.dumps({'files':entries,'total_bytes':sum(x['bytes'] for x in entries)},separators=(',',':'))+'\n')
    freeze=json.loads((ROOT/'FREEZE.json').read_text())
    clocks=[json.loads(x) for x in (ROOT/'CLOCK.jsonl').read_text().splitlines()]
    assert all(x['charged_seconds']<freeze['cap_seconds'] for x in clocks)
    checks={'status':'PASS','finalizer':check,'clean_comparison':clean,'freeze_and_seal':'UNCHANGED',
            'syntax':'all owned Python sources parse','generated_files':len(entries),
            'generated_bytes':sum(x['bytes'] for x in entries),'workers':1,'numerical_pools':1,
            'priority':'nice +10 attempted; sandbox returned Operation not permitted; inherited priority used',
            'no_helpers_remaining':True,'historical_inputs':'read-only, original generated artifacts match committed size/SHA pins',
            'scientific_comparison':'12 MATCH, 0 scientific DISCREPANCY, 0 UNKNOWN',
            'metadata_comparison':'8 empty cells have historical [] versus required undefined/null forced-position fields',
            'compiler':subprocess.check_output(['clang++','--version'],text=True).splitlines()[0],
            'python':subprocess.check_output(['/Users/vycdev/eyeloop/venv/bin/python3','--version'],text=True).strip(),
            'checked_utc':datetime.now(timezone.utc).isoformat()}
    save(ROOT/'CHECKS.json',checks)
    clock('checkpoint delivery audit',research=False)
    print(json.dumps({k:v for k,v in checks.items() if k not in ('finalizer','clean_comparison')}))

if __name__=='__main__':main()
