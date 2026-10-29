"""Lane1 fixed post-pull snapshot; preserve stopped handoffs, skip duplicates."""
from common import *
import re,subprocess
EXCLUDE={187,197,231,238}
def canonical(s):return re.sub(r'\s+',' ',s.strip())
def research_row(line):
    if not line.startswith('|'):return False
    a=[x.strip() for x in line.strip('|').split('|')]
    if all(not x or re.fullmatch('[-: ]+',x) for x in a):return False
    return a[0].lower() not in {'tier','task','item','step','date / tier / id'}
def main():
    initialize();clock('Stage5 before post-pull finished-handoff fold')
    p=ROOT/'notes/IDEAS.md';old=p.read_text()
    receipt=OUT/(sys.argv[1] if len(sys.argv)>1 else 'LEDGER_FOLD.json')
    if receipt.exists():
        z=json.loads(receipt.read_text())
        for e in z['entries']:
            assert not(ROOT/e['path']).exists()
            if e['integrated_text']:assert e['integrated_text'] in old
        save(receipt.name.replace('LEDGER_FOLD','FOLD_REPLAY'),dict(status='PASS',entries=len(z['entries']),ledger_unchanged=True,duplicate_insertions=0))
        print('PASS idempotent fold replay');return
    known={canonical(s) for s in old.splitlines() if s.startswith('|')}
    entries=[];blocks=[];excluded=[]
    snapshot=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'))
    for f in snapshot:
        m=re.fullmatch(r'step(\d+)_IDEAS_ROWS.md',f.name)
        if not m:excluded.append(f.name);continue
        step=int(m[1])
        if step in EXCLUDE:excluded.append(f.name);continue
        b=f.read_bytes();relative=str(f.relative_to(ROOT))
        assert subprocess.check_output(['git','show','HEAD:'+relative],cwd=ROOT)==b,'Uncommitted/running handoff: '+relative
        t=b.decode().replace('](../../results/','](../results/').replace('](../notes/','](')
        t=re.sub(r'\]\(\.\./([^/)]+\.md)\)',r'](\1)',t)
        t=re.sub(r'^#{1,2} ','### ',t,flags=re.M).strip()
        source_rows=[s for s in t.splitlines() if research_row(s)]
        duplicates=[s for s in source_rows if canonical(s) in known]
        fresh=[s for s in source_rows if canonical(s) not in known]
        already='sha256:'+sha(b) in old or t in old
        if already:integrated=''
        else:
            integrated='\n'.join(s for s in t.splitlines() if s not in duplicates and (fresh or not s.startswith('|'))).strip()
            blocks.append(f'<!-- step239-fold sha256:{sha(b)} step:{step} -->\n\n### Step {step} handoff\n\n{integrated}\n\n<!-- /step239-fold -->')
            known.update(canonical(s) for s in fresh)
        entries.append(dict(step=step,path=relative,bytes=len(b),sha256=sha(b),research_rows=len(source_rows),new_rows=len(fresh) if not already else 0,
                            duplicate_rows=len(duplicates),status='ALREADY_IN_LEDGER' if already else 'FOLDED',integrated_text=integrated,
                            source_commit=subprocess.check_output(['git','log','-1','--format=%H','--',relative],cwd=ROOT,text=True).strip()))
    n=sum(e['status']=='FOLDED' for e in entries);nr=sum(e['new_rows'] for e in entries)
    summary='\n'.join([
        'On October 29, 2026, lane one integrated the finished research handoffs available after updating from the shared repository.',
        'The ledger keeps successful checks, failed experiments, and unfinished audits distinct.',
        'Several independent artificial-message checks reproduced earlier results, while other attempts stopped because their preparation or tests were incomplete.',
        'Duplicate rows were skipped, and handoffs for the four excluded running tasks were left alone.',
        'No readable Eye text was reported by this ledger operation, and the current research task concerns the cause of returns in artificial messages.'])
    if 'S2-239-attribution' in old:summary=old.split('\n\n',1)[0]
    rest=old.split('\n\n',1)[1]
    section=f'## Step239 lane1 finished-handoff fold — October 29, 2026\n\nPost-pull snapshot: {n} new handoffs, {nr} new research rows, {len(entries)} integrated pending files removed. Excluded running steps187,197,231,238. Original stops and incomplete conclusions preserved. [Fold receipt](../results/s2_provenance_attribution_20261029/{receipt.name}).\n\n'+'\n\n'.join(blocks)+'\n\n'
    p.write_text(summary+'\n\n'+section+rest)
    for e in entries:
        if e['integrated_text']:assert e['integrated_text'] in p.read_text()
    for e in entries:(ROOT/e['path']).unlink()
    z=dict(status='PASS',utc=dt.datetime.now(dt.timezone.utc).isoformat(),snapshot_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
           new_handoffs=n,new_rows=nr,already_in_ledger=sum(e['status']=='ALREADY_IN_LEDGER' for e in entries),
           skipped_duplicate_rows=sum(e['duplicate_rows'] for e in entries),deleted_pending=len(entries),excluded_steps=sorted(EXCLUDE),
           excluded_files=excluded,entries=entries,ledger_before_sha256=sha(old.encode()),ledger_after_sha256=sha(p.read_bytes()))
    save(receipt.name,z)
    print(json.dumps({k:v for k,v in z.items() if k!='entries'}),flush=True)
    clock('Stage5 finished-handoff fold checkpoint')
if __name__=='__main__':main()
