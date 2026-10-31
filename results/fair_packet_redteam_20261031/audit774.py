print('774_AUDIT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sampler774 import *
import statistics,ctypes
clock('stage1_before')
start=time.process_time();prior=REPO/'results/lazy_deck_search_20261031';sys.path.insert(0,str(prior))
import native773 as ref
model=load('audit_model774',OLD/'generated/code/model518.py')
# Independent draw agrees byte-for-byte with unchanged Python law on same PRNG.
for i in range(256):
 p=packet(753500000 if i%2 else 749200100)['params'];r1=random.Random(774010000+i);r2=random.Random(774010000+i);k=draw(p,r1);assert k==model.make_key(p,r2)
 pk=packet([753500000,749200100,753100000,749200001][i%4]);p=pk['params'];k=ref.randkey(p,774011000+i);ours=dl(k,pk['ciphertext']);theirs=ref.Eval(pk).run(k)
 assert (ours['DL'],ours['nodes'],ours['capped'])==(theirs['DL'],theirs['nodes'],theirs['capped'])
 if ours['completions']:assert ours['completions'][0]['text']==theirs['text'] and ours['completions'][0]['binding']==theirs['binding']
save('DECODER_256.json',dict(keys=256,DL_nodes_caps_bindings_text_identical=True,independent_law_draws_identical=256,cpu=time.process_time()-start))
# Exhaustive physical-deck maxima, separately implemented in native code.
arr=lambda xs:(ctypes.c_int*len(xs))(*xs)
for n in [6,7]:
 p=model.params(n,a=3);p['f']=max(3,n//2);pk,_=model.plant(p,774020000+n);flat=flatten(pk['ciphertext']);starts=sum(([1]+[0]*(len(row)-1) for row in pk['ciphertext']),[]);rows=[]
 for i in range(64):
  k=draw(p,random.Random(774021000+n*100+i));x=dl(k,pk['ciphertext'],cap=10000000);b=_unused if False else 0
  import sampler774
  b=sampler774._lib.brute774(n,p['a'],len(flat),arr(flat),arr(starts),arr(k['read']),arr(flatten(k['actions'])))
  assert not x['capped'] and b==x['DL'];rows.append(b)
 save(f'BRUTE_N{n}.json',dict(keys=64,maxima=rows,all_match=True))
# One-hole action identity and deterministic no-repeat stream; inspect every closed key.
for A in [4,3]:
 p=model.params(11,a=A);counts=dict(draws=4096,closed=0,identity_pass=0,stream_pass=0,identity_fail=0,stream_fail=0);witness0=None
 for i in range(4096):
  r=random.Random(774030000+A*10000+i);k=draw(p,r);F=set(k['F'])
  if any(set(u[x] for x in F)!=F for u in k['actions']) or set(k['S'][x] for x in F)!=F:continue
  counts['closed']+=1;holes=F-set(k['read']);identity=len(holes)==1 and all(u[next(iter(holes))]==k['read'][j] for j,u in enumerate(k['actions']))
  counts['identity_pass' if identity else 'identity_fail']+=1
  ct=[]
  for length in p['lengths']:
   row=[k['read'][0]]
   for t in range(1,length):row.append(r.choice(sorted(F-{row[-1]})))
   ct.append(row)
  x=dl(k,ct,cap=1000000);ok=x['DL']==sum(p['lengths']);counts['stream_pass' if ok else 'stream_fail']+=1
  if not ok and witness0 is None:witness0=dict(key=k,ciphertext=ct,DL=x['DL'])
 if A==4:assert counts['identity_fail']==0 and counts['stream_fail']==0
 save(f'ONE_HOLE_A{A}.json',dict(**counts,counterexample=witness0,theorem='A=f-1 only; f-2 leaves two unreadable sites, image U_j(R) omits one other bank card in addition to the emitted card'))
# Same native PRNG seeds as 773, evaluate with independent decoder and unchanged source check.
rows=[];oldrows=json.loads((prior/'RANDOM_FRESH.json').read_text());cache={}
for ti,oldrow in enumerate(oldrows):
 tag=oldrow['tag'];pk=packet(tag);p=pk['params'];full=positive=0;unique=set();c=time.process_time()
 for i in range(10000):
  k=ref.randkey(p,773100000+ti*100000+i);x=dl(k,pk['ciphertext']);full+=x['DL']==sum(p['lengths'])
  if x['completions']:
   seq=x['completions'][0]['text'];code=tuple(canon(seq))
   if code not in cache:cache[code]=tree(split(seq,p['lengths']))==p['prefix'] and probability(p,split(seq,p['lengths']))>0
   if cache[code]:positive+=1;unique.add(code)
 assert full==oldrow['DL_full'] and positive==oldrow['DL_classes'] and len(unique)==oldrow['DL_unique_classes']
 rows.append(dict(tag=tag,draws=10000,full=full,source_positive=positive,unique_classes=len(unique),matches_exactly=True,binomial_p=1.0,cpu=time.process_time()-c));save('RATE_REPLAY.json',rows);print('RATE',tag,full,positive,flush=True)
clock('stage1_decoder_checkpoint')
# Stream 64 W1 K0 blocks from lane1, never write any block/key/text copy.
B=Path('/Users/vycdev/code/NoitaEyePuzzle/results/clean_class_corner_20261031/generated/main/packets.jsonl');krows=[]
with B.open() as f:
 for line in f:
  b=json.loads(line)
  if b.get('id')!='K0_W1':continue
  k=b['key'];n=len(k['S']);A=len(k['read']);text=b['pt'];out={}
  base=dict(n=n,a=A,deck=k['deck'],read=k['read'],actions=k['actions']);observed=physical_gather(base,text);assert physical_positions(base,text)==observed and observed==b['S'] and sum(map(len,observed))==1027
  for name in ['pairs','core_pairs']:
   actions=[]
   for ps in k[name]:
    u=k['S'].copy()
    for x,y in ps:u[x],u[y]=u[y],u[x]
    actions.append(u)
   kk={**base,'actions':actions};out[name]=dict(action_matches=sum(x==y for x,y in zip(actions,k['actions'])),all_reencrypt=physical_gather(kk,text)==observed and physical_positions(kk,text)==observed,counts=[len(ps) for ps in k[name]])
  assert out['core_pairs']['action_matches']==A and out['core_pairs']['all_reencrypt']
  counts=out['core_pairs']['counts'];bits=[q*math.log2(n*(n-1)//2) for q in counts]
  fake=dict(params=dict(n=n,a=A,m=16,f=len(k['regionF'])),ciphertext=observed)
  krows.append(dict(index=b['index'],language=b['language'],line_sha=hashlib.sha256(line.encode()).hexdigest(),n=n,a=A,length=1027,**out,guard_inactive=k['guard_universally_inactive'],d=k['d'],H=k['H'],mechanical_bits_per_letter=bits,scoreboard_12m=192,actual_12m=[12*q for q in counts],shape=shape(fake)))
  if len(krows)==64:break
assert len(krows)==64
save('K0_AUDIT.json',krows)
save('AUDIT_STATUS.json',dict(pass_all=True,required=['DL256','rates14x10000 exact','brute64N6+64N7','onehole4096','K0_64'],cpu=time.process_time()-start,checkpoint=clock('stage1_checkpoint')))
