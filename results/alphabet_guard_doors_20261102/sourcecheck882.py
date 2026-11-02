"""Independent fold/parent/key-law ancestry census; does not call folded()."""
from study882 import *
from doors882 import price_payload

def run():
 checkpoint('source_ancestry_before');tic=time.monotonic();frozen=read(D/'KERNEL_SELECTION.json');counts={}
 for stage in ['pilot','mainB']:
  sources={};rejected=0;compared=0;tapes={}
  for path in sorted((G/stage).glob('part*/sources.jsonl')):
   for q in lines(path):
    a=q['parent'];b=q['folded'];lang=a['language'];old='ABCDEFGHIJKLMNOPQRSTUVWXYZ 'if lang=='en'else'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ ';pairs={'J':'I','Q':'K','X':'S','Z':'S'}if lang=='en'else{'B':'P','C':'K','F':'V','Q':'K','W':'V','X':'S','Z':'S','Å':'O'};new=''.join(c for c in old if c not in pairs);translation={i:new.index(pairs.get(c,c))for i,c in enumerate(old)}
    wanted=[[translation[x]for x in body]for body in a['pt']];assert wanted==b['pt'];assert b['A']==len(new)and b['parent_source_hash']==a['source_hash'];assert b['source_hash']==digest(b['pt'])and a['source_hash']==digest(a['pt'])
    for i,j,f in T.S.TREE:
     run=0
     for t in range(f+1,min(len(b['pt'][i]),len(b['pt'][j]))):run=run+1 if b['pt'][i][t]==b['pt'][j][t]else 0;assert run<24
    sources[q['trial'],q['text']]=(a,b);compared+=1
  packets=0;parents=0
  for path in sorted((G/stage).glob('part*/packets.jsonl')):
   for p in lines(path):
    packets+=1
    if p['control']:continue
    parents+=1;a,b=sources[p['trial'],p['text_kind']];folded_cell=p['id'].startswith(('ALPHA','NAT'));s=b if folded_cell else a;assert p['pt']==s['pt']and p['source_hash']==s['source_hash'];assert len(p['key']['read'])==s['A']
    if p['id'].startswith('ALPHA'):
     k=p['key'];q=frozen['arms']['ALPHA']['by_A'][str(s['A'])];assert k['sampler_spec']==q['spec'];spec=q['spec'];A=s['A'];gaps=[1]*spec.get('n1',0)+[2]*spec.get('n2',0)+[3]*spec.get('n3',0)+[5]*spec.get('n5',0);gaps+=[4]*(A-len(gaps));gaps[-1]+=83-sum(gaps);rd=k['read'];actual=[(rd[(i+1)%A]-rd[i])%83 for i in range(A)];assert sorted(gaps)==sorted(actual)
     h=digest([k['S'],k['read'],k['actions'],k['tapes']]);assert k['tape_hash']==h;group=p['trial'],p['text_kind'];assert group not in tapes or tapes[group]==h;tapes[group]=h
     pr=price_payload(frozen['arms']['ALPHA']['grid_size'],q['proposed'],q['accepted']);assert p['doors']['price']==pr
  counts[stage]=dict(source_pairs=compared,all_packets=packets,parents_linked=parents,alpha_tape_groups=len(tapes),fold_equalities=True,no24=True,law_and_price_equal_frozen=True)
 write(D/'SOURCE_ANCESTRY.json',dict(passed=True,stages=counts,seconds=time.monotonic()-tic));checkpoint('source_ancestry_complete',counts=counts)
if __name__=='__main__':run()
