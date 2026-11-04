"""Freeze new tolerant natural menus, or the expressly authorized old-menu fallback."""
from tt1015_native import *

def freeze_eye():
 f=read(ROOT/'results/tolerant_gate98_1011_20261104/EYE_RUN1011.json')
 f.update(menu_sha256=sha(R/'MENU1015.json'),menu_path=str((R/'MENU1015.json').relative_to(ROOT)),eye_arm_budget_seconds=2400,eye_budget='40machine minutes/alphabet including nulls; refuse a new call without60seconds remaining; stop research at180conservatively charged machine minutes',eye_null_seeds='1015900000+4j+i;j0A27,j1A30;i0..3',eye_null_entries='100seeded real entries/parent across the frozen alphabet menu;1015910000+100j+i',eye_input='Reuse only the sealed1011/933packet; no new published-value read',gate_rule='A fresh1015contiguous-source gate must pass for each new-menu alphabet; fallback alone reuses1011',scripts={str(p.relative_to(ROOT)):sha(p)for p in [ROOT/'scripts/tt1015_common.py',ROOT/'scripts/tt1015_search.py',ROOT/'scripts/tt1015_eye.py']})
 menu=read(R/'MENU1015.json');f.update(menus=menu['arms'],menu_counts={a['id']:{k:a[k]for k in ['A','real','D1','D2']}for a in menu['arms']},menu_order='Frozen MENU1015 arm order; real thenD1thenD2 within each arm',cells=[dict(A=a['A'],e=1,shape=188)for a in menu['arms']],seeds=dict(eye_nulls=f['eye_null_seeds'],eye_null_entries=f['eye_null_entries']),eye_deadline_seconds=10800,task_budget='One serial worker;200conservatively charged machine minutes with20reserved for closeout;four-hour awake limit',eye_rule='Only admitted1015arms; first four certified904/759parents per alphabet,100seededreal entries each, all exhaustive EMPTY; exact unrun/capped ranks in unsubmitted draft')
 write(R/'EYE_RUN1015.json',f)

def d1(real,A,extra=()):
 out=[];seen={tuple(e['prefixes'])for e in list(real)+list(extra)}
 for i,e in enumerate(real):
  seed=1015400000+10000*A+i
  while True:
   letters=list(ABC[A].strip());random.Random(seed).shuffle(letters);tr=dict(zip(ABC[A].strip(),letters));tr[' ']=' '
   strings=[''.join(tr[c]for c in s)for s in e['prefixes']]
   if tuple(strings)not in seen:break
   seed+=1
  seen.add(tuple(strings));out.append(dict(id='D1:'+e['id'],kind='D1',parent=e['id'],seed=seed,prefixes=strings,source='D1:'+e['source']))
 return out

def fallback(reason):
 clock('stage4_fallback_freeze_before',reason=reason);arms=[]
 old=ROOT/'results/finnish_natural_1004_20261104';spec=read(old/'MENU1004.json')
 for tag in ['KAL_FI_R2_A30','KAL_FI_R2_A27','KANTELETAR_R2_A30']:
  a=next(x for x in spec['arms']if x['arm']==tag);p=LANE3/'results/finnish_natural_1004_20261104/generated'/f'menu_{tag}.json';assert sha(p)==a['menu_sha256'];m=read(p)
  own=G/f'MENU_FALLBACK_{tag}.json';write(own,m)
  arms.append(dict(id=tag,A=a['A'],path=str(own.relative_to(ROOT)),sha256=sha(own),real=len(m['real']),D1=len(m.get('D1',[])),D2=len(m.get('D2',[])),construction='1011 natural-menu-conditioned book blocks',gate='GATE1011',admitted=True,source_menu_path=str(p),source_menu_sha256=sha(p),order='frozen1004real then D1 then D2; rank1start'))
 write(R/'MENU1015.json',dict(mode='FALLBACK_1004_NEW1413',reason=reason,arms=arms,model='M61_A4',shape=SHAPE,e=1,orthography='byte-identical1011',cap_seconds=60,binary_sha256=sha(G/'engine'),frozen_before_any_new_gate_plant=True,role_rule='historical1004source roles; KAL_FI/KANTELETAR real, KAL_EN D2; D1 relabels are artificial',unsubmitted_job='new1413'))
 write(R/'GATE_ADMISSION1015.json',dict(mode='REUSE1011',authorized=[a['id']for a in arms],reason='same consumer/settings/alphabet/shape/e/cap and exact natural-menu-conditioned book-block construction',gate_result_sha256=sha(ROOT/'results/tolerant_gate98_1011_20261104/GATE_RESULT1011.json'),new_gate_plants=0))
 freeze_eye()
 clock('stage4_fallback_freeze_checkpoint',arms=len(arms))

def menu():
 clock('stage3_menu_before');census=read(R/'CENSUS1015.json');roles=read(R/'ROLES1015.json')['roles'];arms=[]
 complete=[x for x in census['cells']if x['e1']['status']=='COMPLETE']
 witnesses=read(R/'POSITIVE_WITNESSES1015.json')['cells']if(R/'POSITIVE_WITNESSES1015.json').exists()else[]
 if not any(x.get('new_distinct_cribs',0)for x in complete)and not any(x['new_distinct_lower_bound']for x in witnesses):return fallback('No new distinct crib in the completed tolerant census or certified positive subsets')
 for A in [27,30]:
  pool=[];decpool=[]
  for c in complete:
   if c['A']!=A or not c.get('retained_entries'):continue
   assert sha(ROOT/c['entries_path'])==c['entries_sha256'];es=read(ROOT/c['entries_path'])
   for x in es:
    x['new_raw_crib']=not exact(x['prefixes']);x['newly_compatible_cell']=c['newly_compatible']
    (pool if roles[c['source']]=='real'else decpool).append(x)
  oldcells={x['cell']:x for x in census['cells']}
  for c in witnesses:
   if c['A']!=A or not c['compatible_proven']:continue
   assert sha(ROOT/c['entries_path'])==c['entries_sha256']
   for x in read(ROOT/c['entries_path']):
    x['new_raw_crib']=not exact(x['prefixes']);x['newly_compatible_cell']=oldcells[x['cell']]['e0']['counts']['total']==0
    (pool if roles[c['source']]=='real'else decpool).append(x)
  def order(x):return ('ABC'.index(x['tier']),0 if x.get('newly_compatible_cell')else 1,x['cell'],tuple(x['lines']))
  pool.sort(key=order);real=[];seen=set();per=collections.Counter()
  # New raw cribs are the declared new-menu objective. Old exact cribs are
  # retained only after all newly admitted raw candidates in the tier.
  pool.sort(key=lambda x:('ABC'.index(x['tier']),not x['new_raw_crib'],0 if x.get('newly_compatible_cell')else 1,x['cell'],tuple(x['lines'])))
  # Seeded round robin inside each declared tier retains source diversity.
  for tier in ['A','B','C']:
   groups=collections.defaultdict(list)
   for x in pool:
    if x['tier']==tier:groups[x['cell']].append(x)
   orderkeys=sorted(groups,key=lambda k:digest([1015400000,A,tier,k]))
   cursors=collections.Counter()
   while len(real)<2000 and any(cursors[k]<len(groups[k])for k in orderkeys):
    for k in orderkeys:
     if cursors[k]>=len(groups[k]):continue
     x=groups[k][cursors[k]];cursors[k]+=1;key=(x['source'],x['representation']);sig=tuple(x['prefixes'])
     if sig in seen or per[key]>=1000:continue
     real.append(x);seen.add(sig);per[key]+=1
     if len(real)>=2000:break
   if len(real)>=2000:break
  if not real:continue
  ds=[];decpool.sort(key=order)
  for x in decpool:
   sig=tuple(x['prefixes'])
   if sig in seen:continue
   ds.append(dict(x,kind='D2'));seen.add(sig)
   if len(ds)>=math.ceil(len(real)/10):break
  ex=exact_module();cls,_=layout(A)
  for x in real:
   assert exact(x['corrected'])and all(sum(cls[a]!=cls[b]for a,b in zip(s,t))<=1 for s,t in zip(x['prefixes'],x['corrected']))
   assert ex.hash_count([dict(line=i+1,runo=1,text=s)for i,s in enumerate(x['corrected'])])>0
  m=dict(real=real,D1=d1(real,A,ds),D2=ds);p=G/f'MENU_A{A}.json';write(p,m)
  arms.append(dict(id=f'TT_A{A}',A=A,path=str(p.relative_to(ROOT)),sha256=sha(p),real=len(real),D1=len(m['D1']),D2=len(ds),required_D2=math.ceil(len(real)/10),tiers=dict(collections.Counter(x['tier']for x in real)),new_raw=sum(x['new_raw_crib']for x in real),construction='one-passage natural windows'if any(x['tier']in'AB'for x in real)else'natural-window tolerant copied blocks',gate='GATE1015_REQUIRED',admitted=False,counts_scope='completed cells only'if not census['complete']else'all98cells'))
 write(R/'MENU1015.json',dict(mode='NEW_TOLERANT_WINDOWS',arms=arms,roles_sha256=sha(R/'ROLES1015.json'),census_sha256=sha(R/'CENSUS1015.json'),positive_subset_sha256=sha(R/'POSITIVE_WITNESSES1015.json')if witnesses else None,model='M61_A4',shape=SHAPE,e=1,cap_seconds=60,binary_sha256=sha(G/'engine'),frozen_before_any_new_gate_plant=True,menu_order='A thenB thennewC fromnewly compatiblecells thenrest; source-cell seeded round robin within tier, positions within cell; positive subsets are not complete counts',real_cap_per_alphabet=2000,cap_per_source_representation=1000,seed=1015400000))
 freeze_eye()
 clock('stage3_menu_checkpoint',arms=[{k:v for k,v in a.items()if k not in ['path']}for a in arms])
if __name__=='__main__':
 if '--fallback'in sys.argv:fallback(sys.argv[-1])
 else:menu()
