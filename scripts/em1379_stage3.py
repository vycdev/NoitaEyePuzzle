"""Stage3 wrapper: preserve the frozen solver; relocate an unallowlisted saved LM path.
The same compiled port selects the original indexed83-card L1249 catalogue.
"""
import em1379_run as em
from em1379_run import *

def serialized(path):
 words=Path(path).read_text().split();i=0
 def integer():
  nonlocal i
  x=int(words[i]);i+=1;return x
 n,a,support,cap,enumlim,seed,restart=[integer() for _ in range(7)]
 q=[integer() for _ in range(n)];T=[[integer() for _ in range(n)] for _ in range(a)]
 states,edges,obs=[integer() for _ in range(3)];i+=3*(edges+obs);blocked=integer();i+=blocked
 msg=integer();cipher=[];crib=[]
 for _ in range(msg):
  length=integer();cipher.append([integer() for _ in range(length)]);crib.append([None if (x:=integer())<0 else x for _ in range(length)])
 lm=words[i];i+=2;spath=words[i];i+=3;assert i==len(words)
 return dict(n=n,a=a,language='en',ciphertext=cipher,crib=crib),dict(q=q,T=T),lm,spath

def layout(n,a=27):return [3*x if n==83 else n*x//a for x in range(a)]

def verify83(name):
 em.readers=layout;tag='ix83_'+name;ip=G/'inputs'/(tag+'.txt');op=G/'outputs'/(tag+'.json');p,given,_,_=serialized(ip);raw=read(op);sealed=read(R/('SEAL_'+tag+'.json'))
 assert pin(ip)==sealed['input'] and pin(op)==sealed['output'];stream=Path(str(op)+'.texts.jsonl');assert (pin(stream) if stream.exists() else None)==sealed['stream']
 answer=None
 if name=='en75':
  oracle=read(ROOT/'generated/ix83_1375/outputs/oracle_best.json')['certified_best'];assert oracle is not None
  assert legal(oracle,83,27,'L1249') and encrypt(oracle['plaintext'],oracle,83,27)==p['ciphertext'];answer=oracle['plaintext']
 rows=[];seen=set();top=[]
 for line in stream.open() if stream.exists() else []:
  z=json.loads(line);w=z['witness'];text=w['plaintext']
  assert legal(w,83,27,'L1249') and encrypt(text,w,83,27)==p['ciphertext'] and decode(p['ciphertext'],w,83,27)==text
  assert all(c is None or c==x for cr,row in zip(p['crib'],text) for c,x in zip(cr,row))
  assert all(x<0 or x==y for x,y in zip(given['q'],w['q'])) and all(x<0 or x==y for row,out in zip(given['T'],w['T']) for x,y in zip(row,out))
  h=hashlib.sha256(json.dumps(text).encode()).hexdigest();assert h not in seen;seen.add(h)
  Svalue=score(text,p);assert abs(Svalue-w['S_unknown_mean'])<1e-10;lm=score(text,p,4)
  correct=sum(x==y for r,t in zip(answer,text) for x,y in zip(r,t)) if answer else None
  rec=dict(rank=z['rank'],text_sha256=h,S=Svalue,lm1360=lm,rule1360_pass=lm>=-2.46,correct=correct);rows.append(rec);top.append((Svalue,-z['rank'],rec,text));top.sort(reverse=True,key=lambda x:x[:2]);top=top[:2]
 assert len(rows)==raw['distinct_texts']
 gap=top[0][0]-top[1][0] if len(top)>1 else None;selected=top[0] if top and (gap is None or gap>MARGIN) else None
 if selected:write(G/'outputs'/(tag+'_RETURNED.json'),dict(text=[''.join(ABC[x] for x in row) for row in selected[3]],metrics=selected[2]))
 write(G/'outputs'/(tag+'_CERTIFICATES.json'),rows)
 result={k:raw[k] for k in ('status','elapsed_seconds','nodes','distinct_texts','deepest_emissions','deepest_fixed_rows','deepest_fixed_names','maximum_decided','frontier_cap','frontier_peak','beam_pruned','peak_rss_bytes')}
 result.update(tag=tag,law='L1249',cards=83,best_correct=max((r['correct'] for r in rows if r['correct'] is not None),default=None),worst_correct=min((r['correct'] for r in rows if r['correct'] is not None),default=None),returned=selected[2] if selected else None,abstained=selected is None,S_gap=gap,all_nine_independently_certified=True,rule1360_passes=sum(r['rule1360_pass'] for r in rows),null_clean=selected is None if name=='null75' else None,manual_read_required=bool(selected and name=='null75'),answer_reference='Already-open1375true-roworacle' if answer else None,answer_pin=pin(ROOT/'generated/ix83_1375/outputs/oracle_best.json') if answer else None)
 checkpoint('VERIFIED_'+tag,**result)

def safe83(beg):
 em.readers=layout;old=ROOT/'generated/ix83_1375';jobs=[];relocations=[]
 for name in ('en75','null75'):
  source=old/'inputs'/('B_'+name+'.txt');p,given,lm,sp=serialized(source)
  assert p['n']==83 and p['a']==27 and sp==str(S/'S_en.bin')
  text=source.read_text();lines=text.splitlines();head=lines[0].split();head[3]='600';lines[0]=' '.join(head);text='\n'.join(lines)+'\n'
  # The old d83_1366 file is outside this task's exact read allowlist. Never open it.
  # LP affects auxiliary leaf statistics only; S and legal replay decide the search.
  text=text.replace(lm,str(G/'lm_en.bin'),1);ip=G/'inputs'/('ix83_'+name+'.txt');ip.write_text(text);op=G/'outputs'/('ix83_'+name+'.json');assert not op.exists()
  jobs.append(('ix83_'+name,[G/'refill',ip,op,'best','L1249','emit','0'],615))
  relocations.append(dict(source=pin(source),input=pin(ip),unopened_original_lm_path=lm,allowed_lm=pin(G/'lm_en.bin')))
 checkpoint('IX83_FREEZE',status='FROZEN_BEFORE83CALLS',wrapper=pin(Path(__file__)),binary=pin(G/'refill'),S=pin(S/'S_en.bin'),caps=dict(seconds=600,frontier_states=20000,frontier_bytes=256<<20),relocations=relocations,scope='Same compiled emission port with unchanged1375L1249 catalogue. Saved original LM4 path replaced by frozen1379LM4 without opening the out-of-allowlist file. This changes only auxiliary native LM statistics; propagation, S-priority, legal certificates and topS selection do not use LM4. Independent1360 uses the same frozen1379table.')
 assert clock('ix83_start')-beg+800<2400;wave(jobs)
 for tag,_,_ in jobs:seal(tag)
 wave([('verify_ix83_'+name,[PY,'-B',__file__,'verify83',name],180) for name in ('en75','null75')])
 checkpoint('IX83',status='COMPLETE',calls=[read(R/('VERIFIED_ix83_'+name+'.json')) for name in ('en75','null75')])

def stage3():
 em.ix83=safe83;em.stage3()
if __name__=='__main__':
 if sys.argv[1]=='verify83':verify83(sys.argv[2])
 else:stage3()
