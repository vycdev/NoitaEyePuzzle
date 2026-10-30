"""Bounded lane1 rebase/fold/check/push closeout; no scientific experiments."""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
import common425 as c
import finalize425 as f

def cmd(argv,check=True):
    result=subprocess.run(argv,cwd=c.REPO,text=True,capture_output=True)
    if check and result.returncode:
        raise RuntimeError(result.stdout+result.stderr)
    return result

def metadata_fold(pending):
    f.housekeeping()
    fold=json.loads((c.ROOT/'LEDGER_FOLD.json').read_text());total=len(fold['rows'])
    ids=[p.name.split('_')[0].removeprefix('step') for p in pending]
    p=c.REPO/'notes/IDEAS.md';s=p.read_text();s=re.sub(r'\d+ incoming research notes were filed',f'{total} incoming research notes were filed',s,count=1);p.write_text(s)
    p=c.REPO/'README.md';s=p.read_text().replace('Lane1 has folded the delivered pending research handoffs into the ledger without promoting their conclusions.',f'Lane1 folded {total} delivered research handoffs into the ledger with every stop and procedural qualification retained; these administrative updates add no experiments or recovery credit.');p.write_text(s)
    p=c.REPO/'data/research-map.json';raw=p.read_text();data=json.loads(raw)
    n=next(n for n in data['nodes'] if n['id']=='fingerprint-catalogue')
    n['observed']+=f' Delivery-closeout administrative fold adds steps{",".join(ids)} ({total} total handoffs). Original numerical, procedural, stop and finite-scope qualifications are retained verbatim in IDEAS; no experiment or promotion by425.'
    pattern=r'(?ms)^    \{\n      "id": "fingerprint-catalogue".*?^    \}'
    replacement='    '+json.dumps(n,ensure_ascii=True,indent=2).replace('\n','\n    ')
    raw,count=re.subn(pattern,lambda m:replacement,raw,count=1);assert count==1
    entry=dict(date='2026-10-30',summary=f'Step425 delivery-closeout fold: steps{",".join(ids)}, {total} total handoffs. All qualifications preserved; N11 frozen scientific results, cost fits and recovery verdict unchanged.')
    pos=raw.index('[',raw.index('"history":'))
    raw=raw[:pos+1]+'\n    '+json.dumps(entry,ensure_ascii=True,indent=2).replace('\n','\n    ')+','+raw[pos+1:]
    p.write_text(raw)
    p=c.REPO/'notes/CIPHERTEXT_ONLY_N11_V4_20261030.md';s=p.read_text();s=s.replace('NEXT: '+f.NEXT,f'Concurrent-delivery closeout adds steps{",".join(ids)} (**{total} total handoffs**), with all original qualifications retained and no change to425 science.\n\nNEXT: '+f.NEXT);p.write_text(s)
    receipt=c.ROOT/'DELIVERY_FINAL.json';value=json.loads(receipt.read_text())
    value.setdefault('closeout_batches',[]).append(dict(steps=ids,total_handoffs=total,checkpoint=c.clock('delivery_closeout_batch')))
    value['final_total_handoffs']=total;c.save('DELIVERY_FINAL.json',value)
    cmd([sys.executable,'-B','scripts/build_research_map.py'])
    cmd(['node','tests/test_research_map.cjs'])
    return total

def main():
    for attempt in range(1,11):
        start=json.loads((c.ROOT/'START.json').read_text())
        assert time.monotonic()-start['monotonic']<start['cap_seconds']-120,'closeout hard-cap reserve'
        cmd(['git','pull','--rebase','origin','main'])
        # Verify scientific pins after integrating external commits, without
        # reading or running any newly delivered research inputs.
        for row in json.loads((c.ROOT/'SOURCE_MANIFEST.json').read_text())['rows']:
            assert c.digest(Path(row['path']))==row['expected']
        pending=sorted((c.REPO/'notes/pending').glob('*_IDEAS_ROWS.md'))
        total=metadata_fold(pending) if pending else len(json.loads((c.ROOT/'LEDGER_FOLD.json').read_text())['rows'])
        cmd(['git','add','--','README.md','notes/IDEAS.md','notes/CIPHERTEXT_ONLY_N11_V4_20261030.md','notes/pending','data/research-map.json','research-map.html','results/ciphertext_only_n11_v4_20261030'])
        budget=cmd([sys.executable,'-B','scripts/check_artifact_budget.py'])
        cmd(['git','diff','--cached','--check'])
        dirty=cmd(['git','diff','--cached','--quiet'],check=False).returncode
        if dirty:
            cmd(['git','commit','-m',f'Complete lane1 delivery with {total} qualified handoffs'])
        pushed=cmd(['git','push','origin','main'],check=False)
        print(json.dumps(dict(attempt=attempt,pending_folded=len(pending),total_handoffs=total,push_returncode=pushed.returncode,artifact_budget=budget.stdout.strip(),push=pushed.stdout+pushed.stderr)),flush=True)
        if not pushed.returncode:
            assert not cmd(['git','status','--porcelain']).stdout,'unexpected remaining changes'
            return
        if 'rejected' not in pushed.stderr:raise RuntimeError(pushed.stderr)
    raise RuntimeError('Ten concurrent rebase attempts exhausted; scientific commits retained locally')

if __name__=='__main__':main()
