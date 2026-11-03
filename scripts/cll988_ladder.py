"""Fresh opening ladder, sealed before grading. Not an owner gate."""
from cll988_common import *
from cll988_source import packet,provenance
from cll988_model import encode
from cll988_nulls import null904
from cll988_search import call
from cll988_controls import geometry
from lfnm984_physical import replay

def buildnull():
 pins=read(R/'PINS988.json')['files'];args=['clang++','-O3','-std=c++17','-shared','-fPIC']+[pins['scripts/'+n]['path']for n in ['lfn981_null_kernel.cpp','lfn981_null_detect.cpp']]+['-o',str(G/'null988.dylib')]
 subprocess.run(args,check=True,capture_output=True)
def generate(name,bid,seed):
 source=packet('A27',bid,seed);geometry(source['plaintext'],source['pairs']);provenance(source)
 rng=random.Random(seed+1000);w=[rng.randrange(27)for _ in range(4)];q=list(range(83));rng.shuffle(q);ct=encode(w,q,source['plaintext']);validate_framing(ct)
 assert all(x!=y for b in ct for x,y in zip(b,b[1:]));replay(w,q,source['plaintext'],ct)
 write(G/'answers'/(name+'.json'),dict(source=source,w=w,q=q));return source,ct

def main():
 clock('stage2_ladder_before');assert read(R/'DIAGNOSTIC988.json')['label']!='LOOKAHEAD_NO_GAIN';buildnull()
 rungs=[1,1.25,1.5]
 write(R/'LADDER_FREEZE988.json',dict(rungs=rungs,shape='floor(multiplier*each of[24,24,24,5,9,5,20,20,20]); every supplied letter is an opening prefix',plants_per_rung=4,same_four_fresh_plants_across_rungs=True,cap_seconds=60,long_cap_seconds=300,extension='Restart every unresolved plant/wrong/null call at300s; exhaustive calls retained',seeds='plant988100000+i; wrong988102000+i; null988110000+4i',labels='FN_1X if4/4exact and controls exhaustive empty; else FN_1_25X if4/4; else STILL_LONG;1.5x positive control',sealing='all short outputs sealed before grading; all extensions separately sealed',books=read(R/'FRESHNESS988.json')['chosen'],deadline_seconds=8100))
 prepared=[];certs=[]
 for i,book in enumerate(read(R/'FRESHNESS988.json')['chosen']):
  name=f'ladder_{i}';source,ct=generate(name,book['book'],988100000+i);alt=packet('A27',book['book'],988102000+i);nul,cert=null904(ct,988110000+4*i,source['pairs']);assert nul is not None,cert;certs.append(cert)
  for ri,m in enumerate(rungs):
   lens=[int(n*m)for n in OPEN];crib=[b[:n]for b,n in zip(source['plaintext'],lens)];wrong=[b[:n]for b,n in zip(alt['plaintext'],lens)]
   for kind,cipher,c in [('plant',ct,crib),('wrong',ct,wrong),('null',nul,crib)]:prepared.append(dict(name=f'ladder_{ri}_{i}_{kind}',parent=name,rung=m,i=i,kind=kind,ct=cipher,crib=c))
 write(G/'inputs'/'ladder_packets.json',prepared);write(R/'LADDER_NULL_CERTIFICATES988.json',certs)
 write(R/'LADDER_INPUT_SEAL988.json',dict(packets_sha256=sha(G/'inputs'/'ladder_packets.json'),answers={f'ladder_{i}':sha(G/'answers'/f'ladder_{i}.json')for i in range(4)},before_solver=True))
 ss=[]
 for p in prepared:
  s,h=call(p['name'],p['ct'],p['crib'],60);ss.append(s)
  if p['kind']=='null':clock('stage2_short_checkpoint',rung=p['rung'],plant=p['i'])
 write(R/'LADDER_SHORT_OUTPUT_SEAL988.json',dict(outputs={s['name']:s['output_sha256']for s in ss},before_grade=True))
 unresolved=[p for p,s in zip(prepared,ss)if not s['exhaustive']]
 # At most two numerical workers, whole-grid price before long extensions.
 projected=300*len(unresolved)/2+120
 write(R/'LADDER_LONG_PRICE988.json',dict(calls=len(unresolved),worst_machine_seconds=300*len(unresolved),worst_elapsed_seconds=projected,remaining_stage_seconds=8100-elapsed(),admitted=elapsed()+projected<8100 and used()+300*len(unresolved)<17700))
 extensions=[]
 if unresolved and elapsed()+projected<8100 and used()+300*len(unresolved)<17700:
  from concurrent.futures import ThreadPoolExecutor
  with ThreadPoolExecutor(max_workers=2)as pool:
   for offset in range(0,len(unresolved),2):
    batch=unresolved[offset:offset+2];start=time.monotonic();fs=[pool.submit(call,p['name']+'_300',p['ct'],p['crib'],300)for p in batch];out=[f.result()for f in fs]
    append(G/'overlap.jsonl',dict(name='ladder_long'+str(offset),seconds=max(0,sum(s['wall_seconds']for s,h in out)-(time.monotonic()-start))))
    extensions.extend(s for s,h in out);clock('stage2_long_checkpoint',done=offset+len(batch))
 write(R/'LADDER_LONG_OUTPUT_SEAL988.json',dict(outputs={s['name']:s['output_sha256']for s in extensions},before_grade=True))
 rows=[]
 for p,s in zip(prepared,ss):
  chosen=next((v for v in extensions if v['name']==p['name']+'_300'),s);h=[json.loads(x)for x in(G/'outputs'/(chosen['name']+'.jsonl')).read_text().splitlines()][:-1]
  ans=read(G/'answers'/(p['parent']+'.json'));target=ans['source']['plaintext'];exact=bool(h)and h[0]['text']==target and chosen['exhaustive'];correct=sum(a==b for x,y in zip(h[0]['text'],target)for a,b in zip(x,y))if h else 0
  rows.append(dict(name=p['name'],rung=p['rung'],plant=p['i'],kind=p['kind'],short=s,final=chosen,exact=exact,correct=correct))
 summary=[]
 for m in rungs:
  rr=[r for r in rows if r['rung']==m];clean=all(r['final']['status']=='EMPTY'for r in rr if r['kind']!='plant');summary.append(dict(rung=m,letters=sum(int(n*m)for n in OPEN),short_exact=sum(r['short']['exhaustive']and r['exact']for r in rr if r['kind']=='plant'),final_exact=sum(r['exact']for r in rr if r['kind']=='plant'),wrong_keys=sum(r['final']['hits']for r in rr if r['kind']=='wrong'),null_keys=sum(r['final']['hits']for r in rr if r['kind']=='null'),unknown=sum(not r['final']['exhaustive']for r in rr),controls_clean=clean))
 best=next((r for r in summary if r['rung']<=1.25 and r['final_exact']==4 and r['controls_clean']),None);label='STILL_LONG'if best is None else'FN_1X'if best['rung']==1 else'FN_1_25X'
 write(R/'LADDER988.json',dict(label=label,summary=summary,rows=rows,best=best,gate_credit=0))
 clock('stage2_checkpoint',label=label)
if __name__=='__main__':main()
