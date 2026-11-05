"""Freeze every unsearched English Kalevala R0 crib and matched puzzle controls.
Run only after the one1059 seeded-deck sweep has terminated. No new Eye solve.
"""
from m69r1059_audit import *
import shutil,collections,itertools,random,math
T=ROOT/'results/marathon72_1002_20261104';P=G/'tail_package'
SHAPE=[30,30,30,6,11,6,25,25,25];ABC='abcdefghijklmnopqrstuvwxyz '
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in(4,6,7,8)and j in(4,6,7,8)else 5)for i in range(9)for j in range(i+1,9)]

def sig(prefixes):return digest(prefixes)
def unique_entries(rows):
 # Every constraint depends only on each retained crib prefix. Collapsing equal
 # prefixes to the minimum line in each body preserves lexicographically first
 # positional representatives. All cells used here have zero A/B tuples.
 import m72_1002_tree as t
 _,support=t.supported(rows);lookup={r['line']:r for r in rows};ds=[]
 for b,n in enumerate(SHAPE):
  reps={}
  for line in sorted(support[b]):reps.setdefault(lookup[line]['text'][:n],line)
  ds.append(frozenset(reps.values()))
 compat={}
 def grow(b,domains,chosen):
  if b==9:
   prefixes=[lookup[i]['text'][:n]for i,n in zip(chosen,SHAPE)]
   yield dict(id='C:'+':'.join(map(str,chosen)),lines=chosen,prefixes=prefixes);return
  for line in sorted(domains[b]):
   nd=domains[:];ok=True;text=lookup[line]['text']
   for c in range(b+1,9):
    f=next(f for i,j,f in TREE if(i,j)==(b,c));key=(c,f,text[:f+1])
    if key not in compat:compat[key]=frozenset(i for i in ds[c]if lookup[i]['text'][:f]==text[:f]and lookup[i]['text'][f]!=text[f])
    nd[c]=domains[c]&compat[key]
    if not nd[c]:ok=False;break
   if ok:yield from grow(b+1,nd,chosen+[line])
 yield from grow(0,ds,[])

def main():
 clock('stage4_before');assert (G/'M69-01/FINISH.json').exists();assert (START+datetime.timedelta(seconds=12600)-datetime.datetime.now(datetime.timezone.utc)).total_seconds()>=2700,'45 minutes required at stage4 start'
 assert not P.exists(),'NO_REBUILD_IN_PLACE';P.mkdir();(P/'shards').mkdir();(P/'tables').mkdir()
 pins=[];metadata={}
 def pin(path,h=None):
  actual=sha(path);assert h is None or actual==h,(path,actual,h);pins.append(dict(path=str(path.relative_to(ROOT)),sha256=actual,bytes=path.stat().st_size));return actual
 fr=read(T/'FREEZE1002.json')
 for p,h in fr['scripts'].items():pin(ROOT/p,h)
 for p,h in fr['build']['files'].items():pin(ROOT/p,h)
 for n in ['FREEZE1002.json','GATE_RESULT1002.json','EYE_RESULT1002.json','MENU1002.json','COUNTS1002.json','GENERATED_MANIFEST1002.json','EYE_NULL_CERTIFICATES_A27_1002.json']:
  metadata[str((T/n).relative_to(ROOT))]=pin(T/n)
 full=T/'generated/GENERATED_MANIFEST_FULL1002.json';pin(full,read(T/'GENERATED_MANIFEST1002.json')['sha256']);inventory={x['path']:x for x in read(full)['files']}
 def historical(path):return pin(path,inventory[str(path.relative_to(ROOT))]['sha256'])
 for n in ['menu_A27.json','power_reserved_A27.json','windows_KAL_EN_R0_27.json','windows_KAL_FI_R1_27.json','windows_KAL_FI_R2_27.json','calls1002.jsonl','EYE_INPUT.json']:historical(T/'generated'/n)
 for src,dst in [(T/'generated/engine27',P/'engine'),(T/'generated/tables/M61_A4_A27.actions',P/'tables/27_M61_A4.actions'),(ROOT/'scripts/m72_1002_physical.py',P/'physical.py')]:shutil.copy2(src,dst);assert sha(src)==sha(dst)
 from m69r1059_tail_build import build
 build()
 source=read(T/'generated/windows_KAL_EN_R0_27.json');oldmenu=read(T/'generated/menu_A27.json');reserved=read(T/'generated/power_reserved_A27.json');used=set();n=0
 remaining=P/'REMAINING_CRIBS.jsonl'
 with remaining.open('w')as out:
  for rank,e in enumerate(unique_entries(source),1):
   n+=1;h=sig(e['prefixes']);assert h not in used;used.add(h)
   if rank<=1000:assert e['prefixes']==oldmenu['real'][rank-1]['prefixes']
   elif rank<=1002:assert e['prefixes']==reserved[rank-1001]['prefixes']
   else:out.write(json.dumps(dict(**e,rank=rank,kind='real'),sort_keys=True,separators=(',',':'))+'\n')
 assert n==486720
 # Separate weighted unique-leaf count, independent of the compressed enumerator.
 from m72_1002_counts import unique_total
 assert unique_total(source)==n
 # D2 uses the same preassigned1002 natural sources, R1/R2 round robin, but
 # skips its already-used100 natural decoys. No new source is selected on yield.
 d2old={sig(e['prefixes'])for e in oldmenu['D2']};d2used=set();generators=[iter(unique_entries(read(T/'generated'/f'windows_KAL_FI_{rep}_27.json')))for rep in ['R1','R2']]
 active=list(enumerate(generators))
 def natural():
  while active:
   for j,it in active[:]:
    try:e=next(it)
    except StopIteration:active.remove((j,it));continue
    h=sig(e['prefixes'])
    if h in used or h in d2old or h in d2used:continue
    d2used.add(h);used.add(h);yield dict(**e,id=f'D2:KAL_FI_R{1+j}:{e["id"]}',rank=len(d2used),kind='D2')
 ng=natural();shards=[];d1count=d2count=realcount=0;stream=remaining.open()
 while True:
  chunk=[json.loads(line)for line in itertools.islice(stream,500)]
  if not chunk:break
  d1=[]
  for e in chunk:
   seed=1059000000+e['rank']
   while True:
    letters=list(ABC[:-1]);random.Random(seed).shuffle(letters);tr=dict(zip(ABC,letters+[' ']));prefixes=[''.join(tr[c]for c in s)for s in e['prefixes']];h=sig(prefixes)
    if h not in used:break
    seed+=1
   used.add(h);d1.append(dict(id='D1:'+e['id'],rank=e['rank'],kind='D1',seed=seed,prefixes=prefixes))
  d2=list(itertools.islice(ng,math.ceil(len(chunk)/10)));assert len(d2)==math.ceil(len(chunk)/10)
  es=chunk+d1+d2;path=P/'shards'/f'{len(shards):04d}.json';path.write_text(json.dumps(es,sort_keys=True,separators=(',',':'))+'\n')
  shards.append(dict(path=str(path.relative_to(ROOT)),sha256=sha(path),real=len(chunk),D1=len(d1),D2=len(d2),entries=len(es),ranks=[chunk[0]['rank'],chunk[-1]['rank']]))
  d1count+=len(d1);d2count+=len(d2);realcount+=len(chunk)
 stream.close();assert(realcount,d1count,d2count,len(shards))==(485718,485718,48572,972)
 write(P/'SHARDS.json',dict(shards=shards,real=realcount,D1=d1count,D2=d2count,parent_calls=realcount+d1count+d2count,all_calls=5*(realcount+d1count+d2count)))
 # Freeze four fresh parent nulls under the exact1002 generator/certificate.
 from m72_1002_nulls import generate
 ct=read(T/'generated/EYE_INPUT.json')['ciphertext'];packets={'parent':dict(ciphertext=ct)};certs=[]
 for i in range(4):
  seed=1059900000+i;nul,cert=generate(ct,seed);assert cert['label']=='NULL_CERTIFIED';packets[f'null{i}']=dict(ciphertext=nul);certs.append(cert)
 write(P/'PACKETS.json',packets)
 write(R/'TAIL_NULL_PLAN1059.json',dict(status='FROZEN_NOT_RUN',seeds=list(range(1059900000,1059900004)),certificates=certs,rule='Four complete null passes over every frozen real/D1/D2 shard before any parent call. Any null key or cap stops the job. Parent keys stop for physical review; completed caps never retry.'))
 # Historical-only test calls: three exhaustive gate positives, two gate nulls, three Eye calls. The fourth historical positive capped and its finite search counters cannot be timing-blind replayed exactly.
 calls=[json.loads(s)for s in(T/'generated/calls1002.jsonl').read_text().splitlines()];selected=[z for z in calls if z['name'].startswith('GATE_A27')and z['hits']and z['exhaustive']]
 selected += [z for z in calls if z['name'].startswith('GATE_NULL_A27')][:2]
 selected += [z for z in calls if z['name'].startswith('EYE_A27_p0_real')][:3]
 assert len(selected)==8
 specs=[]
 for z in selected:
  ip=T/'generated/inputs'/(z['name']+'.in');op=T/'generated/outputs'/(z['name']+'.jsonl');historical(ip);historical(op);assert sha(ip)==z['input_sha256']and sha(op)==z['output_sha256']
  specs.append(dict(source_name=z['name'],input_path=str(ip.relative_to(ROOT)),output_path=str(op.relative_to(ROOT)),input_sha256=sha(ip),output_sha256=sha(op)))
 (G/'controls').mkdir(exist_ok=True);write(G/'controls/TAIL_REPLAY_LIST.json',dict(mode='COMPLETED1002_REPLAY',calls=specs))
 payload={str(p.relative_to(ROOT)):sha(p)for p in [P/'engine',P/'tables/27_M61_A4.actions',P/'physical.py',P/'SHARDS.json',P/'PACKETS.json']}
 write(R/'TAIL_PACKAGE1059.json',dict(status='FROZEN',metadata=metadata,payload_hashes=payload,remaining_path=str(remaining.relative_to(ROOT)),remaining_sha256=sha(remaining),rules=dict(alphabet=ABC,shape=SHAPE,model='M61_A4',cap=60,witness_limit=1000,exact=True,domain=729,frame='933 c0 excluded',D1='Independent bijective relabeling fixing SPACE; seed1059000000+original_rank, increment only for exact alias.',D2='1002 preassigned FI R1/R2 natural pools round robin, excluding100 previously consumed decoys; no source selection on yield.',ordering='Canonical first positional representative per distinct crib; ranks1..1000 searched,1001..1002 reserved,1003..486720 pending. Shards500real+D1+ceil(real/10)D2; null phases0..3 all finish before parent phase.'),counts=dict(distinct=n,excluded_searched=1000,excluded_reserved=2,real=realcount,D1=d1count,D2=d2count,parent=realcount+d1count+d2count,total=5*(realcount+d1count+d2count))))
 write(R/'TAIL_PINS1059.json',dict(status='PASS',checks=len(pins),files=pins,remaining_sha256=sha(remaining),distinct_recount=n,first1000_and_two_reserved_match=True))
 clock('stage4_package_checkpoint',real=realcount,D1=d1count,D2=d2count)
if __name__=='__main__':main()
