print('764_STUDY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib,subprocess
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from laws764 import *
def keys(stage,n,base):
 folder=G/stage;folder.mkdir(exist_ok=True);job=folder/'key_jobs.json';out=folder/'keys.jsonl';job.write_text(canon([dict(trial=base+i,index=i,A=len(S.book_for(i)['alphabet']))for i in range(n)]))
 if not out.exists():
  js='console.log("764_NODE_MARKER");const st=process.cpuUsage();process.argv='+canon(['node',str(ROOT/'results/map_corner_redteam_20261031/keys759.cjs'),str(job),str(out),str(folder/'key_pins.json')])+';require(process.argv[1]);console.log("764_NODE_CPU",process.cpuUsage(st));'
  from child764 import node_child
  node_child(ROOT/'results/map_corner_redteam_20261031/keys759.cjs',[job,out,folder/'key_pins.json'],'keys_'+stage)
 return {q['trial']:q for q in stream(out)}
def packet(s,k,arm,stage):
 ct=[codec(k,b)for b in s['pt']]
 for a,b in zip(s['pt'],ct):assert codec(k,b,True)==a
 q=dict(trial=s['trial'],index=s['index'],id=arm,machine=arm,w=2,stage=stage,control=False,language=s['language'],book=s['book'],pt=s['pt'],S=ct,key=k,key_hash=digest(k),source_hash=s['source_hash'])
 q['packet_hash']=digest([q['trial'],arm,stage,q['key_hash'],q['source_hash'],ct]);return q
def measure(q):
 z=R.score(q['S']);surface=V.surface(q['S'],hits(q['S']));gap=[sum(body[t]==body[t+d]for body in q['S']for t in range(len(body)-d))for d in range(2,13)];total=sum(gap);z.update(Omega=sum(gap[1::2])/total if total else None,gap_counts=gap,b=surface['b'],within=surface['within'],composite=V.score_row(surface,load(ROOT/'results/cross_body_surface_20261031/MODEL.json')),mask_exact=all((q['S'][0][t]==q['S'][1][t])==(t<24 or 28<=t<32 or 36<=t<49)for t in range(49)));z.update(surface=surface,**surfmetrics(surface));z.update({k:q[k]for k in ('trial','index','id','stage','control','language','book','packet_hash','source_hash','w')})
 if q['control']:z['parent_hash']=q['parent_hash']
 z['role_seal']=digest([z['trial'],z['id'],z['stage'],z['packet_hash']]);return z

def legality():
 t=time.monotonic();clock('stage3_legality_before');native();rng=np.random.default_rng(764020000);receipts=[];char=0
 # Native audits precede every prime-size check.
 for law in BUILT:
  for A in (27,30):
   base=dict(read=list(range(A)),deck=rng.permutation(83).tolist());k=make_key(law,base,764020000+A,A=A)
   assert sorted(k['S'])==list(range(83));assert all(sorted(p)==list(range(83))for p in k['Ps']);assert not(set(k['X'])&{k['S'][p]for p in k['X']})
   for n in L:
    pt=rng.integers(A,size=n).tolist();ct=codec(k,pt);assert all(a!=b for a,b in zip(ct,ct[1:]));assert codec(k,ct,True)==pt;char+=independent(k,pt,ct)
   receipts.append(dict(law=law,N=83,A=A,action_orbit=action_orbit(k),key_sha256=digest(k),bodies=9))
 native_done=datetime.datetime.now(datetime.timezone.utc).isoformat();prime=[]
 for N in (11,17,23):
  for law in BUILT:
   k=make_key(law,dict(read=[0,1,2],deck=[]),764020000+N,N=N,A=3);count=0
   for word in itertools.product(range(3),repeat=6):
    pt=list(word);ct=codec(k,pt);assert all(a!=b for a,b in zip(ct,ct[1:]));assert codec(k,ct,True)==pt;char+=independent(k,pt,ct);count+=1
   prime.append(dict(N=N,law=law,words=count))
 save('LEGALITY.json',dict(status='PASS',native=receipts,native_done_before_prime=native_done,prime=prime,physical_characters=char,proof='CATALOG and source; full-size permutation/bank separation verified. Prime sizes11,17,23 are binding finite controls, not extrapolated proof.',dipole_context_correction='Dipole action settles after4 common letters (reader3 plus previous committed action). Catalogue clarified before first menu source.'))
 cat=load(P/'CATALOG.json')
 for q in cat['laws']:
  if 'DIPOLE' in q['id']or q['id']=='CANCEL_QUEUE_ENDPOINT3':q['covariance']=q['covariance'].replace('After3 common letters','After4 common letters').replace('after3','after4');q['predicted_closure']+=' Dipole settling4.'
 save('CATALOG.json',cat);checkpoint('stage3_legality',t,status='PASS',native_cases=6,prime_words=sum(x['words']for x in prime))

def runstage(stage,n,base,arms,null_n=0):
 t=time.monotonic();clock(stage+'_before');native();folder=G/stage;folder.mkdir(exist_ok=True);ks=keys(stage,n,base);counts=collections.Counter();times=collections.Counter()
 with (folder/'packets.jsonl').open('x')as packets,(folder/'rows.jsonl').open('x')as rows,(folder/'sources.jsonl').open('x')as sources:
  for i in range(n):
   begin=time.monotonic();trial=base+i;s=S.generate(trial,i,2);times['source']+=time.monotonic()-begin;sources.write(canon(s)+'\n');key=ks[trial]
   for arm in arms:
    begin=time.monotonic();k=key['keys'][arm]if arm in ('K0','R_6_3')else make_key(arm,key['keys']['K0'],trial,A=s['A']);q=packet(s,k,arm,stage);times['encode']+=time.monotonic()-begin
    begin=time.monotonic();r=measure(q);times['measure']+=time.monotonic()-begin;packets.write(canon(q)+'\n');rows.write(canon(r)+'\n');counts[arm]+=1
    if i<null_n and arm not in ('K0','R_6_3'):
     begin=time.monotonic();q0=W.null_packet(q);r0=measure(q0);times['null']+=time.monotonic()-begin;packets.write(canon(q0)+'\n');rows.write(canon(r0)+'\n');counts[q0['id']]+=1
   if (i+1)%32==0:print(canon(dict(stage=stage,blocks=i+1,seconds=time.monotonic()-t)),flush=True)
 clock(stage+'_after');save(stage.upper()+'_TIMING.json',dict(n=n,counts=dict(counts),seconds=time.monotonic()-t,component_seconds=dict(times),per_source_seconds=(time.monotonic()-t)/n));return list(stream(folder/'rows.jsonl'))

def menu():
 from consumers764 import tables,save_tables
 t=time.monotonic();clock('stage3_menu_before');rs=runstage('menu',64,764030000,BUILT+['K0','R_6_3']);tabs=tables(rs);save_tables('MENU',tabs);eligible=[];m=statistics.median
 bases={a:m(r['Lc']for r in rs if r['id']==a)for a in ('K0','R_6_3')};cat=load(P/'CATALOG.json')['laws'];census=[]
 for arm in BUILT:
  v=[r for r in rs if r['id']==arm];s2=m(r['S2']for r in v);lc=m(r['Lc']for r in v);zero=all(r['doubles']==0 for r in v);maps=sum(r['passages']>0 for r in v);band=45<=s2<=95;gain=all(lc>x for x in bases.values());joint=sum(r['joint']for r in v);q=dict(arm=arm,S2=s2,Lc=lc,zero_doubles=zero,map_detected=maps,n=64,S2_band=band,Lc_gain=gain,joint=joint,eligible=zero and maps==64 and band)
  census.append(q)
  if q['eligible']:eligible.append(q)
 eligible.sort(key=lambda q:(not q['Lc_gain'],-q['joint'],next(z['key_bits']['added_relative_R6_per_letter']for z in cat if z['id']==q['arm']),BUILT.index(q['arm'])))
 selected=[q['arm']for q in eligible[:3]];save('MENU.json',dict(status='FROZEN_MENU_RESULT',census=census,baseline_Lc=bases,selected=selected,flagged_no_Lc_gain=[q['arm']for q in eligible if not q['Lc_gain']],map_definition='At least one independently detected>=24-character rich isomorph in each block; all18/fivefloor requirements remain explicitly reported, no exactmask selection.',outcome='ELIGIBLE'if selected else'NO_ELIGIBLE_ARM',menu_not_pooled_with_pilot=True));checkpoint('stage3',t,status='DONE',selected=selected)
if __name__=='__main__':globals()[sys.argv[1]]()
