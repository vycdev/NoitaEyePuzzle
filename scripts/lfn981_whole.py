from lfn981_common import *
from lfn981_source import packet,provenance
from lfn981_model import encode
from lfn981_controls import geometry
from lfn981_nulls import null904
from lfn981_search import call
def build_null():
 t=time.monotonic();p=subprocess.run(['clang++','-O3','-std=c++17','-shared','-fPIC',str(ROOT/'scripts/lfn981_null_kernel.cpp'),str(ROOT/'scripts/lfn981_null_detect.cpp'),'-o',str(G/'null981.dylib')],capture_output=True,text=True);assert p.returncode==0,p.stderr;charge('compile_null',time.monotonic()-t)
def generate(name,bid,seed):
 source=packet('A27',bid,seed);geometry(source['plaintext'],source['pairs']);assert provenance(source)==1027
 rng=random.Random(seed+1000);w=[rng.randrange(27)for _ in range(4)];q=list(range(83));rng.shuffle(q);ct=encode(w,q,source['plaintext']);validate_framing(ct)
 assert all(x!=y for b in ct for x,y in zip(b,b[1:]));assert all(pattern(ct[b][s:s+n])==pattern(ct[c][t:t+n])for b,s,c,t,n in source['pairs'])
 answer=dict(source=source,w=w,q=q);write(G/'answers'/(name+'.json'),answer);write(G/'inputs'/(name+'.json'),dict(ciphertext=ct))
 return source,w,q,ct
def main():
 clock('stage2_whole_before');assert read(R/'CONTROLS.json')['status']=='PASS';price('STAGE2',12,145,1800,reserve_seconds=60)
 write(R/'WHOLE_FREEZE.json',dict(plants=4,books=read(R/'SOURCES.json')['pilot'],seeds=[981100000+i for i in range(4)],cap_seconds=145,nulls_per_plant=2,whole_plaintext=True,selection='lexicographically smallest complete keyword/naming representative',W_TIGHT='truth survives; all legal keys reproduce supplied entire plaintext, at least3of4 exhaustive; all8nulls exhaustive0keys',W_LOOSE='nontruth text or null witness',W_SLOW='fewer3of4 exhaustive plant censuses or unresolved null',namings='one representative per unused-site permutation class, exact completion multiplicity factorial(unseen)'))
 build_null();prepared=[];certs=[]
 for i,bid in enumerate(read(R/'SOURCES.json')['pilot']):
  name='whole'+str(i);source,w,q,ct=generate(name,bid,981100000+i);prepared.append((name,ct,source['plaintext']))
  for j in range(2):
   nul,cert=null904(ct,981110000+4*i+j,source['pairs']);assert nul is not None,cert;certs.append(cert)
   write(G/'inputs'/(name+f'_null{j}.json'),dict(ciphertext=nul));prepared.append((name+f'_null{j}',nul,source['plaintext']))
 write(R/'WHOLE_NULL_CERTIFICATES.json',dict(rows=certs))
 write(R/'WHOLE_INPUT_SEAL.json',dict(inputs={name:sha(G/'inputs'/(name+'.json'))for name,_,_ in prepared},answers={f'whole{i}':sha(G/'answers'/f'whole{i}.json')for i in range(4)},procedural_separation='Same executor, separate solver-input and evaluator-answer files; no OS/human blinding claim. Whole plaintext deliberately supplied.'))
 outputs=[]
 for name,ct,plain in prepared:
  s,h=call(name,ct,plain,145);outputs.append(s)
 write(R/'WHOLE_OUTPUT_SEAL.json',dict(outputs={s['name']:s['output_sha256']for s in outputs},sealed_before_grading=True))
 rows=[]
 for i in range(4):
  ans=read(G/'answers'/f'whole{i}.json');s=next(s for s in outputs if s['name']==f'whole{i}');hs=[json.loads(x)for x in(G/'outputs'/f'whole{i}.jsonl').read_text().splitlines()][:-1]
  truth=any(h['w']==ans['w']and h['text']==ans['source']['plaintext']for h in hs)
  assert truth or not s['exhaustive'],'FAILED_CONTROL true keyword lost'
  for h in hs:assert h['text']==ans['source']['plaintext']
  ns=[next(s for s in outputs if s['name']==f'whole{i}_null{j}')for j in range(2)]
  rows.append(dict(plant=i,book=ans['source']['book'],true_keyword_survives=truth,status=s['status'],legal_keywords=s['legal_keywords'],naming_classes=s['hits'],complete_namings=sum(math.factorial(h['unseen'])for h in hs),unseen_counts=sorted(set(h['unseen']for h in hs)),seconds=s['wall_seconds'],null_keys=[v['hits']for v in ns],null_status=[v['status']for v in ns]))
 good=sum(x['true_keyword_survives']and x['status']=='EXHAUSTIVE'for x in rows);nullkeys=sum(sum(x['null_keys'])for x in rows);allnull=all(z=='EMPTY'for x in rows for z in x['null_status'])
 label='W_LOOSE'if nullkeys else'W_TIGHT'if good>=3 and allnull else'W_SLOW'
 write(R/'WHOLE.json',dict(label=label,plants=rows,exhaustive_truth_plants=good,null_keys=nullkeys,geometry=dict(passages_per_plant=18,forks_per_plant=36),seconds=sum(s['wall_seconds']for s in outputs)))
 clock('stage2_whole_checkpoint',label=label,truth_plants=good,null_keys=nullkeys)
if __name__=='__main__':main()
