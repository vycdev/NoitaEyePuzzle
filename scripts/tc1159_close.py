"""Serial replay, clean synthetic reconstruction, report and final Git delivery."""
from tc1159_common import *

def manifest():
    files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    write(R/'GENERATED_MANIFEST1159.json',dict(files=files,total_bytes=sum(p['bytes'] for p in files),bulk_ignored=True,scope='Owned generated/tc1159 only; all sources, inputs, outputs, binaries, temp/cache and reproduction artifacts. No original Eye read.',regeneration='PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/tc1159_reproduce.py --destination generated/tc1159/reproduction_NEW'))

def main():
    clock('stage5_before');memory('stage5')
    assert read(R/'EYE_VERDICT1159.json')['readable'] is False,'Handle any readable Eye output explicitly before generic closeout.'
    subprocess.run([sys.executable,'scripts/tc1159_replay.py'],check=True,cwd=ROOT)
    manifest()
    destination=G/'reproduction_verify';assert not destination.exists()
    subprocess.run([sys.executable,'scripts/tc1159_reproduce.py','--destination',str(destination)],check=True,cwd=ROOT)
    clean=read(destination/'REPRODUCTION1159.json');assert clean['status']=='PASS';write(R/'REPRODUCE_FRESH1159.json',clean)
    subprocess.run([sys.executable,'scripts/tc1159_report.py'],check=True,cwd=ROOT)
    eye_status=read(R/'EYE_VERDICT1159.json')['eye']['status']
    outcome='the one frozen Eye legality run remains unresolved at its resource cap' if eye_status=='CAPPED' else 'the one frozen Eye legality run returned '+eye_status
    p=ROOT/'notes/TCDEC3_20261107.md';s=p.read_text();lead='\n\n**No readable Eye text appeared. E1 passed the exact reduced checks; '+outcome+'.**'
    first,rest=s.split('\n',1)
    if not rest.startswith(lead):s=first+lead+'\n'+rest
    s+='\nThe clean owned-directory reconstruction passed for '+str(clean['source_key_packets'])+'synthetic source/key packets, '+str(clean['strict_synthetic_nulls'])+'strict synthetic nulls and '+str(clean['frozen_ladder_inputs'])+'attempted frozen rung inputs, with zero original/cached Eye reads and zero solver calls. The eight source books were verified by their pinned hashes.\n'
    p.write_text(s)
    parsed=[]
    for path in sorted((ROOT/'scripts').glob('tc1159_*.py')):ast.parse(path.read_text());parsed.append(pin(path))
    subprocess.run(['git','diff','--check'],check=True,cwd=ROOT)
    manifest()
    commits=subprocess.check_output(['git','log','--format=%h %s','-20'],text=True)
    write(R/'DELIVERY1159.json',dict(status='REPLAYS_AND_RECONSTRUCTION_COMPLETE',utc=dt.datetime.now(dt.timezone.utc).isoformat(),awake_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds(),all_owned_python_parsed=len(parsed),source=parsed,replay=pin(R/'REPLAY1159.json'),clean_reconstruction=pin(R/'REPRODUCE_FRESH1159.json'),manifest=pin(R/'GENERATED_MANIFEST1159.json'),whitespace_check='PASS',owner_gate=read(R/'OWNER_GATE1159.json')['status'],readable=False,stage_commits=commits,final_checkpoint='The next checked command builds the map, runs its tests, stages owned paths, checks artifact budget, commits and pushes with rebase retries. Any nonzero result stops delivery.',preservation='No AGENTS.md edits, private fixture, scratch search, historical Eye answer, other-clone write, game/save/login, global install, system/power setting/log, unrelated-process intervention, contact or external research post.'))
    clock('stage5_verified_before_final_checkpoint',regenerated=clean['source_key_packets'])
    subprocess.run([sys.executable,'scripts/tc1159_checkpoint.py','stage5 replay reconstruction and close unresolved TC4 search'],check=True,cwd=ROOT)
    print('FINAL_COMMIT',subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),flush=True)

if __name__=='__main__':main()
