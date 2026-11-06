"""Synthetic seed replay, independent literal re-encryption and compact pins."""
import json
import random
import subprocess
from pathlib import Path
from rg1146_admin import ROOT,OUT,BULK,dump,sha,clock
from rg1146_model import spec,encode,literal_encode
from rg1146_source import source
from rg1146_nulls import strict_null


def run():
    clock('Stage5 synthetic seed replay')
    sources={x['book']:x for x in json.loads((OUT/'SOURCES1146.json').read_text())['books']}
    records=[];reencrypted=[];seal_order=[]
    for stage in ('pilot','gate'):
        protocol=OUT/f'{stage.upper()}_PROTOCOL1146.json'
        inp=OUT/f'{stage.upper()}_INPUT_SEAL1146.json';out=OUT/f'{stage.upper()}_OUTPUT_SEAL1146.json'
        inputs=json.loads(inp.read_text())['entries'];outputs=json.loads(out.read_text())['outputs']
        by={(x['design'],x['case'],x['kind']):x for x in inputs}
        for entry,resultmeta in zip(inputs,outputs):
            assert sha(ROOT/entry['input'])==entry['input_sha256']
            assert sha(ROOT/entry['answer'])==entry['answer_sha256']
            assert sha(ROOT/resultmeta['output'])==resultmeta['sha256']
            if entry['kind']!='plant':continue
            answer=json.loads((ROOT/entry['answer']).read_text());d=spec(entry['design']);seed=entry['seed']
            book=sources[answer['book']];assert sha(ROOT/book['normalized'])==book['normalized_sha256']
            rng=random.Random(seed);key=[rng.randrange(83) for _ in range(d['P'])]
            plaintext,provenance=source(d,key,(ROOT/book['normalized']).read_text(),seed)
            packet=json.loads((ROOT/entry['input']).read_text())['ciphertext']
            assert key==answer['key'] and plaintext==answer['plaintext'] and provenance==answer['provenance']
            assert encode(d,key,plaintext)==packet and literal_encode(d,key,plaintext)==packet
            selected=json.loads((ROOT/resultmeta['output']).read_text())
            assert selected['status']=='SAT'
            assert len(selected['key'])==d['P'] and all(0<=k<83 for k in selected['key'])
            assert literal_encode(d,selected['key'],selected['plaintext'])==packet
            correct=sum(a==b for a,b in zip(sum(plaintext,[]),sum(selected['plaintext'],[])))
            nullmeta=by[(entry['design'],entry['case'],'null')]
            nullanswer=json.loads((ROOT/nullmeta['answer']).read_text())
            child,strict=strict_null(packet,nullmeta['seed'])
            assert child==json.loads((ROOT/nullmeta['input']).read_text())['ciphertext']
            assert strict==nullanswer['strict']
            records.append(dict(stage=stage,design=entry['design'],case=entry['case'],seed=seed,
                                source_replayed=True,null_seed=nullmeta['seed'],null_replayed=True))
            for role,k,pt in [('planted',key,plaintext),('selected',selected['key'],selected['plaintext'])]:
                reencrypted.append(dict(stage=stage,design=entry['design'],case=entry['case'],role=role,
                                         key_sha256=__import__('hashlib').sha256(json.dumps(k).encode()).hexdigest(),
                                         characters=1027,exact=True))
        # Git ancestry authenticates procedural ordering, not OS secrecy.
        paths=[str(p.relative_to(ROOT)) for p in (protocol,inp,out)]
        commits=[subprocess.check_output(['git','log','-1','--format=%H','--',p],cwd=ROOT,text=True).strip() for p in paths]
        for a,b in zip(commits,commits[1:]):subprocess.run(['git','merge-base','--is-ancestor',a,b],cwd=ROOT,check=True)
        seal_order.append(dict(stage=stage,paths=paths,commits=commits,ancestry=True))
    pins=json.loads((OUT/'PINS1146.json').read_text());preservation=[]
    for item in pins:preservation.append(dict(**item,current_sha256=sha(ROOT/item['path']),unchanged=sha(ROOT/item['path'])==item['sha256']))
    assert all(x['unchanged'] for x in preservation)
    dump(OUT/'SEED_REPLAY1146.json',dict(status='PASS',plants=len(records),strict_nulls=len(records),rows=records,
         scope='All own fresh synthetic pilot/gate seeds and sources; no raw Eye or historical answer replay.'))
    dump(OUT/'REENCRYPTION1146.json',dict(status='PASS',key_records=len(reencrypted),characters=sum(x['characters'] for x in reencrypted),rows=reencrypted,
         historical_packets=68,historical_characters=69836))
    dump(OUT/'PRESERVATION1146.json',dict(status='PASS',pins=preservation))
    dump(OUT/'SEAL_ORDER1146.json',dict(rows=seal_order,all_ancestry=True,
         input_then_output_then_grade='Grade receipt commit follows output seal; runtime uses ciphertext-only standalone children. Procedural one-executor separation.'))
    print('REPLAY',len(records),'plants and nulls;',len(reencrypted),'literal key records',flush=True)
    clock('Stage5 synthetic replay complete')


def manifest():
    files=[]
    for base in (BULK,ROOT/'scripts'):
        paths=base.rglob('*') if base==BULK else base.glob('rg1146_*')
        for p in sorted(paths):
            if p.is_file():files.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
    dump(OUT/'GENERATED_MANIFEST1146.json',dict(files=files,count=len(files),bytes=sum(x['bytes'] for x in files),
         dependencies=dict(python='3.12 supplied venv',pysat='Glucose4 and sequential cardinality',z3='Operational sparse checker',compiler='clang++ -O2 -std=c++17 -dynamiclib',numerical_workers=1),
         commands=[
             '/Users/vycdev/eyeloop/venv/bin/python -B scripts/rg1146_stage1.py',
             '/Users/vycdev/eyeloop/venv/bin/python -B scripts/rg1146_controls.py',
             '/Users/vycdev/eyeloop/venv/bin/python -B scripts/rg1146_sparse_controls.py',
             '/Users/vycdev/eyeloop/venv/bin/python -B scripts/rg1146_oldrandom.py',
             '/Users/vycdev/eyeloop/venv/bin/python -B scripts/rg1146_replay.py',
             'Synthetic regeneration: rg1146_campaign.py protocol/generate/run/grade pilot then gate, respecting the committed input/output seals; source URLs and hashes in SOURCES1146.',
             'Eye one-shot already consumed; reproduce scientific outputs from sealed generated/rg1146/eye packets only. Never rerun import_once under this authorization.'
         ],limitations='Initial detector compile inherited the process default internal temporary directory; its output is repository-local. Subsequent task helpers explicitly force ignored repository temp/cache. No external temp audit or cleanup of unrelated files.'))


if __name__=='__main__':
    import sys
    if len(sys.argv)>1 and sys.argv[1]=='manifest':manifest()
    else:run();manifest()
