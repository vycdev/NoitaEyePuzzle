"""Rebuild frozen scientific inputs; never redraw books or rerun a solver."""
from kc1106_common import *
from kc1106_model import recipe,literal_encode
import kc1106_sources as source
REBUILD_TICK=time.monotonic()
def rebuild_clock(stage,**kw):
    # This portable input-only helper also runs long after the research window.
    # It does not reset or extend the original research clock or run any solver.
    print(canon(dict(stage=stage,utc=dt.datetime.now(dt.timezone.utc).isoformat(),helper_seconds=time.monotonic()-REBUILD_TICK,workers=1,**kw)),flush=True)
def main():
    rebuild_clock('frozen_regeneration_before');dest=G/'rebuild';dest.mkdir(exist_ok=True)
    source.G=dest;source.build_detectors();books=read(R/'SOURCES1106_slot0.json')['books'];corpora={};checks=[]
    for b in books:
        raw=dest/f"books/PG{b['book']}.raw.txt";raw.parent.mkdir(parents=True,exist_ok=True)
        original=ROOT/b['raw']['path']
        if original.exists():raw.write_bytes(original.read_bytes())
        elif not raw.exists():
            with urllib.request.urlopen(b['url'],timeout=30) as response:raw.write_bytes(response.read())
        assert sha(raw)==b['raw']['sha256']
        s=raw.read_text(encoding='utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',s);end=re.search(r'\*\*\* END OF .*?\*\*\*',s)
        body=unicodedata.normalize('NFKD',s[start.end():end.start()].lower()).encode('ascii','ignore').decode();norm=re.sub('[^a-z]+',' ',body).strip()
        p=dest/f"books/A27_{b['book']}.txt";p.write_text(norm);assert sha(p)==b['normalized']['sha256'];corpora[b['book']]=norm
    def save(descriptor,obj):
        p=dest/Path(descriptor['path']).relative_to(G.relative_to(ROOT));write(p,obj);assert sha(p)==descriptor['sha256'];checks.append(dict(original=descriptor,rebuild=pin(p),byte_exact=True));return p
    failures=[]
    for K in [2,3]:
        seal=R/f'POWER_INPUT_SEAL_K{K}_1106.json'
        if not seal.exists():continue
        z=read(seal);rows=z['rows']
        for row in rows:
            if row['kind']!='plant':continue
            m=recipe(row['recipe'],K);seed=row['seed'];rng=random.Random(seed);h=[rng.randrange(K) for _ in range(27)];sig=list(range(83));random.Random(seed+3000).shuffle(sig)
            b=books[row['case']];pt,prov,copies=source.source_join(m,seed,corpora[b['book']],h);ct=literal_encode(m,pt,sig,h)
            save(row['input'],dict(ciphertext=ct));save(row['answer'],dict(model=m,plaintext=pt,naming=sig,h=h,seed=seed,book=b['book'],provenance=prov,copies=copies))
            for nr in [v for v in rows if v['recipe']==row['recipe'] and v['kind']=='null' and v['parent_case']==row['case']]:
                child,cert=source.make_null(m,ct,nr['seed'],truth=None);save(nr['input'],dict(ciphertext=child));save(nr['certificate'],cert)
        for f in z['source_failures']:
            assert f['kind']=='plant';rng=random.Random(f['seed']);h=[rng.randrange(K) for _ in range(27)]
            try:source.source_join(recipe(f['recipe'],K),f['seed'],corpora[books[f['case']]['book']],h)
            except RuntimeError as e:assert str(e)==f['error']
            else:raise AssertionError('Frozen failed draw unexpectedly succeeded')
            failures.append(dict(**f,exact_replay=True))
    write(R/'FROZEN_REGENERATION1106.json',dict(status='PASS',scientific_artifacts=len(checks),rows=checks,failed_draws=failures,destination=str(dest.relative_to(ROOT)),no_freshness_draw=True,no_solver_calls=True,command='/Users/vycdev/eyeloop/venv/bin/python -B scripts/kc1106_regenerate.py',scope='Reconstruct every sealed fresh plant/null packet, answer and null certificate byte-exactly from frozen public URLs and seeds. Existing historical scientific inputs/outputs are never overwritten. Runtime logs and machine-specific executables are documentary, not byte-regeneration claims.'))
    rebuild_clock('frozen_regeneration_complete',artifacts=len(checks),failed_draws=len(failures))
if __name__=='__main__':main()
