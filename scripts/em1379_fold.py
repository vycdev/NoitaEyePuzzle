"""Fold late finished handoffs after a shared-main rebase; never open their bulk data."""
from em1379_run import *

def fold():
 ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text();folded=[];brief=[]
 reports={
  'step1378_IDEAS_ROWS.md':('notes/ENGLADDER_20261117.md','Step 1378: a frequency-based priority decoded 2/3 development plants under the narrower 29-card L1249 rule with 449/1027 characters supplied; the null was clean, and no fresh or Eye run occurred.')
 }
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  value=p.read_text();text+='\n\n'+value;folded.append(pin(p));brief.append(reports.get(p.name,('notes/IDEAS.md','Finished '+p.stem+' rows were folded into the shared ledger.')));p.unlink()
 if not folded:return
 ledger.write_text(text)
 p=ROOT/'README.md';text=p.read_text();head,tail=text.rsplit('NEXT:',1);head+='\n'+'\n'.join('- ['+Path(link).stem+']('+link+'): '+summary for link,summary in brief)+'\n\n';p.write_text(head+'NEXT:'+tail)
 p=ROOT/'data/research-map.json';data=read(p);node=next(n for n in data['nodes'] if n['id']=='tc-k0-unpowered-1234')
 for link,summary in brief:node['observed']+=' '+summary;node['evidence'].append(dict(path=link,label='Late finished handoff folded after1379rebase'))
 p.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
 z=read(R/'CLOSE.json');z['pending_folded'].extend(folded);write(R/'CLOSE.json',z)
 checkpoint('LATE_HANDOFF_FOLD',status='COMPLETE',folded=folded,scope='Read finished handoff text only; no other-lane generated data, solver or job opened')

if __name__=='__main__':fold()
