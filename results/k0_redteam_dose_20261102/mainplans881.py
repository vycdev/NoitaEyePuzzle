from plans881 import *
def runmain():
 clock('B_mainplans_before');tic=time.monotonic();setup();folder=G/'mainplans';folder.mkdir(exist_ok=True);stats=collections.defaultdict(list);extra=collections.defaultdict(list);hists=collections.defaultdict(collections.Counter)
 start=next(datetime.datetime.fromisoformat(json.loads(line)['utc']).timestamp()for line in(D/'CLOCK.jsonl').read_text().splitlines()if json.loads(line)['stage']=='B_plans_before')
 for i in range(512):
  for cell in ['BIN_F','RUN_F','PAIR_F','SUM_F']:
   assert time.time()-start<2400,'B combined pretext plan40minute limit'
   p=build(cell,881420000+i);verify(p)
   if cell in ['RUN_F','PAIR_F']:
    counts=collections.Counter(m['origin_id']for m in p['anatomy']['units']);p['anatomy']['added_runs']=sum(max(v-1,0)for v in counts.values())
   write(folder/f'{cell}_{i}.json',p);stats[cell].append(p['anatomy']['forced_bins']);extra[cell].append(dict(sites=len(p['sites']),anchors=p['anatomy']['anchors'],added=p['anatomy'].get('added_runs',0)));hists[cell].update(len(ts)for a,b,ts in S.runs(p['sites']))
  if i%16==15:clock('B_mainplans_progress',index=i+1,seconds=time.monotonic()-tic)
 target=S.REAL['anatomy']['forced_bins'];table={c:classify(rs,target)for c,rs in stats.items()}
 for c in table:table[c].update(anchor_count=[min(r['anchors']for r in extra[c]),statistics.mean(r['anchors']for r in extra[c]),max(r['anchors']for r in extra[c])],site_count=[min(r['sites']for r in extra[c]),statistics.mean(r['sites']for r in extra[c]),max(r['sites']for r in extra[c])],added_runs=sum(r['added']for r in extra[c]),run_length_histogram=dict(hists[c]))
 write(D/'B_MAINPLANS.json',dict(cells=table,trial_base=881420000,seconds=time.monotonic()-tic,combined_plan_seconds=time.time()-start));checkpoint('B_mainplans_complete',seconds=time.monotonic()-tic,cells=table)
if __name__=='__main__':runmain()
