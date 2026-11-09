"""Independent administrative filename/seed-scope check; no scientific inputs."""
from cr1235_common import *

def main():
    setup();clock('reservation_scope_verification');old=read(G/'reservation_audit.json');before={e['path']for e in old['metadata']}
    names=subprocess.check_output(['git','ls-files','-z',':(glob)**/*[Rr][Ee][Ss][Ee][Rr][Vv][Aa][Tt][Ii][Oo][Nn]*',':(exclude)scratch/**',':(exclude).git/**']).decode().split('\0')
    names={p for p in names if p and'reservation'in Path(p).name.lower()and not p.startswith(str(R.relative_to(ROOT))+'/')}
    # Only files present at the original pre-plant revision are relevant.
    original=set(subprocess.check_output(['git','ls-tree','-r','--name-only',old['revision'],'--',*sorted(names)],text=True).splitlines())
    assert original==before,dict(missing=sorted(original-before),extra=sorted(before-original))
    intervals=[];values=set()
    def visit(x):
        if isinstance(x,dict):
            for v in x.values():visit(v)
        elif isinstance(x,list):
            if len(x)==2 and all(type(a)==int for a in x)and min(x)>100000 and x[0]<=x[1]:intervals.append(x)
            for v in x:visit(v)
        elif type(x)==int:values.add(x)
    for e in old['metadata']:
        assert pin(ROOT/e['path'])==e
        try:visit(read(ROOT/e['path']))
        except ValueError:pass
    lo,hi=612350000000,612350999999;overlaps=[(a,b)for a,b in intervals if not(hi<a or b<lo)];points=[v for v in values if lo<=v<=hi]
    assert not overlaps and not points
    dump('RESERVATION_SCOPE_CHECK1235',dict(utc=utc(),status='PASS',original_preplant_revision=old['revision'],preplant_files=len(before),all_root_case_insensitive_any_suffix_filename_matches=len(original),missing_files=[],conservative_all_integer_pair_seed_intervals=len(intervals),point_or_interval_collisions=[],timing='Independent check after plants began; no filename missing from original preplant audit. Stronger seed traversal ignores field names and again finds no overlap. This does not regrade any scientific result or supply recovery gate credit.',private_or_scientific_payloads_read=False))
    checkpoint('administrative allroot reservation scope and conservative seed verification')

if __name__=='__main__':main()
