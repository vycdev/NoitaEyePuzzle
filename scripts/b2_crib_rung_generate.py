"""Synthetic source/crib/null export. Never runs search or grades answers."""
from b2_crib_rung_common import *

def kernel(f):
 m=types.ModuleType('runtime904');m.__dict__.update(globals());m.L=LENS;m.P=C.c_void_p;m.natural=f.natural;m.LIB=C.CDLL(str(G/'source919.dylib'));sys.modules['runtime904']=m
 return load('null919',D/'nulls904.py')
def frozen(stage):
 name='CRIB_FREEZE.json' if stage=='pilot' else 'GATE_FREEZE.json';z=read(R/name)
 for p,h in z['files'].items():assert sha(ROOT/p)==h,('FREEZE_PIN',p)
 return z

def generate(stage):
 frozen(stage);checkpoint(stage+'_generation_before');t=time.monotonic();f=filler();null=kernel(f);manifest=[]
 for n in ['inputs','sealed_answers','outputs']:(G/f'{stage}_{n}').mkdir(exist_ok=True)
 for A in [27,30]:
  if stage=='gate' and not read(R/'PILOT.json')['alphabets'][str(A)]['eligible']:continue
  for i in range(4):
   seed=(919020000 if stage=='pilot' else 919030000)+A*100+i;bid=SETS[A]['H' if stage=='pilot' else 'P'][i%2]
   p=f.natural(A,bid,seed);key=ENC.key(random.Random(seed+1),A);p=dict(kind='PLANT',key=key,ciphertext=ENC.encode(p['plaintext'],**key),**p)
   q=null.output759(p,seed+10000)
   true=p['plaintext'][0][:48];wrongs=[];sources=[];j=0;want=3 if stage=='pilot' else 63;n=6 if stage=='pilot' else read(R/'PILOT.json')['alphabets'][str(A)]['Lstar']
   while len(wrongs)<want:
    wb=SETS[A]['H'][(1-i%2) if stage=='pilot' else j%2];ws=seed+20000+j;j+=1;w=f.natural(A,wb,ws);crib=w['plaintext'][0][:48]
    # Wrong means distinct at the shortest tested prefix; deduplicate by that
    # prefix, before any key search, never by observed solver behavior.
    if crib[:n]==true[:n] or any(crib[:n]==x[:n] for x in wrongs):continue
    wrongs.append(crib);sources.append(dict(book=wb,seed=ws,windows=w['windows'][:1]))
   menu=[true]+wrongs;random.Random(seed+30000).shuffle(menu);truth_index=menu.index(true)
   for kind,packet in [('PLANT',p),('NULL',q)]:
    case=f'{stage}_{A}_{i}_{kind}';searches=[]
    for j,crib in enumerate(menu):searches.append(dict(id=f'menu{j}',known=__import__('b2_crib_rung_search').known(crib[:n])))
    if stage=='pilot' and kind=='PLANT':
     fault=true[:6];fault[5]=(fault[5]+1)%A;searches.append(dict(id='one_character_fault',known=__import__('b2_crib_rung_search').known(fault)))
     searches.append(dict(id='off_by_one_fault',known=__import__('b2_crib_rung_search').known(p['plaintext'][0][1:7])))
     otherA=30 if A==27 else 27;txt=''.join(alphabet(A)[x] for x in true[:6]);wrong_alphabet=[alphabet(otherA).index(c) if c in alphabet(otherA) else otherA for c in txt]
     # Out-of-alphabet symbols are exact impossible constraints, never coerced.
     searches.append(dict(id='wrong_alphabet_fault',A=otherA,known=__import__('b2_crib_rung_search').known(wrong_alphabet)))
     shift=(i*5+3)%16;searches.append(dict(id='offset',offsetword=p['plaintext'][0][shift:shift+48][:6],cap=120.))
    inp=dict(case=case,A=A,ciphertext=packet['ciphertext'],searches=searches,menu=menu,base_length=n)
    answer=dict(packet=packet,parent=p if kind=='NULL' else None,true_index=truth_index,menu_sources=sources,offset=(i*5+3)%16 if stage=='pilot' else None)
    ip=G/f'{stage}_inputs/{case}.json';ap=G/f'{stage}_sealed_answers/{case}.json';write(ip,inp);write(ap,answer);manifest.append(dict(case=case,path=str(ip.relative_to(G)),sha256=sha(ip),answer_sha256=sha(ap)))
 write(G/f'{stage}_INPUTS.json',manifest);write(R/f'{stage.upper()}_INPUT_COMMITMENT.json',dict(manifest_sha256=sha(G/f'{stage}_INPUTS.json'),rows=manifest,generated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),outputs_not_generated=True))
 charge(stage+'_generation',time.monotonic()-t);checkpoint(stage+'_generation_complete',records=len(manifest))
if __name__=='__main__':generate(sys.argv[1])
