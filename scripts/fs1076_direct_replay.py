"""Independently replay direct finite-oracle and supplied-key helper invocations."""
from fs1076_solver import *
import fs1076_numeric_model as numeric

def main():
 clock('direct_controls_replay_before');dest=G/'direct_replay';dest.mkdir(exist_ok=True);rows=[]
 for mi,m in enumerate(MODELS):
  rng=random.Random(1074100000+mi);n=7;K=sizes(m,n)[0];key=[rng.randrange(K),rng.randrange(K),rng.randrange(n)];pt=[[rng.randrange(3)for _ in range(k)]for k in [13,11]];naming=list(range(n));rng.shuffle(naming);rank,_=encode(m,key,pt,n=n,a=3);ct=[[naming[x]for x in row]for row in rank];packet='2\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r))for r in ct)+'\n';ip=dest/f'{m}.txt';ip.write_text(packet);op=dest/f'{m}_oracle.json';op.write_text(subprocess.check_output([str(G/'tiny'),str(mi),'7','3'],input=packet,text=True));keys=read(op);expected=collections.Counter()
  for u,v,q,*iv in keys:
   p=fast_decode(m,ct,dict(key=[u,v,q],inverse=iv),n=n);expected[coreof(p),firstof(p)]+=1
  old=read(G/f'outputs/call_tiny_{m}.json');actual={(z['core'],v['first']):v['key_count']for z in old['classes']for v in z['variants']};assert actual==expected
  rows.append(dict(kind='independent_tiny_oracle_replay',model=m,input=pin(ip),output=pin(op),keys=len(keys),classes=len({k[0]for k in expected}),all_multiplicities_equal=True))
 selected=['BEATTY','TWOHOLE','ODDSKIP','GRAYCLOCK','CARRY13']
 for mi,m in enumerate(selected):
  rng=random.Random(1076700000+mi);n=7;K=numeric.sizes(m,n)[0];key=[rng.randrange(K),rng.randrange(K),rng.randrange(n)];pt=[[rng.randrange(3)for _ in range(k)]for k in [13,11]];rank,_=numeric.encode(m,key,pt,n=n,a=3);naming=list(range(n));rng.shuffle(naming);ct=[[naming[x]for x in row]for row in rank];packet='2\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r))for r in ct)+'\n';ip=dest/f'{m}.txt';ip.write_text(packet);op=dest/f'{m}_oracle.json';op.write_text(subprocess.check_output([str(G/'numeric_oracle'),str(mi),'7','3'],input=packet,text=True));expected={(x,y):c for x,y,c in read(op)};old=read(G/f'outputs/call_numeric_tiny_{m}.json');actual={(z['core'],v['first']):v['key_count']for z in old['classes']for v in z['variants']};assert actual==expected
  rows.append(dict(kind='independent_tiny_oracle_replay',model=m,input=pin(ip),output=pin(op),keys=sum(expected.values()),classes=len({k[0]for k in expected}),all_multiplicities_equal=True))
  K=numeric.sizes(m)[0];key=[rng.randrange(K),rng.randrange(K),rng.randrange(83)];pt=[[rng.randrange(27)for _ in range(k)]for k in L];rank,_=numeric.encode(m,key,pt);naming=list(range(83));rng.shuffle(naming);ct=[[naming[x]for x in row]for row in rank];iv=[naming.index(x)for x in range(83)];packet='9\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r))for r in ct)+'\n'+' '.join(map(str,iv))+'\n';ip=dest/f'{m}_full_given.txt';ip.write_text(packet);op=dest/f'{m}_full_given.json';op.write_text(subprocess.check_output([str(G/'numeric'),str(mi),'83','27','30','200000',*map(str,key)],input=packet,text=True));o=read(op);assert o['status']=='COMPLETE'and len(o['classes'])==1 and o['classes'][0]['class_size']==1;c=o['classes'][0];assert len(c['variants'])==1;v=c['variants'][0];p=class_plain(c,v);assert p==pt and numeric.physical(m,key,pt)==rank
  rows.append(dict(kind='full_supplied_key_native_replay',model=m,input=pin(ip),output=pin(op),classes=1,characters=sum(L),exact_independent_physical_reencryption=True))
 write(R/'DIRECT_REPLAY1076.json',dict(status='PASS',rows=rows,original_direct_calls=14,replay_direct_calls=len(rows),independent_oracles=9,supplied_key_native_controls=5,no_eye_input_or_solver=True));clock('direct_controls_replay_complete',calls=len(rows))
if __name__=='__main__':main()
