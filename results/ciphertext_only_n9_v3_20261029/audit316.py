"""Read-only final replay of this task's sealed synthetic artefacts."""
import json
from common import ROOT,REPO,save,clock,digest,history
from solver270 import legal,physical

def main():
    clock('audit_before');pins={};seals=[]
    correction=json.loads((ROOT/'ANALYSIS_CORRECTION.json').read_text()) if (ROOT/'ANALYSIS_CORRECTION.json').exists() else {}
    for name in ['STAGE1_PROTOCOL.json','ANALYSIS_FREEZE.json','ANALYSIS_CORRECTION.json','V3_FREEZE.json','DEVELOPMENT_FREEZE.json','RUNG_FREEZE.json']:
        path=ROOT/name
        if not path.exists():continue
        obj=json.loads(path.read_text())
        for rel,expected in obj.get('pins',obj.get('files',{})).items():
            file=ROOT/(correction.get('preserved',{}).get(rel,rel) if name=='ANALYSIS_FREEZE.json' else rel)
            assert digest(file)==expected,(name,rel)
            pins[rel]=expected
    for path in sorted(ROOT.glob('*OUTPUT_SEAL.json'))+sorted(ROOT.glob('*INPUT_SEAL.json')):
        obj=json.loads(path.read_text())
        for rel,expected in obj['files'].items():assert digest(ROOT/rel)==expected,(path.name,rel)
        seals.append(path.name)
    old=REPO/'results/ciphertext_only_rung_n9_20261029'
    for name in ['search289.cpp','solver289.py','solver270.py','prior270.py','common.py']:
        assert (ROOT/name).read_bytes()==(old/name).read_bytes(),name
    oracle=history();plants=0;returned=0;certs=0
    for path in sorted((ROOT/'generated/solver').glob('packet*.input.json')):
        packet=json.loads(path.read_text());tag=packet['tag'];answer_path=ROOT/f'generated/evaluator/packet{tag}.answer.json'
        if not answer_path.exists():continue
        p,ct,answer=oracle.make_case(packet['params']['n'],4,tag)
        assert json.loads(json.dumps(p))==packet['params'] and ct==packet['ciphertext']
        assert json.loads(json.dumps(answer))==json.loads(answer_path.read_text())
        assert legal(answer['key']) and physical(answer['key'],answer['plaintext'])==ct;plants+=1
    for path in sorted((ROOT/'generated/solver').glob('*.output.json')):
        result=json.loads(path.read_text())
        for stem,expected in result.get('replicate_seals',{}).items():assert digest(ROOT/f'generated/solver/{stem}.output.json')==expected
        if result.get('selected_text') is None:continue
        packet=json.loads((ROOT/f"generated/solver/packet{result['tag']}.input.json").read_text())
        assert legal(result['selected_key']) and physical(result['selected_key'],result['selected_text'])==packet['ciphertext'];returned+=1
    for path in sorted((ROOT/'generated/certificates').glob('*.json')):
        cert=json.loads(path.read_text());ct=cert['ciphertext']
        for side in ('planted','returned'):assert legal(cert[side]['key']) and physical(cert[side]['key'],cert[side]['plaintext'])==ct
        assert len(cert['residual'])==sum(x!=y for a,b in zip(cert['planted']['plaintext'],cert['returned']['plaintext']) for x,y in zip(a,b));certs+=1
    save('AUDIT.json',dict(status='PASS',frozen_code_files=len(pins),seals=seals,seed_replays=plants,returned_physical_replays=returned,two_witness_certificates=certs,unchanged_v2_copies=True,checkpoint=clock('audit_checkpoint')))
    entries=[]
    for path in sorted((ROOT/'generated').rglob('*')):
        if path.is_file():entries.append(dict(path=str(path.relative_to(ROOT)),bytes=path.stat().st_size,sha256=digest(path)))
    save('GENERATED_MANIFEST.json',dict(files=entries,total_bytes=sum(x['bytes'] for x in entries),regeneration='See REPRODUCE.md; all binary/bulk output ignored.',checkpoint=clock('manifest_checkpoint')))
    print(json.dumps(dict(status='PASS',seed_replays=plants,physical_replays=returned,certificates=certs,generated_files=len(entries))),flush=True)

if __name__=='__main__':main()
