"""Recount frozen crib shapes and price complete per-entry puzzle menus."""
from m68_980_common import *

def main():
 boundary('1 classification begin');progress=load(OUT/'PILOT_PROGRESS980.json');rows=progress['rows'];cells=[];details=[]
 certs={r['name']:r for r in map(json.loads,(OUT/'CERTIFICATES980.jsonl').read_text().splitlines())}
 for R in RULES:
  for A in [27,30]:
   options=[]
   for shape in SHAPES:
    rr=[r for r in rows if r['rule']==R and r['A']==A and r['shape']==shape];truth=[r for r in rr if r['kind']=='truth'];wrong=[r for r in rr if r['kind']!='truth'];reasons=[]
    if len(truth)!=2 or len(wrong)!=8:reasons.append('Incomplete50-minute pilot allocation')
    for r in truth:
     if not r['exhaustive']:reasons.append(r['plant']+' truth capped')
     if not r['hits']:reasons.append(r['plant']+' no truth witness')
     if not all(n>=1007 for n in r['correct']):reasons.append(r['plant']+' witness below98percent')
     if len(certs[r['name']]['witnesses'])!=r['hits']:reasons.append('Missing certificates')
    for r in wrong:
     if not r['exhaustive']or r['hits']:reasons.append(r['name']+' not exhaustive empty')
    median=statistics.median(r['wall_seconds']for r in wrong)if wrong else None
    capped=sum(not r['exhaustive']for r in wrong)/len(wrong)if wrong else None
    item={'rule':R,'A':A,'shape':shape,'known_letters':sum(SHAPES[shape]),'usable':not reasons,'reasons':reasons,'truth_statuses':[r['status']for r in truth],'truth_correct':[r['correct']for r in truth],'truth_seconds':[r['wall_seconds']for r in truth],'wrong_calls':len(wrong),'wrong_median_seconds':median,'wrong_mean_seconds':statistics.mean(r['wall_seconds']for r in wrong)if wrong else None,'wrong_max_seconds':max((r['wall_seconds']for r in wrong),default=None),'wrong_capped_fraction':capped,'wrong_keys':sum(r['hits']for r in wrong)}
    details.append(item)
    if item['usable']:options.append(item)
   best=min(options,key=lambda x:(x['known_letters'],list(SHAPES).index(x['shape'])))if options else None
   label='NO_SHAPE'if best is None else'MENU_READY'if best['wrong_median_seconds']<1 and best['wrong_capped_fraction']<=.05 else'MENU_TOO_SLOW'
   cells.append({'rule':R,'A':A,'S_star':None if best is None else best['shape'],'known_letters':None if best is None else best['known_letters'],'label':label,'wrong_median_seconds':None if best is None else best['wrong_median_seconds'],'wrong_mean_seconds':None if best is None else best['wrong_mean_seconds'],'wrong_capped_fraction':None if best is None else best['wrong_capped_fraction'],'truth_seconds':None if best is None else best['truth_seconds']})
 times=sorted(r['wall_seconds']for r in rows if r['kind']!='truth')
 save(OUT/'CELL_TABLE980.json',{'cells':cells,'shapes':details,'wrong_distribution':{'count':len(times),'minimum':min(times),'median':statistics.median(times),'mean':statistics.mean(times),'p95':times[math.ceil(.95*len(times))-1],'maximum':max(times),'capped':sum(not r['exhaustive']for r in rows if r['kind']!='truth'),'keys':sum(r['hits']for r in rows if r['kind']!='truth')},'pilot_machine_seconds':progress['pilot_machine_seconds'],'unstarted':progress['skips']})
 boundary('1 classification checkpoint');print(json.dumps(cells,indent=2))
if __name__=='__main__':main()
