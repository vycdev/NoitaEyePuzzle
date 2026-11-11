"""Compact puzzle-key witnesses and deterministic replay without rerunning search.

python -B scripts/hw1321_witnesses.py seal
python -B scripts/hw1321_witnesses.py replay [--historical]
Restore pinned public books with hw1321_restore.py first if needed. Historical
mode bypasses only this completed run's calendar deadline for read-only replay.
"""
from hw1321_run import *
from hw1321_audit import physical

def projected(p,key,tables):
 rs=p['readers'];lookup={r:j for j,r in enumerate(rs)};reset=inverse(key['q']);push=[inverse([(v+1)%29 for v in row])for row in key['T']];result=[];hits=known=0;score=lm=0.
 for ct,crib in zip(p['ciphertext'],p['crib']):
  pos=reset[:];text=[]
  for y,forced in zip(ct,crib):
   r=pos[y];x=lookup.get(r,-1)
   if x>=0:hits+=1
   else:score-=12
   if forced is not None:
    if r==rs[forced]:score+=20;known+=1
    else:d=abs(r-rs[forced]);score-=.3*min(d,29-d)
    x=forced
   order=min(4,len(text)+1);context=tuple(text[-(order-1):])if order>1 else();lp=tables[f'lp{order}'][context]
   if x<0:x=int(np.argmax(lp))
   value=float(lp[x]);lm+=value;score+=value;text.append(x);pos=[push[x][v]for v in pos]
  result.append(text)
 return result,hits,known,score,lm

def seal():
 clock('key_witness_seal_before');rows=[]
 for stage in ('STAGE1','PILOT','KNOWN75','CONTROLS','STAGE3'):
  path=R/(stage+'.json')
  if not path.exists():continue
  for r in read(path)['rows']:
   tag=r['tag'];p=read(G/'inputs'/(tag+'.json'));a=read(G/'answers'/(p['answer_tag']+'.json'));o=read(G/'outputs'/(tag+'.json'))
   rows.append(dict(stage=stage,tag=tag,plant=p['answer_tag'],seed=a['seed'],book=a['book'],plant_law=a['law'],solver_law=o['law'],language=p['language'],prefix_lengths=[sum(x is not None for x in row)for row in p['crib']],key_tokens=' '.join(map(str,o['key']['q']+sum(o['key']['T'],[]))),correct=r['correct'],certificate=r['certificate'],reader_hits=r['reader_hits'],crib_hits=r['crib_hits'],objective=r['objective'],lm=r['lm'],ciphertext_sha256=hashlib.sha256(json.dumps(p['ciphertext'],separators=(',',':')).encode()).hexdigest(),crib_sha256=hashlib.sha256(json.dumps(p['crib'],separators=(',',':')).encode()).hexdigest(),plaintext_sha256=hashlib.sha256(json.dumps(o['plaintext'],separators=(',',':')).encode()).hexdigest()))
 dump('KEY_WITNESSES',dict(rows=rows,encoding='812 space-separated decimal tokens:29 reset names, then27 move rows of29 entries. No plaintext bodies. Public source seeds and pinned books reconstruct the original packets; keys reproduce the exact selected paths without another time-budgeted search.'))
 clock('key_witness_seal_checkpoint')

def replay(historical=False):
 if not historical:clock('key_witness_replay_before')
 if not(G/'moves.npz').exists():
  S,V,T=move_enum(29);np.savez(G/'moves.npz',sites=S,images=V,types=T)
 books={b['id']:b for b in read(R/'RESERVATIONS.json')['books']};tables={}
 for lang in ('en','fi'):
  path=G/f'lm_{lang}.npz'
  if not path.exists():shutil.copyfile(OLD/f'lm_{lang}.npz',path)
  tables[lang]=np.load(path)
  raw=np.concatenate([tables[lang][f'lp{i}'].ravel()for i in range(1,5)]).astype(np.float64).tobytes();expected=next(x['sha256']for x in read(R/'PROTOCOL.json')['LM']if x['path'].endswith(f'lm_{lang}.bin'))
  assert hashlib.sha256(raw).hexdigest()==expected
 cached={};rows=[]
 for w in read(R/'KEY_WITNESSES.json')['rows']:
  if w['plant']not in cached:
   b=books[w['book']];body=ROOT/b['body']['path'];assert pin(body)==b['body'];pt,_=source(body.read_text(),w['seed'],w['plant']=='shuffle')
   key,_=wkey(w['seed']+10**13)if w['plant_law']=='W4'else keygen(w['seed']+10**13,29);ct=encrypt(pt,key,29);assert decrypt(ct,key,29)==pt
   cached[w['plant']]=(pt,ct)
  pt,ct=cached[w['plant']];p=dict(n=29,a=27,readers=readers(29),ciphertext=ct,crib=[[x if t<k else None for t,x in enumerate(row)]for row,k in zip(pt,w['prefix_lengths'])],solver_law=w['solver_law'])
  assert hashlib.sha256(json.dumps(ct,separators=(',',':')).encode()).hexdigest()==w['ciphertext_sha256']
  assert hashlib.sha256(json.dumps(p['crib'],separators=(',',':')).encode()).hexdigest()==w['crib_sha256']
  z=list(map(int,w['key_tokens'].split()));assert len(z)==812;key=dict(q=z[:29],T=[z[29+j*29:29+(j+1)*29]for j in range(27)])
  text,hits,known,score,lm=projected(p,key,tables[w['language']]);cert=physical(p,key,text)
  assert cert==w['certificate']and hits==w['reader_hits']and known==w['crib_hits']
  correct=sum(x==y for rr,tt in zip(pt,text)for x,y in zip(rr,tt));assert correct==w['correct']
  assert abs(score-w['objective'])<1e-7 and abs(lm-w['lm'])<1e-7
  assert hashlib.sha256(json.dumps(text,separators=(',',':')).encode()).hexdigest()==w['plaintext_sha256']
  rows.append(dict(tag=w['tag'],correct=correct,certificate=cert))
 if not historical:dump('WITNESS_REPLAY',dict(status='PASS',rows=rows,characters=1027*len(rows),public_plants_regenerated=len(cached),search_reruns=0));clock('key_witness_replay_checkpoint')
 print('WITNESS_REPLAY_PASS',len(rows),flush=True)
if __name__=='__main__':
 priority()
 if sys.argv[1]=='seal':seal()
 elif sys.argv[1]=='replay':replay('--historical'in sys.argv)
