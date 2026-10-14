"""Finalize saved screen17 receipts only; never read canonical inputs or rerun science."""
import argparse
import collections
import datetime as dt
import gzip
import hashlib
import json
from pathlib import Path

def rawpin(path):
    raw=path.read_bytes()
    return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}

def load(path):
    return json.loads(path.read_text(encoding='utf8'))

def write(path,value):
    path.write_text(json.dumps(value,ensure_ascii=True,sort_keys=True,indent=2)+'\n',encoding='utf8')

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=Path(__file__).resolve().parent)
    args=parser.parse_args()
    out=args.out.resolve()
    assert Path(__file__).resolve().parent==out
    if (out/'FINALIZATION.json').exists():
        print(json.dumps({'status':'ALREADY_FINALIZED','scientific_reruns':0}));return
    oldmanifest=load(out/'MANIFEST.json')
    for row in oldmanifest['files']:
        assert rawpin(out/row['path'])=={k:row[k] for k in ('bytes','sha256')}
        if 'uncompressed_sha256' in row:
            raw=gzip.decompress((out/row['path']).read_bytes())
            assert len(raw)==row['uncompressed_bytes'] and hashlib.sha256(raw).hexdigest()==row['uncompressed_sha256']
    result=load(out/'RESULT.json');inputs=load(out/'INPUTS.json');controls=load(out/'CONTROLS.json')
    assert result['status']=='COMPLETED' and result['actual_runs']==1
    assert result['counts']['unique_complete_effective_keys']==0 and result['counts']['reading_items']==0
    for name in ('KEYS','OUTPUTS'):
        assert json.loads(gzip.decompress((out/f'generated/{name}.json.gz').read_bytes()).decode('utf8'))==[]
    readings=json.loads(gzip.decompress((out/'generated/READINGS.json.gz').read_bytes()).decode('utf8'))
    assert readings=={'readings':[]}
    byword=collections.defaultdict(collections.Counter);rows=0
    with gzip.open(out/'generated/TRIALS.jsonl.gz','rt',encoding='utf8') as stream:
        for line in stream:
            row=json.loads(line);rows+=1
            byword[row['word']][row['status']]+=1
    assert rows==7648 and sum(r['BODY_CRIB_CONTRADICTION'] for r in byword.values())==6416
    seeds={r['word']:r for r in load(out/'generated/SEED_BOOKS.json')['books']}
    trialrows=[]
    for word in seeds:
        counts=dict(byword[word])
        assert counts=={'BODY_CRIB_CONTRADICTION':802,'UNSUPPORTED_BODY_CRIB':154}
        rec=seeds[word]
        trialrows.append({'word':word,'independent_literal_keys':1,'seed_spelling':rec['seed_spelling'],
          'seed_UTF8_sha256':rec['seed_UTF8_sha256'],'crc_unsigned':rec['crc_unsigned'],'seed':rec['seed'],
          'B_bytes_sha256':rec['B_bytes_sha256'],'counts':counts,'crib_hits':0,'output_bodies':0,
          'readings':0,'assessment':'NOTHING_EXACT_DECLARED_TUPLE'})
    original_repro=out/'generated/REPRODUCE_PRE_FINALIZATION.md'
    original_manifest=out/'generated/PRE_FINALIZATION_MANIFEST.json'
    assert not original_repro.exists() and not original_manifest.exists()
    original_repro.write_bytes((out/'REPRODUCE.md').read_bytes())
    original_manifest.write_bytes((out/'MANIFEST.json').read_bytes())
    text=original_repro.read_text(encoding='utf8')
    assert text.count('202610141700..503')==1
    text=text.replace('202610141700..503','202610141700..1703')
    text+='\nSaved-result finalization (no canonical read, cipher execution or scientific rerun):\n'
    text+='Copy this FINALIZE.py beside a regenerated RESULT.json, then run:\n'
    text+='python results/FRESH/FINALIZE.py --out results/FRESH\n'
    text+='It verifies original pins, records eight literal rows and corrects this documentation-only seed-range typo.\n'
    (out/'REPRODUCE_CORRECTION.md').write_bytes(text.encode('utf8'))
    write(out/'KEY_TRIAL_ROWS.json',{'schema':'seeded_inverse_literal_rows_v1','rows':trialrows,
        'basis':'saved complete TRIALS stream only; no scientific rerun','canonical_reads':0})
    write(out/'FINALIZATION.json',{'schema':'seeded_inverse_finalization_v1','status':'FINALIZED_ZERO_READINGS',
        'UTC_finished':dt.datetime.now(dt.timezone.utc).isoformat(),'assessment':'NOTHING_EXACT_DECLARED_TUPLE',
        'canonical_reads':0,'scientific_reruns':0,'executed_source_unchanged':inputs['source']==controls['source']==result['source'],
        'source':result['source'],'original_repro_pin':rawpin(original_repro),'companion_repro_pin':rawpin(out/'REPRODUCE_CORRECTION.md'),
        'original_manifest_pin':rawpin(original_manifest),'correction':{
            'original_fixture_seed_range_text':'202610141700..503','correct_fixture_seeds':controls['fixture_seeds'],
            'impact':'documentation-only inherited typo; executed controls/source/result unchanged'},
        'displayed_reading_rows':0,'genuinely_read_reading_rows':0,'reading_rows':0,'reading_characters':0,
        'empty_reading_artifacts_checked':True,'literal_rows':len(trialrows),
        'header_plaintext_credit':0,'header_key_evidence_credit':0,'rho_recovered_credit':0})
    additions=('generated/REPRODUCE_PRE_FINALIZATION.md','generated/PRE_FINALIZATION_MANIFEST.json',
               'FINALIZE.py','FINALIZATION.json','KEY_TRIAL_ROWS.json','REPRODUCE_CORRECTION.md')
    for name in additions:oldmanifest['files'].append({'path':name,**rawpin(out/name)})
    oldmanifest['finalization']='FINALIZATION.json'
    oldmanifest['UTC_finalized']=dt.datetime.now(dt.timezone.utc).isoformat()
    write(out/'MANIFEST.json',oldmanifest)
    print(json.dumps({'status':'FINALIZED_ZERO_READINGS','literal_rows':len(trialrows),'scientific_reruns':0,'canonical_reads':0}))

if __name__=='__main__':main()
