"""Step229 fixed snapshot, idempotent ledger fold; no experimental reads."""
import hashlib,json,re,subprocess
from pathlib import Path
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[1]
STEPS=[202,207,208,209,210,211,212,213,214,215,216,217]
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();receipt=OUT/'LEDGER_FOLD.json'
    if receipt.exists():
        r=json.loads(receipt.read_text())
        for e in r['entries']:
            assert old.count('sha256:'+e['sha256'])==1
            assert e['integrated_text'] in old
            assert not(ROOT/e['path']).exists()
        (OUT/'FOLD_REPLAY.json').write_text(json.dumps(dict(status='PASS',ledger_unchanged=True,entries=len(r['entries']),duplicate_rows=0),indent=2)+'\n');print('idempotence PASS');return
    entries=[];blocks=[]
    for step in STEPS:
        p=ROOT/f'notes/pending/step{step}_IDEAS_ROWS.md'
        if not p.exists():continue
        b=p.read_bytes();t=b.decode();h=sha(b)
        published=subprocess.check_output(['git','show','HEAD:'+str(p.relative_to(ROOT))],cwd=ROOT)
        assert published==b
        # Rebase pending-relative markdown links to notes/IDEAS.md.
        t=t.replace('](../../results/','](../results/').replace('](../notes/','](')
        t=re.sub(r'\]\(\.\./([^/)]+\.md)\)',r'](\1)',t)
        t=re.sub(r'^#{1,2} ', '### ', t, flags=re.M).strip()
        rows=[]
        lines=t.splitlines()
        for i,line in enumerate(lines):
            if i+1<len(lines) and re.fullmatch(r'[| :\-]+',lines[i+1]) and '|' in lines[i+1]:continue
            if not line.startswith('|'):continue
            cells=[x.strip() for x in line.strip('|').split('|')]
            if all(not c or re.fullmatch(r'[-: ]+',c) for c in cells):continue
            if cells[0].lower() in ('date / tier / id','date / tier / idea','date / tier / id ','tier','tier1 id','direction','id','tier 1','date / tier / id'):continue
            if cells[0].lower().startswith('date /'):continue
            rows.append(line)
        already='sha256:'+h in old
        entries.append(dict(step=step,path=str(p.relative_to(ROOT)),sha256=h,bytes=len(b),research_rows=len(rows),status='ALREADY_FOLDED' if already else 'FOLDED',integrated_text=t,source_commit=subprocess.check_output(['git','log','-1','--format=%H','--',str(p.relative_to(ROOT))],cwd=ROOT,text=True).strip()))
        if not already:blocks.append(f'<!-- step229-fold sha256:{h} step:{step} -->\n\n### Step {step} handoff\n\n{t}\n\n<!-- /step229-fold -->')
    n=sum(e['status']=='FOLDED' for e in entries);nr=sum(e['research_rows'] for e in entries if e['status']=='FOLDED')
    top=f'## Step229 lane1 ledger fold — October 29, 2026\n\nFixed start snapshot: {n} new handoffs, {nr} research rows, {len(entries)} integrated pending files removed. Historical conclusions and procedural limits retained. Steps187,197,218,219,220,221,222,223,224 excluded; no later arrivals folded. [Receipt](../results/joint_corner_encoder_20261029/LEDGER_FOLD.json).\n\n'+'\n\n'.join(blocks)+'\n\n'
    ledger.write_text(top+old)
    for e in entries:
        assert ledger.read_text().count('sha256:'+e['sha256'])==1
        assert e['integrated_text'] in ledger.read_text()
    for e in entries:(ROOT/e['path']).unlink()
    data=dict(status='PASS',new_handoffs=n,new_research_rows=nr,already_integrated=len(entries)-n,deleted_pending=len(entries),entries=entries,ledger_before_sha256=sha(old.encode()),ledger_after_sha256=sha(ledger.read_bytes()),excluded_steps=[187,197,218,219,220,221,222,223,224])
    receipt.write_text(json.dumps(data,indent=2)+'\n');print(json.dumps({k:v for k,v in data.items() if k not in ('entries',)}))
if __name__=='__main__':main()
