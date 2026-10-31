import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from legality758 import *
from stage4_758 import eye_map

def main():
 t0=time.monotonic();clock('stage5_before');assert(P/'SITE_SCORES.json').exists();ss=load(O/'SITES.json')['surviving'];H=eye_map();eye={mode:minimum_remove(ss,H,mode)for mode in('triples','near')};save('EYE_LEGALITY.json',eye)
 # Descriptive balanced saved cohort; no fitting or Eye-based site placement.
 quota=collections.Counter();rr=[]
 specs=[('prose',ROOT/'results/repeat_map_delay_tension_20261030/generated/main/packets.jsonl',lambda p:p['id']in('K0','R_6_3')),('map_text',Q/'generated/main/packets.jsonl',lambda p:p['id']in('K0','R_6_3')),('R0',O/'generated/main/packets.jsonl',lambda p:p['id']in('R0__K0','R0__R_6_3'))]
 for group,path,accept in specs:
  for p in stream(path):
   if p.get('control')or not accept(p):continue
   machine=p.get('machine')or p['id'];tag=group,machine,p['language']
   if quota[tag]>=16:continue
   sites=raw_sites(p['S']);ev=features(p['S'],p['H']);z=dict(group=group,machine=machine,language=p['language'],trial=p['trial'],sites=len(sites),true_alone_triples=sum(p['pt'][e['i']][e['c']]==p['pt'][e['j']][e['c']]and e['x'][-1]for e in ev),true_events=sum(p['pt'][e['i']][e['c']]==p['pt'][e['j']][e['c']]for e in ev))
   for mode in('triples','near'):
    v=minimum_remove(sites,p['H'],mode);z[mode]=dict(minimum=v['minimum'],before=v['forbidden_before'],true_removed=sum(p['pt'][i][t]==p['pt'][j][t]for i,j,t in v['removed']),accidental_removed=sum(p['pt'][i][t]!=p['pt'][j][t]for i,j,t in v['removed']))
   rr.append(z);quota[tag]+=1
   if sum(v for k,v in quota.items()if k[0]==group)==64:break
  print(json.dumps(dict(legality_group=group,blocks=sum(v for k,v in quota.items()if k[0]==group))),flush=True)
 tab={}
 for group in('prose','map_text','R0'):
  v=[r for r in rr if r['group']==group];tab[group]=dict(n=len(v),true_tie_alone_triple_rate=sum(r['true_alone_triples']for r in v)/sum(r['true_events']for r in v),triples={k:qs([r['triples'][k]for r in v])for k in('minimum','before','true_removed','accidental_removed')},near={k:qs([r['near'][k]for r in v])for k in('minimum','before','true_removed','accidental_removed')})
 save('SAVED_LEGALITY.json',dict(status='REPORT_ONLY',sampling='First16 EN and16 FI saved blocks per machine/population, K0 and R_6_3; all selections independent of outcomes',tables=tab,rows=rr))
 # Conditional accidental rates at the exact lag-bin/map-side status of removed sites.
 scores=load(P/'SITE_SCORES.json');by={tuple(h):e for e in scores['events']for h in e['aliases']};selected=eye['near']['removed'];strata=collections.Counter((by[tuple(h)]['bin'],by[tuple(h)]['features'][10:13].index(1))for h in selected);stats={}
 data=list(stream(G/'feature_rows.jsonl'))
 for st,n in strata.items():
  num=den=trnum=0;block=[]
  for r in data:
   count=0
   for x,y in zip(r['X'],r['y']):
    if x[5+st[0]]and x[10+st[1]]and not y:num+=x[-2];trnum+=x[-1];den+=1;count+=x[-2]
   block.append(count)
  stats[str(st)]=dict(eye_removed_sites=n,accidental_events=den,accidental_gap_le2_rate=num/den if den else None,accidental_triple_rate=trnum/den if den else None,block_flag_counts=qs(block),blocks_at_least_eye=sum(c>=n for c in block),blocks=len(block),scope='NonSITES saved+fresh panel; raw sites and event units distinguished; no independence p-value')
 save('ACCIDENT_LEGALITY_CALIBRATION.json',dict(strata=stats,Eye_sites=selected,interpretation='Conditional geometry comparison; not a plaintext assertion. Same-cell event dependence prevents multiplying single-event rates.'))
 checkpoint('stage5',t0,status='PASS',eye_minimum_triples=eye['triples']['minimum'],eye_minimum_near=eye['near']['minimum'],saved_blocks=len(rr))
if __name__=='__main__':main()
