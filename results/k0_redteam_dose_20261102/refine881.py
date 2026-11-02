from plans881 import *
import shutil

def runrefine():
 clock('B_refine_before');tic=time.monotonic();setup();old=read(D/'B_PLANS.json');write(D/'B_PLANS_INITIAL.json',old);src=G/'plans';backup=G/'plans_initial';src.rename(backup)if not backup.exists()else None;src.mkdir(exist_ok=True);target=old['target'];stats=collections.defaultdict(list);extra=collections.defaultdict(list);hist=collections.defaultdict(collections.Counter);refined=[]
 for i in range(128):
  for c in CELLS:
   p=read(backup/f'{c}_{i}.json');dose=p['anatomy']['forced_bins']
   if c not in ['REAL','NONE']and not all(abs(dose[j]-target[j])<=max(.2*target[j],3)for j in range(4)):
    pp=build(c,p['anatomy']['trial'],initial=p);refined.append(dict(cell=c,index=i,before=dose,after=pp['anatomy']['forced_bins'],rounds=pp['anatomy']['search_round_doses']));p=pp
   if c in ['RUN_F','PAIR_F']:p['anatomy']['added_runs']=sum(max(v-1,0)for v in collections.Counter(m['origin_id']for m in p['anatomy']['units']).values())
   verify(p);write(src/f'{c}_{i}.json',p);stats[c].append(p['anatomy']['forced_bins']);a=p['anatomy'];extra[c].append(dict(sites=len(p['sites']),anchors=a.get('anchors',len(p['sites'])),added=a.get('added_runs',0)));hist[c].update(len(ts)for a,b,ts in S.runs(p['sites']))
 table={c:classify(v,target)for c,v in stats.items()}
 for c,z in table.items():z.update(anchor_count=[min(v['anchors']for v in extra[c]),statistics.mean(v['anchors']for v in extra[c]),max(v['anchors']for v in extra[c])],site_count=[min(v['sites']for v in extra[c]),statistics.mean(v['sites']for v in extra[c]),max(v['sites']for v in extra[c])],added_runs=sum(v['added']for v in extra[c]),run_length_histogram=dict(hist[c]))
 old.update(cells=table,refinement=refined,refinement_seconds=time.monotonic()-tic,seconds=old['seconds']+time.monotonic()-tic,pool_reuse='Pilot128 pre-text plans; main gets512 independently seeded pre-text plans per intervention. REAL/NONE are fixed.')
 write(D/'B_PLANS.json',old);checkpoint('B_refine_complete',cells=table,refined=len(refined),seconds=time.monotonic()-tic)
if __name__=='__main__':runrefine()
