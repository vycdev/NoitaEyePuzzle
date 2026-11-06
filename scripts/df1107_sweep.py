"""Frozen whole-family legality sweep; never selects names or emits source text."""
from df1107_family import *
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
def pushed(p):
 rel=str(p.relative_to(ROOT));data=subprocess.check_output(['git','show','origin/main:'+rel],cwd=ROOT);assert hashlib.sha256(data).hexdigest()==sha(p),('FREEZE_NOT_PUSHED',rel)
def load_csv(p):
 with Path(p).open()as f:
  return [{k:(v if k=='arm'else int(v))for k,v in row.items()}for row in csv.DictReader(f)]
def opening_pairs(d):
 """All root-two-source pairs compatible with final domains and naming matching.

 This is a necessary-domain pair set, not a full physical leaf census.
 """
 m=d.model;g=d.packet[0][0];h=d.packet[0][1];i=d.trie[0,0];j=d.trie[0,1];out=[]
 for a in range(27):
  if not d.obs[i]['letters']&(1<<a):continue
  for b in range(27):
   if not d.obs[j]['letters']&(1<<b):continue
   x=m['bank'][a];allowed=False
   for c in ([a%2]if m['arm']=='P'else[0,1]):
    if not d.obs[i]['acts']&(1<<c):continue
    y=(m['bank'][b]+1)%83
    if c:y=m['q']if y==m['p']else m['p']if y==m['q']else y
    if(g==h)!=(x==y)or not d.names[g]&(1<<x)or not d.names[h]&(1<<y):continue
    ns=d.names[:];ns[g]=1<<x;ns[h]=1<<y
    if matching(ns,83,False)is not None:allowed=True;break
   if allowed:out.append([a,b])
 return out

def path_tables(k,length):
 # Independent literal right-action coordinates, unlike native rotating swaps.
 n=83;paths=[1<<s for s in range(n)];tables=[];actions=[]
 for c in[0,1]:
  u=[]
  for x in range(n):
   y=(x+1)%n
   if c:y=k if y==0 else 0 if y==k else y
   u.append(y)
  actions.append(u)
 for t in range(length):
  tables.append(paths);paths=[paths[actions[0][s]]|paths[actions[1][s]]for s in range(n)]
 return tables

def independent_A(rows,packet):
 tables={k:path_tables(k,max(map(len,packet)))for k in range(1,42)};byglyph=collections.defaultdict(list)
 for b,row in enumerate(packet):
  for t,g in enumerate(row):byglyph[g].append((b,t))
 count=0;cache={}
 for r in rows:
  if r['tier']not in[1,2]:continue
  key=(r['m'],r['s'],r['k'],r['tier'],r['g'],r['t1'],r['t2'])
  if key not in cache:
   bank=[(r['m']*a+r['s'])%83 for a in range(27)];tab=tables[r['k']]
   def possible(t):
    v=0
    for x in bank:v|=tab[t][x]
    return v
   if r['tier']==1:
    assert packet[r['b1']][r['t1']]==packet[r['b2']][r['t2']]==r['g'];x=possible(r['t1']);y=possible(r['t2']);assert not x&y
    assert[x.bit_count(),y.bit_count()]==[r['n1'],r['n2']]
   else:
    v=(1<<83)-1
    for _,t in byglyph[r['g']]:v&=possible(t)
    assert not v
   cache[key]=True
  count+=1
 return dict(certificates=count,unique_geometric_certificates=len(cache),method='Independent literal physical right-action origin tables; every retained pairdisjointness or emptyglyphintersection checked, with counts.')

def sweep(packet,tag,members_path):
 p=G/f'{tag}.txt';p.write_text(packet_text(packet));out=G/f'{tag}.csv';start=time.perf_counter()
 subprocess.run([str(G/'native'),str(p),str(members_path),str(out)],check=True)
 return load_csv(out),dict(seconds=time.perf_counter()-start,output=pin(out))

def prepare():
 freeze=read(R/'DECKFAMILY1107.json')
 write(R/'EYE_LEGALITY_FREEZE1107.json',dict(status='FROZEN_BEFORE_RAW_READ',family=pin(R/'DECKFAMILY1107.json'),crosschecks=pin(R/'PRE_EYE_CROSSCHECK1107.json'),sweep_implementation=pin(ROOT/'scripts/df1107_sweep.py'),strict_null_adapter=pin(ROOT/'scripts/df1107_family.py'),null_implementation=pin(ROOT/'scripts/m86_1084_nulls.py'),detector=pin(G/'independent.dylib'),null_seeds=freeze['Eye_null_seeds'],raw_source='data/derived/messages.json',raw_sha256='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08',packet_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',scope='933header removal; exact necessarylegality only; no naming selection or text output.',opening_pairs='Pairs whose firsttwoorigins agree with basefixedpoint source/name/action domains and admit sharedperfectmatching after assigningboth names; necessaryrelaxation, not fullleafcensus.',sample='500uniformdeaths perarm using reservedseed1107301000/1001; allOPEN independentlychecked; everytierAproof independentlyreplayed.'))
 checkpoint('pushed final Eye legality adapter freeze')
def main():
 clock('stage3_before');pushed(R/'DECKFAMILY1107.json');pushed(R/'EYE_LEGALITY_FREEZE1107.json');fr=read(R/'DECKFAMILY1107.json')
 for f in fr['implementation']+[fr['member_list']]:assert sha(ROOT/f['path'])==f['sha256']
 ef=read(R/'EYE_LEGALITY_FREEZE1107.json');assert sha(ROOT/ef['sweep_implementation']['path'])==ef['sweep_implementation']['sha256']
 assert not(G/'Eye.json').exists(),'NO_SECOND_FRESH_RAW_READ'
 raw=(ROOT/'data/derived/messages.json').read_bytes();rawhash=hashlib.sha256(raw).hexdigest();assert rawhash=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
 data=json.loads(raw)['messages'];keys=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];packet=[data[k]['values'][1:]for k in keys]
 write(G/'Eye.json',dict(ciphertext=packet));assert sha(G/'Eye.json')==ef['packet_sha256'];assert list(map(len,packet))==L
 assert all(lcp(packet[i],packet[j])==f for i,j,f in TREE);assert[a==b for a,b in zip(packet[0][:49],packet[1][:49])]==MASK
 init_null();nulls=[];seals=[]
 for i,seed in enumerate(ef['null_seeds']):
  null,cert=strict_null(packet,seed);nulls.append(null);write(G/f'Eye_null{i}.json',dict(ciphertext=null));write(G/f'Eye_null{i}_certificate.json',cert);seals.append(dict(i=i,seed=seed,changes=cert['changes'],input=pin(G/f'Eye_null{i}.json'),certificate=pin(G/f'Eye_null{i}_certificate.json')))
 write(R/'EYE_INPUT_SEAL1107.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),raw_reads=1,source_sha256=rawhash,parent=pin(G/'Eye.json'),nulls=seals,before_family_calls=True,freeze=pin(R/'EYE_LEGALITY_FREEZE1107.json')))
 clock('stage3_packets_sealed')
 rows,price=sweep(packet,'Eye',G/'members.txt');assert len(rows)==fr['arm_member_calls'];write(G/'Eye_rows.json',rows)
 counts={arm:collections.Counter(r['tier']for r in rows if r['arm']==arm)for arm in['P','U']};opens=[r for r in rows if r['tier']==0];print('EYE_COUNTS',counts,'OPENS',len(opens),flush=True)
 # Every open member receives all four strictnulls; no outcome-conditioned redraw.
 ids=sorted({r['id']for r in opens});members=allmembers();mp=G/'open_members.txt';mp.write_text(''.join(f'{idx} {members[idx][0]} {members[idx][1]} {members[idx][2]}\n'for idx in ids));null_results={};null_prices=[]
 if ids:
  for i,null in enumerate(nulls):
   rr,pp=sweep(null,f'Eye_null{i}',mp);null_results[i]={(r['id'],r['arm']):r for r in rr};null_prices.append(pp)
 rechecks=[];opening=[]
 for r in opens:
  mm=member(r['m'],r['s'],r['k'],r['arm']);d=Domains(mm,packet);z=d.solve();assert z['status']=='OPEN',(r,z)
  pairs=opening_pairs(d);nr=[]
  for i,null in enumerate(nulls):
   n=null_results[i][r['id'],r['arm']];ind=Domains(mm,null).solve();assert(n['tier']!=0)==(ind['status']=='EMPTY'),(r,i,n,ind)
   nr.append(dict(i=i,native=n,independent_status=ind['status']))
  powered=sum(n['native']['tier']!=0 for n in nr)>=3
  q=dict(member=r,independent=z,opening_pairs=pairs,opening_pair_count=len(pairs),nulls=nr,powered=powered)
  path=G/f"open_{r['id']}_{r['arm']}.json";write(path,q);opening.append(dict(id=r['id'],m=r['m'],s=r['s'],k=r['k'],arm=r['arm'],opening_pairs=len(pairs),powered=powered,null_deaths=sum(n['native']['tier']!=0 for n in nr),artifact=pin(path)))
 for arm in['P','U']:
  dead=[r for r in rows if r['arm']==arm and r['tier']!=0]
  chosen=random.Random(1107301000+int(arm=='U')).sample(dead,min(500,len(dead)))
  for r in chosen:
   mm=member(r['m'],r['s'],r['k'],arm);z=Domains(mm,packet).solve();assert z['status']=='EMPTY',(r,z)
   rechecks.append(dict(id=r['id'],arm=arm,tier=r['tier'],independent_status=z['status'],failure=z['failure']))
 proof=independent_A(rows,packet)
 atlas={}
 for arm in['P','U']:
  counter=collections.Counter((r['g'],r['b1'],r['t1'],r['b2'],r['t2'])for r in rows if r['arm']==arm and r['tier']==1)
  atlas[arm]=[dict(glyph=g,facts=[dict(body=NAMES[b],body_index=b,position=t),dict(body=NAMES[c],body_index=c,position=u)],members=count)for(g,b,t,c,u),count in counter.most_common()]
 write(G/'core_atlas.json',atlas);write(R/'CORE_ATLAS1107.json',dict(scope='Exclusive first-killing pair certificates in frozen body-major order; counts sum to tierA disjoint-pair deaths, not all possible overlapping pair incidences.',arms={arm:dict(top=atlas[arm][:20],distinct_pairs=len(atlas[arm]),pair_deaths=sum(x['members']for x in atlas[arm]),intersection_deaths=counts[arm].get(2,0),full_domain_deaths=counts[arm].get(3,0)+counts[arm].get(4,0))for arm in['P','U']},artifact=pin(G/'core_atlas.json')))
 write(R/'SWEEP1107.json',dict(status='FULL_FAMILY_EXACT_NECESSARY_LEGALITY_SWEEP',members_per_arm=fr['selected_members'],calls=len(rows),arms={arm:dict(tierA_deaths=counts[arm].get(1,0)+counts[arm].get(2,0),tierA_pair_deaths=counts[arm].get(1,0),tierA_intersection_deaths=counts[arm].get(2,0),tierB_deaths=counts[arm].get(3,0)+counts[arm].get(4,0),Eye_open=counts[arm].get(0,0),powered=sum(r['arm']==arm and r['powered']for r in opening))for arm in['P','U']},open_members=opening,native_price=price,null_prices=null_prices,output=pin(G/'Eye_rows.json'),all_tierA_independent_replay=proof,independent_death_sample=rechecks,independent_OPEN_rechecks=len(opening),raw_reads=1,no_text_output=True,null_interpretation='Nulls dying alike is legality shared with the strict1084null law, not evidence for a cipher or a significance claim. OPEN is a necessary relaxation, not an exact physical witness.'))
 clock('stage3_complete',counts={arm:dict(c)for arm,c in counts.items()},open_members=len(opening));checkpoint('stage 3 complete Eye family legality sweep and core atlas')
if __name__=='__main__':
 if '--prepare'in sys.argv:prepare()
 else:main()
