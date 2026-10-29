"""Keep recovered shared-step arrays out of committed numerical receipts."""
import hashlib
import json
from sparse_action_run_20261029 import OUT, GEN, checkpoint, save, sha


def remove_steps(value):
    if isinstance(value,list):
        return [remove_steps(x) for x in value]
    if isinstance(value,dict):
        result={k:remove_steps(v) for k,v in value.items() if k!='S'}
        if 'S' in value:
            result['shared_step_sha256']=hashlib.sha256(
                json.dumps(value['S'],separators=(',',':')).encode()).hexdigest()
        return result
    return value


def main():
    checkpoint('stage4_compaction_before');records=[]
    for name in ['BASELINE.json','SPARSE.json','CONTROLS.json','ORACLES.json','SCALING.json','FIXED_DIAGNOSTICS.json']:
        path=OUT/name
        if not path.exists():continue
        full=GEN/'receipts'/name
        full.parent.mkdir(parents=True,exist_ok=True)
        if not full.exists():full.write_bytes(path.read_bytes())
        original=json.loads(full.read_text());compact=remove_steps(original)
        save(name,compact)
        records.append({'receipt':name,'full_receipt':str(full.relative_to(OUT)),
                        'full_sha256':sha(full),'compact_sha256':sha(path),
                        'change':'replace every recovered S array by SHA-256; no metric/status/key selection changes'})
    save('COMPACTION.json',records);checkpoint('stage4_compaction_after')


if __name__=='__main__':main()
