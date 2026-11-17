"""Independent tiny exhaustive check, using only the open seven-card practice input."""
from em1379_run import *
def brute():
 beg=clock('brute_start');p=packet('toy');given=read(G/'toy_given.json');n,a=7,4;rs=readers(n,a);allrows=list(itertools.permutations(range(n)));result={}
 for law in ('W4','L1249'):
  bank=[]
  for row in allrows:
   moved=sum(i!=x for i,x in enumerate(row))
   if law=='W4' and moved>4:continue
   if law=='L1249' and (moved not in (0,3,4) or (moved==4 and any(row[row[i]]!=i for i in range(n)))):continue
   if any((row[r]+1)%n==rs[1] for r in rs):continue
   bank.append(row)
  found=set();tested=0
  for row in bank:
   T=[list(row) if x==1 else r for x,r in enumerate(given['T'])]
   for q in allrows:
    tested+=1;good=True
    for cipher,crib in zip(p['ciphertext'],p['crib']):
     deck=list(q)
     for g,x in zip(cipher,crib):
      if x is None:break
      if deck[rs[x]]!=g:good=False;break
      deck=[deck[(r+1)%n] for r in T[x]]
     if not good:break
    if good:
     text=decode(p['ciphertext'],dict(q=q,T=T),n,a)
     if text is not None:found.add(tuple(map(tuple,text)))
  expected={tuple(map(tuple,t)) for t in read(G/('toy_brute_'+law+'.json'))}
  assert found==expected and len(found)==(5 if law=='W4' else 2)
  result[law]=dict(candidates=tested,distinct_texts=len(found),all_equal=True)
 checkpoint('INDEPENDENT_BRUTE',status='PASS',results=result,seconds=clock('brute_finish')-beg)
if __name__=='__main__':brute()

def dependencies():
 files=['scripts/wr1377_run.py','scripts/wr1377_refill.cpp','scripts/ix83_1375_refill.cpp']
 revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,timeout=10,text=True).strip();pins=[]
 for path in files:
  current=(ROOT/path).read_bytes();committed=subprocess.check_output(['git','show',revision+':'+path],cwd=ROOT,timeout=10)
  assert current==committed; pins.append(pin(ROOT/path))
 checkpoint('DEPENDENCY_AUDIT',status='PASS',revision=revision,dependencies=pins,scope='Same committed predecessor files as the clean initial checkout; task writes are confined to em1379 and shared closeout paths. Audit records the source revision before upstream synchronization.')

def equivalence():
 proofs=[]
 for z in read(R/'STAGE3.json')['ladder']:
  if not z['returned']:continue
  la=z['plant'].split('_')[1][:2];answer_path=D/'answers'/('w4_'+la+'0.json');ans=read(answer_path);p=packet(z['plant']);stream=G/'outputs'/(z['tag']+'.json.texts.jsonl');selected=None
  for line in stream.open():
   item=json.loads(line)
   if item['rank']==z['returned']['rank']:selected=item['witness'];break
  assert selected is not None and legal(selected,29,27) and legal(ans['key'],29,27)
  assert encrypt(selected['plaintext'],selected,29,27)==p['ciphertext']==encrypt(ans['plaintext'],ans['key'],29,27)
  assert hashlib.sha256(json.dumps(selected['plaintext']).encode()).hexdigest()==z['returned']['text_sha256']
  differences=[dict(message=b,position=t,planted=x,recovered=y) for b,(r,s) in enumerate(zip(ans['plaintext'],selected['plaintext'])) for t,(x,y) in enumerate(zip(r,s)) if x!=y]
  assert 1027-len(differences)==z['returned']['correct']
  proofs.append(dict(tag=z['tag'],correct=z['returned']['correct'],different_characters=len(differences),differences=differences if len(differences)<=32 else None,differences_sha256=hashlib.sha256(json.dumps(differences).encode()).hexdigest(),planted_answer=pin(answer_path),certificate_stream=pin(stream),both_keys_legal=True,both_exact_all_nine_reencrypt=True,ciphertext_equivalence_certified=True,scope='Supplied-row development diagnostic only; no blank-start or owner-gate credit'))
 checkpoint('EQUIVALENCE_DIAGNOSTICS',status='PASS',proofs=proofs)
