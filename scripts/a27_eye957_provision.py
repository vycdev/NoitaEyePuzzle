#!/usr/bin/env python3
"""Copy only the draft's pinned public books/models into an owned slot root."""
import argparse,hashlib,json,re,shutil
from pathlib import Path

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--request',required=True)
    p.add_argument('--destination',required=True)
    p.add_argument('--cache',required=True)
    a=p.parse_args()
    root=Path(__file__).resolve().parents[1]
    results=root/'results/a27_eye_run_957_20261103'
    request=Path(a.request).resolve();destination=Path(a.destination).resolve();cache=Path(a.cache).resolve()
    assert request.is_relative_to(results.resolve()) and request.name.startswith('REQUEST_DRAFT_')
    assert destination.is_relative_to((results/'generated').resolve())
    draft=json.loads(request.read_text());rows=[]
    for name,expected in draft.get('owned_launcher_pins',{}).items():
        assert name.startswith('scripts/a27_eye957_') and name.endswith('.py')
        assert hashlib.sha256((root/name).read_bytes()).hexdigest()==expected,('LAUNCHER_PIN',name)
    for row in draft['books']:
        name=row['name']
        assert re.fullmatch(r'(?:pg|text)\d+\.txt|seq\d+\.npy|lm27\.npy|lex27\.json',name)
        source=cache/name
        actual=hashlib.sha256(source.read_bytes()).hexdigest()
        assert actual==row['sha256'],('PINNED_PUBLIC_FILE',name)
        target=destination/'books'/name;target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(source,target)
        assert hashlib.sha256(target.read_bytes()).hexdigest()==actual
        rows.append(dict(name=name,sha256=actual,bytes=target.stat().st_size))
    receipt=dict(label='PINNED_PUBLIC_PROVISION_PASS',rule=draft['rule'],files=rows,request_sha256=hashlib.sha256(request.read_bytes()).hexdigest(),only_books_and_models=True,no_gate_manifest_or_answer_copied=True)
    (destination/'PROVISIONED.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
    print(json.dumps(dict(label=receipt['label'],rule=draft['rule'],files=len(rows),destination=str(destination))))

if __name__=='__main__':main()
