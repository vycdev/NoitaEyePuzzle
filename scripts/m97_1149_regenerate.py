"""Rebuild missing synthetic development packets at the delivered commit.

No downloads, Git mutations, old Eye data or private inputs. Retained
quarantine/timing logs are historical debugging evidence, not regenerated.
"""
from m97_1149_admission import *
def main():
    for p in read(R/'NUMERICAL_PINS1149.json')['files']:assert pin(p['path'])==p
    for bid in (11,84):
        dst=G/f'books/TRAIN{bid}.txt';expected=next(x for x in read(R/'PROPOSALS1149.json')['source_books'] if x['path']==str(dst.relative_to(ROOT)))
        if not dst.exists():
            src=ROOT/f'generated/fs1076/books/TRAIN{bid}.txt';dst.write_bytes(src.read_bytes())
        assert pin(dst)==expected
    lib=None;count=0
    for row in read(R/'KILL_TABLE1149.json')['rows']:
        for c in row['cases']:
            path=ROOT/c['artifact']['path']
            if not path.exists():
                seed=1149010000+c['case'];key=draw(row['id'],seed);bid=(11,84)[c['case']]
                pt,prov=source(row['id'],key,(G/f'books/TRAIN{bid}.txt').read_text()[:12000],seed)
                z=dict(model=row['id'],key=key,seed=seed,provenance=prov)
                if pt is not None:
                    if lib is None:lib=prepare()
                    ct=encode(row['id'],key,pt);ms=measures(lib,ct);z.update(plaintext=pt,ciphertext=ct,metrics=ms,checks=invariant_checks(ms))
                write(path,z)
            assert pin(path)==c['artifact'];count+=1
    print('PASS: exact retained/regenerated development packets',count)
    if '--replay' in sys.argv:
        import m97_1149_common as common
        common.START=dt.datetime.now(dt.timezone.utc)
        from m97_1149_verify import controls,replay,f_witnesses
        controls();f_witnesses();replay()
if __name__=='__main__':main()
