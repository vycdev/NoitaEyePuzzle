"""Independent physical-card decoder; no circuit/model/solver import."""
from cd1089_common import *
if '--offline'in sys.argv:
 def clock(stage,**kw):
  print(canon(dict(stage=stage,offline_replay=True,**kw)),flush=True);return 0

def parse_packet(path):
 vals=iter(map(int,Path(path).read_text().split()));n,A,K,unknown=[next(vals)for _ in range(4)];bank=[next(vals)for _ in range(A)];hm=[next(vals)for _ in range(A)];actions=[[next(vals)for _ in range(n)]for _ in range(K)];ct=[[next(vals)for _ in range(next(vals))]for _ in range(next(vals))];supplied=next(vals);positions=[next(vals)for _ in range(n)]if supplied else None
 assert list(vals)==[]
 return n,A,K,unknown,bank,hm,actions,ct,positions

def physical(w,n,A,K,unknown,bank,hm,actions,ct,positions,crib):
 initial=w['naming'];h=w['classmap'];assert sorted(initial)==list(range(n));assert len(h)==A and all(0<=v<K for v in h)
 assert unknown or h==hm
 if positions is not None:assert all(initial[positions[g]]==g for g in range(n))
 decoded=[];reencrypted=[]
 for bi,row in enumerate(ct):
  deck=initial[:];pt=[];cy=[]
  for t,glyph in enumerate(row):
   candidates=[a for a in range(A)if deck[bank[a]]==glyph];assert len(candidates)==1
   a=candidates[0];pt.append(a);cy.append(deck[bank[a]])
   if crib is not None and t<len(crib[bi]):assert a==crib[bi][t]
   old=deck[:]
   for site in range(n):deck[site]=old[actions[h[a]][site]]
  decoded.append(pt);reencrypted.append(cy)
 assert decoded==w['text']and reencrypted==ct
 return sum(map(len,ct))

def qualify():
 clock('independent_decoder_qualification_before');rows=[];characters=0;witnesses=0
 for c in [json.loads(s)for s in(G/'calls.jsonl').read_text().splitlines()]:
  if not c['label'].startswith(('control_','full_','tree_')):continue
  vals=parse_packet(ROOT/c['input']['path']);meta=read(ROOT/c['crib']['path']);o=read(ROOT/c['output']['path'])
  for w in o['witnesses']:characters+=physical(w,*vals,meta['crib']);witnesses+=1
  rows.append(dict(label=c['label'],witnesses=len(o['witnesses'])))
 write(R/'DECODER_QUALIFICATION1089.json',dict(status='PASS',calls=len(rows),witnesses=witnesses,characters=characters,rows=rows,source=pin(Path(__file__))))
 clock('independent_decoder_qualification_complete',calls=len(rows),witnesses=witnesses)

def main():
 clock('stage5_recount_before');calls=[json.loads(s)for s in(G/'calls.jsonl').read_text().splitlines()];rows=[];total=0;witnesses=0
 for c in calls:
  for k in ['input','output','crib']:
   assert sha(ROOT/c[k]['path'])==c[k]['sha256']
  vals=parse_packet(ROOT/c['input']['path']);meta=read(ROOT/c['crib']['path']);o=read(ROOT/c['output']['path'])
  assert c['classes']==len(o['witnesses'])and c['status']==o['status']
  count=0
  for w in o['witnesses']:count+=physical(w,*vals,meta['crib']);witnesses+=1
  total+=count;rows.append(dict(label=c['label'],status=c['status'],witnesses=len(o['witnesses']),characters=count,input_sha256=c['input']['sha256'],output_sha256=c['output']['sha256']))
 reduced=read(R/'CONTROLS1089.json')['reduced']
 for r in reduced:
  x=read(ROOT/r['artifact']['path']);o=read(ROOT/r['call']['output']['path']);assert o['status']=='COMPLETE'and {tuple(map(tuple,w['text']))for w in o['witnesses']}=={tuple(map(tuple,p))for p in x['expected']}
 detail=G/'RECOUNT_DETAILS1089.json';write(detail,rows)
 write(R/'RECOUNT1089.json',dict(status='PASS',calls=len(rows),witnesses=witnesses,characters=total,reduced_complete_sets=len(reduced),details=pin(detail),method='Independent literal83card arrays, rank lookup and right-composition update from serialized public action tables. Every emitted text decoded literally, every crib checked, every full key reencrypts all bodies. EMPTY/cap counts recounted from sealed records; full-size EMPTY proofs are not independently re-solved.'))
 clock('stage5_recount_complete',calls=len(rows),witnesses=witnesses,characters=total)
if __name__=='__main__':qualify()if '--qualify'in sys.argv else main()
