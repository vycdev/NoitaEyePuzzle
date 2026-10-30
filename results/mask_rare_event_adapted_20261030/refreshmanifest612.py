"""Refresh bulk authentication only after redirected log writers have exited."""
from engine612 import *
def run():
    files=[];cache=[]
    for f in sorted(G.rglob('*')):
        if not f.is_file():continue
        row=dict(path=str(f.relative_to(P)),bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest());(cache if 'pycache' in f.parts else files).append(row)
    save(P/'GENERATED_MANIFEST.json',dict(files=files,scientific_bulk_logs_and_binaries_bytes=sum(x['bytes'] for x in files),bytecode_cache=dict(files=len(cache),bytes=sum(x['bytes'] for x in cache),digest=hashlib.sha256(canonical(cache).encode()).hexdigest()),regeneration='REPRODUCE.md'))
    code=sorted([*P.glob('*.py'),*P.glob('*.cpp'),*P.glob('*.cjs'),*P.glob('reference/*')]);save(P/'CODE_SEAL.json',[dict(path=str(f.relative_to(P)),bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest()) for f in code if f.is_file()])
    pins=json.loads((P/'IMPLEMENTATION_SEAL.json').read_text());changes=[]
    core={'adapted612.cpp','engine612.py','bridge612.py','newcontrols612.py','controls612.py','finalizer612.py','study612.py','runcontrols612.py','PROTOCOL.json','CENSUS_SELECTION.json','BOOKS.json'}
    for f in pins['files']:
        now=hashlib.sha256((P/f['path']).read_bytes()).hexdigest()
        if now!=f['sha256']:changes.append(dict(path=f['path'],sealed_sha256=f['sha256'],final_sha256=now))
    assert not any(x['path'] in core for x in changes)
    assert hashlib.sha256((G/'adapted612').read_bytes()).hexdigest()==pins['binary']['sha256']
    save(P/'CODE_EVOLUTION.json',dict(numerical_core_unchanged_after_freeze=True,changed_after_freeze=changes,qualification='Verification replay, factual report coverage and proof-helper import order changed. Independent truth checker added after control miss without new stochastic draws or gate relaxation. Estimator and control numerical core remain identical.',fix_and_rerun_used=False))
    for f in files:assert hashlib.sha256((P/f['path']).read_bytes()).hexdigest()==f['sha256']
    print(canonical(dict(manifest_files=len(files),manifest_bytes=sum(x['bytes'] for x in files),all_hashes_verified=True,core_seal_verified=True)))
if __name__=='__main__':run()
