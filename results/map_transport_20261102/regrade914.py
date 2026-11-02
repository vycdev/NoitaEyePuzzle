import sys
sys.dont_write_bytecode = True
from engine914 import *
from scipy.stats import binom, fisher_exact
CELLS=['a','b','c_C1','c_G3L','d_topology','d_generic']
MACHINES=['I_ARC','K_N1'];EVENTS=['P_MAPW','C_MAPW','LATE5','P_joint','C_joint']
MORRIS_FLOOR=559/4096*.5*168/512

def event(k,n):return dict(k=k,n=n,rate=k/n,exact95=interval(k,n))
def summary(rows):
 return dict(n=len(rows),events={e:event(sum(r[e]for r in rows),len(rows))for e in EVENTS},books=dict(collections.Counter(str(r['book'])for r in rows)),C_failures=dict(collections.Counter(x for r in rows for x in r['cipher_map']['failures'])),P_failures=dict(collections.Counter(x for r in rows for x in r['plain_map']['failures'])))
def cell_summary(rows):
 out={}
 for machine in MACHINES:
  out[machine]={}
  for lang in ['all','en','fi']:
   rs=[r for r in rows if r['machine']==machine and(lang=='all'or r['language']==lang)];parent=[r for r in rs if not r['is_null']];null=[r for r in rs if r['is_null']]
   if not parent:continue
   pairedp={e:paired([r[e]for r in parent],[r[e]for r in null])for e in EVENTS};a=summary(parent);b=summary(null);n=len(parent);limit=2*n/2048;rate=a['events']['C_joint']['rate'];upper=a['events']['C_joint']['exact95'][1];p=pairedp['C_joint']['p'];nk=b['events']['C_joint']['k']
   def verdict(fl):return'HOLDS'if rate>=fl and p<.01 and nk<=limit else'FAILS'if upper<fl or p>=.01 or nk>limit else'UNRESOLVED'
   out[machine][lang]=dict(parent=a,null=b,paired=pairedp,null_joint_limit=limit,verdict_at_2pct=verdict(.02),verdict_at_Morris_floor=verdict(MORRIS_FLOOR),Morris_floor=MORRIS_FLOOR,source_dynamic_floor=floor(a['events']['P_MAPW']['k'],n,machine),cipher_dynamic_floor=floor(a['events']['C_MAPW']['k'],n,machine),CIPHER_FALLS=upper<.02,CIPHER_HOLDS=rate>=MORRIS_FLOOR and p<.01 and nk<=limit)
 return out

def cohort(stage,cell,n,books):
 clock('STAGE3_CELL_BEFORE',stage_name=stage,cell=cell,n=n);tic=time.monotonic();folder=G/(stage+'_'+cell);folder.mkdir(exist_ok=False);ss=[]
 with(folder/'sources.jsonl').open('w')as sf:
  for i in range(n):
   pt,q,meta=sources(cell,i,stage,books,True);ss.append((pt,q,meta));sf.write(canonical(dict(index=i,pt=pt,null_pt=q,meta=meta))+'\n')
   if i%512==511:clock('SOURCE_PROGRESS',stage_name=stage,cell=cell,n=i+1)
 tags=[f'914|{stage}|{cell}|key|{i}'for i in range(n)]
 os.environ['NODE_OPTIONS']='--require='+str(P/'guard914.cjs');os.environ['STEP914_READ_LOG']=str(folder/'key_reads.json');bb=bases(tags,[m['A']for _,_,m in ss],folder/'keys')
 os.environ.pop('NODE_OPTIONS');os.environ.pop('STEP914_READ_LOG')
 rows=[]
 with(folder/'packets.jsonl').open('w')as pf,(folder/'rows.jsonl').open('w')as rf:
  for i,(pt,q,meta)in enumerate(ss):
   if i%128==0:assert machine_seconds()+time.monotonic()-tic<3600,'live numerical cap'
   for machine in MACHINES:
    k=key(tags[i],meta['A'],machine,bb[i])
    for nullflag,plain in [(False,pt),(True,q)]:
     plainmeta=copy.copy(meta)
     if nullflag and'texts'in meta['source']:plainmeta['source']=meta['null_receipt']
     pm=source_map(plain,plainmeta);ct,g=encode(plain,k);cm,ws=cipher_map(ct,meta['frontiers']);late=observe(ct);assert late['doubles']==0
     row=dict(index=i,machine=machine,is_null=nullflag,language=meta['language'],book=meta['source'].get('book'),P_MAPW=pm['MAPW'],C_MAPW=cm['MAPW'],LATE5=late['LATE5'],P_joint=pm['MAPW']and late['LATE5'],C_joint=cm['MAPW']and late['LATE5'],plain_map=pm,cipher_map=cm,late=late,guards=g)
     packet=dict(pt=plain,key=k,ct=ct,row=row,windows=ws,frontiers=meta['frontiers'],source_index=i,tree=meta['source'].get('tree'));pf.write(canonical(packet)+'\n');rf.write(canonical(row)+'\n');rows.append(row)
   if i%128==127:clock('ENC_PROGRESS',stage_name=stage,cell=cell,n=i+1,seconds=time.monotonic()-tic)
 result=cell_summary(rows);elapsed=charge(stage+'_'+cell,tic);save(stage.upper()+'_'+cell+'.json',dict(status='COMPLETE',n=n,cell=cell,stage_name=stage,summaries=result,seconds=elapsed));clock('CELL_CHECKPOINT',stage_name=stage,cell=cell,n=n,seconds=elapsed);return result,elapsed

def power(n):
 # Exact probability of the requested CP interval decisions under each p.
 # >=90% is an explicit conservative design target, supplementing the user's
 # expected-count bound requirements.
 upper_cut=max((k for k in range(n+1)if interval(k,n)[1]<.02),default=-1)
 lower_cut=min((k for k in range(n+1)if interval(k,n)[0]>.01),default=n+1)
 x=round(.01*n);y=round(.026*n)
 return dict(n=n,half_floor_expected_count=x,half_floor_expected95=interval(x,n),rate_2_6pct_expected_count=y,rate_2_6pct_expected95=interval(y,n),upper_below_2pct_count_at_most=upper_cut,lower_above_1pct_count_at_least=lower_cut,prob_upper_below_2pct_at_true_1pct=float(binom.cdf(upper_cut,n,.01)),prob_lower_above_1pct_at_true_2_6pct=float(binom.sf(lower_cut-1,n,.026)))
def pilot():
 clock('STAGE3_PILOT_BEFORE');books=Books();cells={};seconds={}
 for cell in CELLS:
  cells[cell],seconds[cell]=cohort('pilot',cell,256,books);save('PILOT.json',dict(status='RUNNING',cells=cells,seconds=seconds))
 save('PILOT.json',dict(status='COMPLETE',cells=cells,seconds=seconds));clock('STAGE3_PILOT_CHECKPOINT')
def power_stage():
 clock('POWER_BEFORE');t=time.monotonic();pil=json.loads((P/'PILOT.json').read_text());assert pil['status']=='COMPLETE';sizes={};plans={}
 for n in[512,1024,2048,3072,4096]:
  sizes[n]=power(n)
  if sizes[n]['prob_upper_below_2pct_at_true_1pct']>=.9 and sizes[n]['prob_lower_above_1pct_at_true_2_6pct']>=.9 and sizes[n]['half_floor_expected95'][1]<.02 and sizes[n]['rate_2_6pct_expected95'][0]>.01:break
 adequate=min(n for n,v in sizes.items()if v['prob_upper_below_2pct_at_true_1pct']>=.9 and v['prob_lower_above_1pct_at_true_2_6pct']>=.9 and v['half_floor_expected95'][1]<.02 and v['rate_2_6pct_expected95'][0]>.01)
 plans=dict(a=max(2048,adequate),b=max(1024,2*adequate),c_C1=1024,c_G3L=1024,d_topology=512,d_generic=512)
 projected=sum(pil['seconds'][c]/256*n for c,n in plans.items());room=3600-machine_seconds()-300
 result=dict(status='POWERED'if projected<room else'UNPOWERED',interval='two-sided Clopper-Pearson95%',conditional_independent_packet_power=True,target_probability=.9,designs=sizes,planned_n=plans,graded_b_English_n=plans['b']//2,projected_main_numerical_seconds=projected,numerical_room_after_300s_recount_reserve=room,selection='sample size only; no cell or source-law selection based on pilot outcome',Morris_floor=MORRIS_FLOOR)
 save('POWER.json',result);lines=['# Pre-main power check','',json.dumps(result,indent=2),'','The main uses fresh disjoint namespaces. b is enlarged to retain adequate English-only n; Finnish stays report-only. Both expected-count inequalities and >=90% exact decision probability must hold for a and English b. No book-population inference is claimed. The historical Morris floor is held fixed at559/4096 * .5 *168/512 = '+str(MORRIS_FLOOR)+'. The2.0% threshold and both source-/cipher-derived dynamic903 floors are reported separately.']
 (P/'POWER.md').write_text('\n'.join(lines)+'\n');charge('power',t);clock('POWER_CHECKPOINT',status=result['status'],plan=plans,projected_seconds=projected);assert result['status']=='POWERED','UNPOWERED'

def labels(cells):
 a=cells['a']['I_ARC']['all'];b=cells['b']['I_ARC']['en'];fall=a['CIPHER_FALLS']and b['CIPHER_FALLS'];holds=a['CIPHER_HOLDS'];out=['CIPHER_FALLS'if fall else'CIPHER_HOLDS'if holds else'CIPHER_SPLIT'];share=True
 for c in['c_C1','c_G3L']:
  r=cells[c]['I_ARC']['all'];share &=r['parent']['events']['C_MAPW']['exact95'][1]<.25*r['parent']['events']['P_MAPW']['rate']
 if share:out.append('SHARE_COLLAPSES')
 if any(cells[c]['I_ARC'][lg]['null']['events']['C_joint']['k']>cells[c]['I_ARC'][lg]['null_joint_limit']for c,lg in[('a','all'),('b','en')]):out.append('FAILED_CONTROL')
 return out

def main():
 clock('STAGE3_MAIN_BEFORE');pw=json.loads((P/'POWER.json').read_text());assert pw['status']=='POWERED';books=Books();cells={}
 for cell,n in pw['planned_n'].items():
  cells[cell],_=cohort('main',cell,n,books);save('REGRADE.json',dict(status='RUNNING',cells=cells))
 result=dict(status='COMPLETE',cells=cells,labels=labels(cells),forecast_used_for_grading=False,scope='I_ARC graded; K_N1 and Finnish report-only. Same-key paired source null in each machine/cell.',readable_unknown_plaintext=False)
 save('REGRADE.json',result);clock('STAGE3_CHECKPOINT',labels=result['labels'])
if __name__=='__main__':{'pilot':pilot,'power':power_stage,'main':main}[sys.argv[1]]()
