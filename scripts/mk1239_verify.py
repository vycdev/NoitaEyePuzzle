"""Independent finite key-set audit and compact task-artifact manifests."""
from mk1239_models import *
def finite():
    setup();clock('finite_unknown_key_sets');pushed('ADMISSION1239');rows=[]
    for d in designs():
        for j in range(4):
            r=random.Random(1239004000000+100*d['index']+j);key=r.randrange(256);sig=sigma(d,key);p=[[r.randrange(27) for _ in range(4)] for _ in L];ct=encode(d,sig,p)
            if j%2:ct[3][2]=(ct[3][2]+1)%83
            meta=scan(d,ct,'finite_'+d['name']+'_'+str(j),count=256);native={int(line.split()[0]):list(map(int,line.split()[1:])) for line in (ROOT/meta['output']['path']).read_text().splitlines()};exact={}
            # Independent forward-deck enumeration has no native inverse state.
            for k in range(256):
                dec=independent_decode(d,sigma(d,k),ct)
                if dec is not None:exact[k]=sum(render(d,dec,True),[])
            assert native==exact,(d['name'],j);rows.append(dict(name=d['name'],case=j,complete_keys=256,legal_keys=len(exact),match=True))
    dump('FINITE1239',dict(utc=utc(),rows=rows,packets=len(rows),complete_key_trials=256*len(rows),status='PASS'));checkpoint('verify exhaustive key and plaintext sets against independent forward decks')
def manifest():
    setup();clock('artifact_manifest');files=[];total=0
    for p in sorted(G.rglob('*')):
        if p.is_file():q=pin(p);files.append(q);total+=q['bytes']
    assert total<3*1024**3,'BULK_CAP';dump('GENERATED_MANIFEST1239',dict(utc=utc(),files=files,bytes=total,cap_bytes=3*1024**3,regenerate='python -B scripts/mk1239_stage0.py reservations; python -B scripts/mk1239_stage0.py pins; python -B scripts/mk1239_stage0.py sources; clang++ -std=c++17 -O3 scripts/mk1239_native.cpp -o generated/mk1239/decoder; follow prepare/main, freeze/gates/grade_gates/actual/literals in task scripts, with prospective pushes at every freeze and seal. Do not overwrite historical cohorts.'))
if __name__=='__main__':globals()[sys.argv[1]]()
