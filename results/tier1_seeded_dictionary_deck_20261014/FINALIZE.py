"""Verify saved screen18 receipts only; no canonical access or cipher execution."""
import argparse
import collections
import datetime as dt
import gzip
import hashlib
import itertools
import json
from pathlib import Path

def pin(path):
    raw=path.read_bytes();return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}

def load(path):return json.loads(path.read_text(encoding='utf8'))
def write(path,obj):path.write_bytes((json.dumps(obj,ensure_ascii=True,sort_keys=True,indent=2)+'\n').encode('utf8'))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=Path(__file__).resolve().parent)
    out=parser.parse_args().out.resolve()
    assert out==Path(__file__).resolve().parent
    if (out/'FINALIZATION.json').exists():
        print(json.dumps({'status':'ALREADY_FINALIZED','scientific_reruns':0}));return
    manifest=load(out/'MANIFEST.json');result=load(out/'RESULT.json');inputs=load(out/'INPUTS.json')
    assert result['status']=='COMPLETED' and result['actual_runs']==1
    for row in manifest['files']:
        assert pin(out/row['path'])=={k:row[k] for k in ('bytes','sha256')}
        if 'uncompressed_sha256' in row:
            size=0;digest=hashlib.sha256()
            with gzip.open(out/row['path'],'rb') as inp:
                while True:
                    chunk=inp.read(1048576)
                    if not chunk:break
                    size+=len(chunk);digest.update(chunk)
            assert size==row['uncompressed_bytes'] and digest.hexdigest()==row['uncompressed_sha256']
    records=json.loads(gzip.decompress((out/'generated/KEY_REGISTRY.json.gz').read_bytes()).decode('utf8'))['records']
    hypotheses=load(out/'generated/BODY_CRIBS.json')['hypotheses']
    inventories=('EN27','FI30','EN31','FI34')
    assert len(records)==1168 and len(hypotheses)==239
    reference=((record['id'],aid,h) for record in records for aid in inventories for h in hypotheses)
    globalcounts=collections.Counter();wordcounts=collections.defaultdict(collections.Counter);rows=0
    with gzip.open(out/'generated/TRIALS.jsonl.gz','rt',encoding='utf8') as inp:
        for line,ref in itertools.zip_longest(inp,reference):
            assert line is not None and ref is not None,'missing/extra streamed trial row'
            row=json.loads(line);keyid,aid,h=ref
            assert (row['k'],row['a'],row['h'])==(keyid,aid,h['id']) and row['f']==0
            expected='C' if aid in h['eligible_inventory_ids'] else 'U'
            assert row['s']==expected
            if expected=='C':
                assert type(row['v']) is int and 0<=row['v']<83 and row['fail']
                assert all(member[0] in h['members'] for member in row['fail'])
            else:assert row['v'] is None
            rows+=1;globalcounts[row['s']]+=1;wordcounts[keyid][row['s']]+=1
    assert rows==1116608 and globalcounts=={'U':179872,'C':936736}
    summaries=load(out/'KEY_TRIAL_ROWS.json')['rows']
    assert len(summaries)==1168
    for summary,record in zip(summaries,records):
        assert summary['source_key_id']==record['id'] and summary['literal']==record['word']
        assert summary['counts']==dict(wordcounts[record['id']])=={'U':154,'C':802}
        assert summary['complete_effective_keys']==0 and summary['seed']==record['seed']
    for name in ('KEYS','OUTPUTS','READINGS'):
        with gzip.open(out/('generated/'+name+'.jsonl.gz'),'rb') as inp:assert inp.read(1)==b''
    handoff=load(out/'READING_HANDOFF.json')
    assert handoff['rows']==handoff['characters']==handoff['displayed']==handoff['read']==0
    original=out/'generated/PRE_FINALIZATION_MANIFEST.json'
    assert not original.exists();original.write_bytes((out/'MANIFEST.json').read_bytes())
    write(out/'FINALIZATION.json',{'schema':'seeded_dictionary_saved_receipt_finalization_v1',
        'status':'FINALIZED_ZERO_READINGS','UTC_finished':dt.datetime.now(dt.timezone.utc).isoformat(),
        'source':result['source'],'source_and_RESULT_unchanged':True,
        'original_RESULT_pin':pin(out/'RESULT.json'),'original_manifest_pin':pin(original),
        'streamed_trial_rows_verified':rows,'order_and_cartesian_coverage_verified':True,
        'streamed_statuses':dict(globalcounts),'literal_rows_verified':len(summaries),
        'verified_zero_fields':{'crib_hits':0,'unique_complete_effective_keys':0,'output_bodies':0,
             'reading_items':0,'reading_characters':0,'ordinary_full_body_checks':0,
             'header_plaintext_credit':0,'header_key_evidence_credit':0,'rho_recovery_credit':0,'prior17_new_credit':0},
        'displayed_reading_rows':0,'genuinely_read_reading_rows':0,'empty_streams_checked':True,
        'canonical_reads':0,'scientific_reruns':0,'assessment':'NOTHING_EXACT_DECLARED_TUPLE',
        'scope':'1168 new public literal books,one fixed seed/operator/frame,239 body cribs; no family exclusion'})
    companion=("Saved-result finalization only. Python3.9+ standard library.\n"
       "Preserve the original screen18 script,RESULT and REPRODUCE unchanged.\n"
       "Copy FINALIZE.py beside a regenerated RESULT.json, then run:\n"
       "python results/FRESH/FINALIZE.py --out results/FRESH\n"
       "This verifies raw/decoded pins,all1116608 rows in exact Cartesian order,the1168 literal summaries and zero reading streams.\n"
       "It reads no canonical data and runs no cipher. Original manifest bytes remain under ignored generated/.\n")
    (out/'FINALIZATION_REPRODUCE.md').write_bytes(companion.encode('utf8'))
    for name in ('generated/PRE_FINALIZATION_MANIFEST.json','FINALIZE.py','FINALIZATION.json','FINALIZATION_REPRODUCE.md'):
        manifest['files'].append({'path':name,**pin(out/name)})
    manifest['finalization']='FINALIZATION.json';manifest['UTC_finalized']=dt.datetime.now(dt.timezone.utc).isoformat()
    write(out/'MANIFEST.json',manifest)
    print(json.dumps({'status':'FINALIZED_ZERO_READINGS','stream_rows':rows,'literal_rows':len(summaries),
                     'canonical_reads':0,'scientific_reruns':0,'RESULT':pin(out/'RESULT.json'),'MANIFEST':pin(out/'MANIFEST.json')}))

if __name__=='__main__':main()
