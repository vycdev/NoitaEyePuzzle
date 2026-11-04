"""Same-seed input/table replay only; no puzzle solver or new power sample."""
from cr1033_common import *
from cr1033_models import pull
from cr1033_physical import physical
from cr1033_nulls import null
import argparse
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',required=True);args=ap.parse_args();dest=(ROOT/args.output).resolve();assert dest.is_relative_to(G)and not dest.exists();dest.mkdir(parents=True)
 t=time.monotonic();calls=[json.loads(s)for s in(G/'CALLS1033.jsonl').read_text().splitlines()]
 f=read(R/'CENSUS_PROTOCOL1033.json');menu=read(f['menu']['path']);entries=[e for e in menu['real']if e['eligible']]+menu['D1']
 cribs=[[[ALPH.index(c)for c in s]for s in e['prefixes']]for e in entries]
 parent=read(G/'EYE_INPUT1033.json')['ciphertext'];source=read(OG/'answers/control_PRETURN_0.json')['text'];synthetic_parent=read(OG/'inputs/pilot_PRETURN_0_plant.json')['ct']
 nulls=[];constructions=0
 for j in range(1534):
  child,cert=null(parent,1033900000+4*j);assert all(cert['checks'].values());nulls.append(child);constructions+=1
 price=[]
 for j in range(20):
  child,cert=null(synthetic_parent,1033000000+j);price.append(packet(child,cribs[j]));constructions+=1
 allparent=[packet(parent,cr)for cr in cribs];allnull=[packet(child,cr)for child,cr in zip(nulls,cribs)];packets={};answers={};tiny={}
 faults=read(R/'CONTROLS1033.json')['faults']
 for mi,model in enumerate(RULES):
  tiny[model]=[];full=[];verify=[]
  for i in range(12):
   rng=random.Random(1033100000+100*mi+i);w=[rng.randrange(3),rng.randrange(3),0,0];q=list(range(7));rng.shuffle(q);text=[[rng.randrange(3)for _ in range(6+j)]for j in range(3)];ct=physical(model,7,3,w,q,text=text)[1]
   if i%4==3:ct[-1][-1]=(ct[-1][-1]+1)%7
   tiny[model].append(packet(ct,text,3,7))
  for i in range(4):
   rng=random.Random(1033110000+100*mi+i);w=[rng.randrange(27),rng.randrange(27),0,0];q=list(range(83));rng.shuffle(q);ct=physical(model,83,27,w,q,text=source)[1]
   answers[f'truth_{model}_{i}.json']=dict(text=source,w=w,q=q,ct=ct)
   full.append(packet(ct,[b[:s]for b,s in zip(source,SHAPE)]));verify.append(packet(ct,source,q=q,word=w))
  for prefix in['tiny_','brute_']:packets[prefix+model]=tiny[model]
  for prefix in['full_','full_ind_']:packets[prefix+model]=full
  for prefix in['recount_witness_','recount_witness_ind_']:packets[prefix+model]=verify
  packets['price_'+model]=price;packets['census_'+model+'_eye']=allparent;packets['census_'+model+'_null']=allnull
  for fault in faults:
   if fault['model']!=model:continue
   mut=fault['fault'];packets['fault_brute_'+model+'_'+mut]=tiny[model];packets['fault_'+model+'_'+mut]=[tiny[model][fault['case']]]
  records=[json.loads(s)for s in(R/f'CENSUS_{model}1033.jsonl').read_text().splitlines()];rng=random.Random(1033920000+mi);selected=[]
  for kind in['eye','null']:
   rows=[r for r in records if r['kind']==kind];dead=[r for r in rows if r['status']=='COMPLETE'and not r['surviving_keyword_count']];selected+=rng.sample(dead,min(50,len(dead)));selected +=[r for r in rows if r['status']=='COMPLETE'and r['surviving_keyword_count']]
  packets['independent_'+model]=[(allparent if r['kind']=='eye'else allnull)[r['entry']]for r in selected]
 for job in read(OLD/'PILOT_INPUT_SEAL1032.json')['jobs']:
  if job['kind']!='plant':continue
  p=read(job['path']);pp=packet(p['ct'],p['cr'],job['A'])
  for prefix in['exposed_','exposed_ind_','A4_']:packets[prefix+job['name']]=[pp]
 checks=[]
 for call in calls:
  name=call['name'];assert name in packets,name;path=dest/(name+'.in');path.write_text(''.join(encode(p)for p in packets[name]));assert sha(path)==call['input']['sha256'],('INPUT_REPLAY_DIFFERENCE',name);checks.append(dict(name=name,sha256=sha(path)))
 for name,ans in answers.items():
  path=dest/name;write(path,ans);assert sha(path)==sha(G/'answers'/name)
 tables=[]
 for tp in sorted((G/'tables').glob('*.actions')):
  match=re.fullmatch(r'(.+)_N(\d+)_A(\d+)_(normal|inverse_pull|identity_zero|swapped_letters)\.actions',tp.name);assert match;model,n,a,mut=match.groups();n,a=int(n),int(a);data=bytearray()
  for x,k,z in itertools.product(range(a),repeat=3):
   row=list(pull(model,n,a,x,k,z))
   if mut=='inverse_pull':row=[row.index(i)for i in range(n)]
   if mut=='identity_zero'and(z+k)%a==0:row=list(range(n))
   if mut=='swapped_letters':row=list(pull(model,n,a,x,k,(z+1)%a))
   data.extend(row)
  path=dest/tp.name;path.write_bytes(data);assert sha(path)==sha(tp);tables.append(dict(name=tp.name,sha256=sha(path)))
 receipt=dict(status='PASS',output=str(dest),input_packet_files=len(checks),inputs=checks,answer_files=len(answers),tables=tables,null_constructions=constructions,new_decode_calls=0,new_power_cases=0,wall_seconds=time.monotonic()-t,scope='Same frozen seeds and same source/key cases. Reproduces exact solver input bytes, all20 supplied-key answers and all action tables; no solver rerun or extra statistical power.')
 write(R/'REGENERATION1033.json',receipt);print(json.dumps({k:v for k,v in receipt.items()if k not in['inputs','tables']}),flush=True)
if __name__=='__main__':main()
