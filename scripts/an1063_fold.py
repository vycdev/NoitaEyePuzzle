"""Lane1 fold delivered pending rows, preserving handoff hashes and text."""
from an1063_common import *
def main():
    clock('stage4_fold_before');p=ROOT/'notes/IDEAS.md';text=p.read_text();rows=[]
    receipt=read(R/'LEDGER_FOLD1063.json') if (R/'LEDGER_FOLD1063.json').exists() else dict(files=[])
    def relinks(s):
        def rewrite(m):
            link=m.group(1)
            if link.startswith(('http:','https:','#','/')) or not link.startswith('../'):return m.group(0)
            return ']('+os.path.relpath((ROOT/'notes/pending'/link).resolve(),ROOT/'notes')+')'
        return re.sub(r'\]\(([^)]+)\)',rewrite,s)
    for q in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        raw=q.read_bytes();h=hashlib.sha256(raw).hexdigest();body=raw.decode('utf-8-sig');marker=f'<!-- FOLD1063 {h} -->'
        if marker not in text:text+='\n\n'+marker+'\n## Delivered final handoff — '+q.stem+'\n\n'+relinks(body).strip()+'\n'
        rows.append(dict(path=str(q.relative_to(ROOT)),sha256=h,bytes=len(raw),action='Full delivered text folded intoIDEAS, historical snapshots retained, pending copy removed.'));q.unlink()
    p.write_text(text);receipt['files']+=rows;receipt.update(status='PASS',all_delivered_pending_removed=True)
    write(R/'LEDGER_FOLD1063.json',receipt);clock('stage4_fold_checkpoint',files=len(rows))
if __name__=='__main__':main()
