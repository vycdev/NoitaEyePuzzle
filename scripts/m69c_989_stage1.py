"""Synthetic-only pilots and adapter validation; no Eye packet access."""
from m69c_989_common import *
from m69c_989_engine import *
import m69c_989_reference as V
import m69c_989_source as S
from m69c_989_nulls import null904
from m69c_989_nullcert import certificate

def verify():
 clock('stage1_paths_before');checks=[]
 e=Engine('python');indices=random.Random(989010000).sample(range(len(MENU)),1000)
 for idx in indices:
  r=random.Random();r.seed(MENU[idx],version=2);assert e.rng(3,idx)==[r.getrandbits(32)for _ in range(1000)]
  r.seed(MENU[idx],version=2);d=list(range(83));r.shuffle(d);assert e.shuffle(3,idx)==d
 checks.append(dict(path='CPython3.12 random.seed(str),version2',strings=1000,outputs_each=1000,shuffle83_each=True,label='PASS'))
 # Values expanded by h=31*h+UTF16 code unit, modulo2^32.
 hand={'':0,'a':97,'abc':96354,'hello':99162322,'polygenelubricants':-2147483648,'Aa':2112,'BB':2112,'Noita':75446037,'noita':104998709}
 for s,h in hand.items():assert java_hash(s)==h,(s,java_hash(s),h)
 e=Engine('java');indices=random.Random(989010001).sample(range(len(JAVA)),1000)
 for idx in indices:
  s=JAVA[idx]['hashCode'];r=V.Rand(4,s);assert e.rng(4,idx)==[r.next()for _ in range(1000)];r=V.Rand(4,s);assert e.shuffle(4,idx)==r.shuffle(range(83));assert s<0 and s&((1<<64)-1)>2**32-1
 checks.append(dict(path='Java new Random(sign_extended String.hashCode)',strings=1000,outputs_each=1000,hand_hash_values=hand,shuffle83_each=True,label='PASS',verification='Independent Python implementation of specified48bit Java recurrence; hand UTF16 hashes. No Java executable required.'))
 write(R/'SEEDING989.json',dict(label='PASS',rows=checks,menu_sha256=sha(G/'NSM989.txt'),binary_sha256=sha(G/'menu.dylib')));clock('stage1_paths_checkpoint')

def controls_and_cost():
 rows=[]
 for mode,js in [('python',[3,9]),('java',[4,10])]:
  e=Engine(mode);count=len(MENU)if mode=='python'else len(JAVA)
  for j in js:
   src=S.packet('A27',4980,989020000+100*j);idx=random.Random(989021000+100*j).randrange(count);k=effective(mode,idx);ct=V.codec(j,k,src['plaintext']);assert e.codec(j,idx,src['plaintext'])==ct;assert e.codec(j,idx,ct,True)==src['plaintext'];assert e.tables(j,idx)==V.tables(j,k);f=V.facts(ct,src);assert f['shifted_copies']==18
   z=e.sweep(j,ct,max(0,idx-1),min(count,idx+2));assert z['hits']==[idx] and z['complete']
   z=e.sweep(j,ct,0,count,600);assert z['complete'];assert z['hits']==[idx];ns=z['seconds']/count*1e9;rows.append(dict(id=f'M69-{j+1:02d}'+('S'if mode=='python'else'N'),j=j,mode=mode,count=count,ns_per_entry=ns,whole_seconds=z['seconds'],label='MENU_VERIFIED'if z['seconds']<=600 else'MENU_TOO_SLOW',control_seed_index=idx,table_sha256=digest(V.tables(j,k))))
   write(R/'MENU_COST989.json',dict(rows=rows));clock('menu_cost_checkpoint',proposal=rows[-1]['id'],ns_per_entry=ns,seconds=z['seconds'])

def pilots():
 qs=read(ROOT/'results/marathon69_986_20261103/PROPOSALS986.json')['proposals'];e=Engine();results=[];certs=[]
 write(R/'PILOT_FREEZE989.json',dict(window=2**20,before_pilot_plants=True,seeds=dict(source='989100000+100*j+i',key='989110000+100*j+i',offset='989120000+100*j+i',null='989130000+j'),code_hashes={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('m69c_989_*'))},label_rule='PILOT_PASS iff both unique exact seeds/plaintexts recovered and one structural null empty; PILOT_FAILS iff missing true seed or incomplete; LOOSE iff extra seed or null survivor.'))
 for j in [3,9]:
  clock('pilot_before',proposal=j+1);q=dict(domain=[qs[j]['seed_begin'],qs[j]['seed_end']]);inputs=[];t=time.monotonic()
  for i,bid in enumerate([4980,2917]):
   src=S.packet('A27',bid,989100000+100*j+i);s=random.Random(989110000+100*j+i).randrange(*q['domain']);ct=V.codec(j,s,src['plaintext']);f=V.facts(ct,src);assert f['shifted_copies']==18
   rr=ranges(q,s,2**20,random.Random(989120000+100*j+i).randrange(2**20));name=f'pilot_{j:02d}_{i}';assert not(G/'inputs'/f'{name}.json').exists();write(G/'inputs'/f'{name}.json',dict(proposal=j,mode=None,ciphertext=ct,ranges=rr,facts=f));write(G/'answers'/f'{name}.json',dict(seed=s,source=src,table_sha256=digest(e.tables(j,s))));inputs.append(name)
  parent=read(G/'inputs'/f'pilot_{j:02d}_0.json');ans=read(G/'answers'/f'pilot_{j:02d}_0.json');null,cert=null904(parent['ciphertext'],989130000+j,ans['source']['pairs']);assert null is not None;ind=certificate(parent['ciphertext'],null,cert['permutation'],extra_pairs=ans['source']['pairs']);assert ind['label']=='NULL_CERTIFIED';name=f'pilot_{j:02d}_null';write(G/'inputs'/f'{name}.json',dict(proposal=j,mode=None,ciphertext=null,ranges=parent['ranges']));inputs.append(name);certs.append(dict(name=name,plant=f'pilot_{j:02d}_0',production=cert,independent=ind,pairs=ans['source']['pairs']))
  for name in inputs:
   inp=read(G/'inputs'/f'{name}.json');e.run(j,inp['ciphertext'],inp['ranges'],G/'outputs'/f'{name}.json',seconds=600)
  write(R/f'PILOT_SEAL_{j:02d}.json',dict(rows=[dict(name=n,sha256=sha(G/'outputs'/f'{n}.json'))for n in inputs],before_grading=True))
  grades=[];loose=False
  for name in inputs[:2]:
   ans=read(G/'answers'/f'{name}.json');inp=read(G/'inputs'/f'{name}.json');z=read(G/'outputs'/f'{name}.json');ok=z['complete'] and z['hits']==[ans['seed']];loose|=any(s!=ans['seed']for s in z['hits']);assert V.codec(j,ans['seed'],inp['ciphertext'],True)==ans['source']['plaintext'];grades.append(dict(seed=ans['seed'],hits=z['hits'],exact=ok))
  nul=read(G/'outputs'/f'{inputs[2]}.json');loose|=bool(nul['hits']);label='LOOSE'if loose else'PILOT_PASS'if all(g['exact']for g in grades)and nul['complete']else'PILOT_FAILS';results.append(dict(id=qs[j]['id'],proposal=j,label=label,grades=grades,null_empty=nul['complete']and not nul['hits'],seconds=time.monotonic()-t,covered_seeds=sum(read(G/'outputs'/f'{n}.json')['rows'][0]['seed_count']for n in inputs)));write(R/'PILOT989.json',dict(rows=results));write(R/'PILOT_NULL_CERTIFICATES989.json',dict(rows=certs));clock('pilot_checkpoint',proposal=j+1,label=label)
if __name__=='__main__':stage('stage1',lambda:(verify(),controls_and_cost(),pilots()))
