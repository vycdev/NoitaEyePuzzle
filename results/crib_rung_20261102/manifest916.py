"""Hash all owned artifacts; a manifest excludes its own circular digest."""
from common916 import *
def run(log=True):
    if log:clock('artifact_manifest_before')
    rows=[]
    for p in sorted(G.rglob('*')):
        if p.is_file():rows.append(pin(p))
    write(D/'GENERATED_MANIFEST.json',dict(files=rows,total_bytes=sum(r['bytes'] for r in rows),regeneration='See REPRODUCE.md. Source, seed and solver input pins are deterministic; timings and compiled Mach-O identifiers are platform-dependent.'))
    compact=[]
    for p in sorted(D.rglob('*')):
        if p.is_file() and 'generated' not in p.relative_to(D).parts and p.name not in ['ARTIFACT_HASHES.json','CLOCK.jsonl']:
            compact.append(pin(p))
    note=ROOT/'notes/CRIB_RUNG_20261102.md'
    if note.exists():compact.append(pin(note))
    write(D/'ARTIFACT_HASHES.json',dict(files=compact,exclusions=['this self-referential manifest','append-only CLOCK.jsonl, hashed in CLOSE.json at final checkpoint','shared IDEAS/research map, versioned by Git'],utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
    if log:clock('artifact_manifest_complete',generated_files=len(rows),generated_bytes=sum(r['bytes'] for r in rows),compact_files=len(compact))
if __name__=='__main__':run('--no-clock' not in sys.argv)
