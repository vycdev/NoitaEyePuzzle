"""Fold newly arrived handoffs after delivery rebase, without opening their science."""
from common import *
import re
def main():
 clock('Post-rebase before administrative arrival fold');p=ROOT/'notes/IDEAS.md';old=p.read_text();entries=[];deferred=[];blocks=[]
 for q in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  m=re.match(r'step(\d+)_',q.name)
  if m and int(m[1]) in {256,275,288,289,290}:deferred.append(str(q.relative_to(ROOT)));continue
  raw=q.read_bytes();sha=hashlib.sha256(raw).hexdigest();known='sha256:'+sha in old
  if not known:
   body=raw.decode().replace('](../../results/','](../results/').replace('](../notes/','](')
   blocks.append('<!-- step295-postrebase sha256:'+sha+' path:'+str(q.relative_to(ROOT))+' -->\n\n'+body+'\n\n<!-- /step295-postrebase -->\n')
  entries.append(dict(path=str(q.relative_to(ROOT)),sha256=sha,already_integrated=known,table_lines=sum(x.startswith('|') for x in raw.decode().splitlines())));q.unlink()
 save('POST_REBASE_FOLD.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),entries=entries,deferred=deferred,linked_science_not_opened=True,science_completed_before_handoff_read=True))
 if not entries:return
 summary,rest=old.split('\n\n',1);header=f"## Step295 post-rebase handoff fold — October29,2026\n\n{len(entries)} newly arrived handoffs integrated; all caveats, stop rules and unrun stages retained. {len(deferred)} prohibited running-step paths remain untouched. [Receipt](../results/marathon19_covariant_forgetting_20261029/POST_REBASE_FOLD.json).\n\n"
 p.write_text(summary+'\n\n'+header+'\n'.join(blocks)+'\n'+rest)
 p=ROOT/'data/research-map.json';d=json.loads(p.read_text());n=next(n for n in d['nodes'] if n['id']=='idea-marathon-five-passage-groupoid');n['evidence'].append(dict(path='results/marathon19_covariant_forgetting_20261029/POST_REBASE_FOLD.json',label=f'Step295 post-rebase administrative fold: {len(entries)} arrivals; original limitations preserved.'));p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
 p=ROOT/'notes/MARATHON19_COVARIANT_FORGETTING_20261029.md';s=p.read_text();s=s.replace('\nNEXT:',f"\nThe delivery rebase brought {len(entries)} additional eligible handoffs; all were folded verbatim with link repairs and original qualifications, then their pending copies were removed. Steps275/290 remain explicitly deferred without content access. POST_REBASE_FOLD.json records path hashes and integration status. Their linked science was not opened, and the scientific experiment and validation had already finished before this administrative read.\n\nNEXT:");p.write_text(s)
 p=ROOT/'README.md';s=p.read_text();s=s.replace('Running-step handoffs explicitly prohibited by this task remain untouched; other eligible handoffs are folded with receipts.',f'{len(entries)} handoffs arriving during delivery were integrated with original caveats; the two prohibited running-step handoffs remain untouched.');p.write_text(s)
 clock('Post-rebase administrative fold checkpoint')
if __name__=='__main__':main()
