"""Lane1: preserve complete pending handoffs, hashes and original stop conditions."""
from common import *
import re,subprocess
def row(line):
    if not line.startswith('|'):return False
    cells=[s.strip() for s in line.strip('|').split('|')]
    if all(not s or re.fullmatch('[-: ]+',s) for s in cells):return False
    return cells[0].lower() not in ['tier','date / tier','date / tier / id','hypothesis','item','task','step']
def text_canonical(s):return re.sub(r'\s+',' ',s.strip())
def fold(name='LEDGER_FOLD.json'):
    clock('Stage5 before lane1 pending-ledger fold '+name)
    ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();receipt=OUT/name
    if receipt.exists():
        z=read(name)
        for e in z['entries']:
            assert e['integrated_text'] in old and not(ROOT/e['path']).exists()
        save('FOLD_REPLAY.json',dict(status='PASS',receipt=name,entries=len(z['entries']),duplicate_insertions=0))
        return z
    known={text_canonical(s) for s in old.splitlines() if s.startswith('|')};entries=[];blocks=[];excluded=[]
    for f in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        m=re.fullmatch(r'step(\d+)_IDEAS_ROWS.md',f.name)
        if not m or int(m[1])==256:
            excluded.append(dict(path=str(f.relative_to(ROOT)),reason='Step256 scientific-output access prohibited by task; do not open its handoff.'));continue
        relative=str(f.relative_to(ROOT));b=f.read_bytes()
        committed=subprocess.run(['git','show','HEAD:'+relative],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        assert committed.returncode==0 and committed.stdout==b,relative+': pending version must be committed before fold'
        raw=b.decode();t=raw.replace('](../../results/','](../results/').replace('](../notes/','](')
        t=re.sub(r'\]\(\.\./([^/)]+\.md)\)',r'](\1)',t);t=re.sub(r'^#{1,2} ','### ',t,flags=re.M).strip()
        rs=[s for s in t.splitlines() if row(s)];fresh=[s for s in rs if text_canonical(s) not in known]
        already=('sha256:'+sha(b)) in old or t in old
        integrated=t if not already else ''
        if integrated:blocks.append(f'<!-- step260-fold sha256:{sha(b)} step:{m[1]} -->\n\n### Step {m[1]} handoff\n\n'+integrated+'\n\n<!-- /step260-fold -->')
        entries.append(dict(step=int(m[1]),path=relative,sha256=sha(b),bytes=len(b),research_rows=len(rs),new_rows=len(fresh) if not already else 0,integrated_text=integrated,source_commit=subprocess.check_output(['git','log','-1','--format=%H','--',relative],cwd=ROOT,text=True).strip()))
        known.update(text_canonical(s) for s in rs)
    if entries:
        first,rest=old.split('\n\n',1)
        block=f'## Step260 lane1 pending-handoff fold — October 29, 2026\n\n{len(entries)} handoffs and {sum(e["new_rows"] for e in entries)} new Tier1 rows integrated with original caveats and stops intact. [Receipt](../results/fork_relative_source_kernel_20261029/{name}).\n\n'+'\n\n'.join(blocks)
        ledger.write_text(first+'\n\n'+block+'\n\n'+rest)
        current=ledger.read_text()
        for e in entries:
            assert not e['integrated_text'] or e['integrated_text'] in current
            (ROOT/e['path']).unlink()
    z=dict(status='PASS',snapshot_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),entries=entries,new_rows=sum(e['new_rows'] for e in entries),excluded=excluded,ledger_before_sha256=sha(old.encode()),ledger_after_sha256=sha(ledger.read_bytes()))
    save(name,z)
    # Link the folded notes without reading their research content.
    mp=ROOT/'data/research-map.json';data=json.loads(mp.read_text());node=next(n for n in data['nodes'] if n['id']=='fingerprint-catalogue');known={e['path'] for e in node['evidence']}
    for e in entries:
        targets=set(re.findall(r'notes/[A-Z0-9_]+\.md',e['integrated_text']))
        targets.update('notes/'+s for s in re.findall(r'\]\(([A-Z0-9_]+\.md)\)',e['integrated_text']))
        for target in sorted(targets):
            if (ROOT/target).is_file() and target not in known:node['evidence'].append(dict(path=target,label=f'Step{e["step"]} handoff folded by260; original caveats preserved'));known.add(target)
    mp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    clock('Stage5 pending-ledger fold checkpoint '+name)
    return z
if __name__=='__main__':fold(sys.argv[1] if len(sys.argv)>1 else 'LEDGER_FOLD.json')
