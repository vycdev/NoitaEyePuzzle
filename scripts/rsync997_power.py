from rsync997_common import *
from rsync997_laws import root_law,copy_law,burst_report
from rsync997_nulls import null904
from rsync997_nullcert import certificate

def setup():
 import shutil
 for suffix in ['source.py','models.py']:
  s=(ROOT/('scripts/m71_996_'+suffix)).read_text().replace('from m71_996_common import *','from rsync997_common import *')
  (ROOT/('scripts/rsync997_legacy_'+suffix)).write_text(s)
 for alpha,bid in [('A27',4980),('A27',2917),('A30',11940),('A30',13593)]:
  src=ROOT/f'results/marathon71_996_20261104/generated/books/{alpha}_{bid}.txt';shutil.copyfile(src,G/'books'/src.name)

def source(alpha,bid,seed):
 from rsync997_legacy_source import packet
 errors=[]
 for attempt in range(32):
  try:
   z=packet(alpha,bid,seed+1000*attempt);z.update(requested_seed=seed,construction_attempt=attempt,source_only_failures=errors);return z
  except AssertionError as e:errors.append(str(e))
 raise RuntimeError(('SOURCE_CONDITIONING_EMPTY',alpha,bid,seed))

def clocked(pt,key,progressive=True):
 m,b=key;out=[]
 for row in pt:
  hist=[0]*3;body=[]
  for t,a in enumerate(row):
   v=(a+sum((j+2)*(x+1)**2 for j,x in enumerate(hist)))%83
   body.append((m*v+b+(t if progressive else 0))%83);hist=hist[1:]+[a]
  out.append(body)
 return out

def leading(pt,seed):
 rng=random.Random(seed);S=list(range(83));rng.shuffle(S);D=list(range(83));rng.shuffle(D);actions=[]
 for a in range(30):
  x,y=rng.sample(range(83),2);actions.append((x,y)if rng.random()<.5 else(None,None))
 out=[]
 for row in pt:
  deck=D[:];body=[]
  for a in row:
   body.append(deck[a]);deck=[deck[x]for x in S];x,y=actions[a]
   if x is not None:deck[x],deck[y]=deck[y],deck[x]
  out.append(body)
 return out

def main():
 setup()
 from rsync997_legacy_models import encode
 rows=[];nullrows=[];retained=dict(FC_progressive=0,SY_unclocked=0,burst=0);counter=[]
 for k in range(4):
  # Shift-register synchronization checked on every binary state and word.
  states=list(itertools.product(range(2),repeat=k))
  for word in states:
   ends=[]
   for s in states:
    for a in word:s=(*s[1:],a)if k else()
    ends.append(s)
   assert len(set(ends))==1
  # Last-k state is present, while output ignores it: a valid one-tick burst.
  a=[4]*20;b=a[:];b[8]=5;assert[a[i]!=b[i]for i in range(20)]==[i==8 for i in range(20)]
  counter.append(dict(k=k,one_tick_counterexample=True,all_binary_states_and_words=len(states)**2))
 # Newest-letter injective c_t=p_t+p_(t-1), different states can agree forever.
 p=[10]*12;q=[10]*12;q[3]=11
 for t in range(4,12):q[t]=20-q[t-1]
 c=lambda x:[a+(x[t-1]if t else 0)for t,a in enumerate(x)]
 assert c(p)[4:]==c(q)[4:]and p[4:]!=q[4:]
 for i in range(64):
  alpha='A27'if i%2==0 else'A30';bid=4980 if alpha=='A27'else 11940;src=source(alpha,bid,997010000+i);pt=src['plaintext'];pairs=src['pairs'];key=(1+i%82,i%83)
  fc=clocked(pt,key,True);sy=clocked(pt,key,False)
  f=root_law(fc,pairs);s=copy_law(sy,pairs);assert f['label']!='LAW_FAILS'and s['label']=='LAW_HOLDS'
  retained['FC_progressive']+=f['label']=='LAW_HOLDS';retained['SY_unclocked']+=1
  j=([0,1,7,8][(i//2)%4] if alpha=='A27' else [3,4,9][(i//2)%3]);old=encode(j,random.Random(997020000+i).randrange(82*83*83),pt);lead=leading(pt,997040000+i)
  for cohort,ct in [('FC_progressive',fc),('SY_unclocked',sy),('996_arithmetic',old),('leading_generic',lead)]:
   z=dict(cohort=cohort,index=i,seed=997010000+i,burst=burst_report(ct)['label'],clockless_copy=copy_law(ct,pairs)['label'],progressive_copy=root_law(ct,pairs)['label'])
   rows.append(z);retained['burst']+=z['burst']=='LAW_HOLDS'
  if i<16:
   null,prod=null904(old,997030000+i,extra_pairs=pairs)
   if null is None:nullrows.append(dict(index=i,label='NULL_BUILD_BLOCKED',production=prod));continue
   cert=certificate(old,null,prod['permutation'],extra_pairs=pairs)
   nullrows.append(dict(index=i,label=cert['label'],checks=cert['checks'],changed=cert['changed_positions'],burst=burst_report(null)['label'],clockless_copy=copy_law(null,pairs)['label'],progressive_copy=root_law(null,pairs)['label'],parent_sha256=digest(old),null_sha256=digest(null)))
  if i%8==7:clock('law_power_checkpoint',plants=(i+1)*4)
 sums={}
 for cohort in ['FC_progressive','SY_unclocked','996_arithmetic','leading_generic']:
  rr=[z for z in rows if z['cohort']==cohort];sums[cohort]={n:dict(collections.Counter(z[n]for z in rr))for n in ['burst','clockless_copy','progressive_copy']}
 sums['block_nulls']={n:dict(collections.Counter(z.get(n,'NOT_CERTIFIED')for z in nullrows))for n in ['burst','clockless_copy','progressive_copy']}
 assert retained['FC_progressive']==64 and retained['SY_unclocked']==64 and retained['burst']==256
 write(R/'POWER997.json',dict(summary=sums,rows=rows,nulls=nullrows,truth_retention=retained,counterexamples=counter,newest_injective_reagreement_counterexample=dict(p=p,q=q,cipher_p=c(p),cipher_q=c(q)),label='BURST_LAWS_POWERLESS',scope='Conditional copy theorem truth retention is not claimed on controls outside its copied-source/model premises.'))
 print(canon(sums))
if __name__=='__main__':stage('stage1_power',main)
