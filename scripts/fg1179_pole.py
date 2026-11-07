"""Equal-cap POLEFIX17 ranked-prefix calls and strict parent banks."""
from fg1179_eye import *

def pilot_rate():
 rows=[x for r in read(R/'POWER1179.json')['rows']if r['name']=='POLEFIX17'for x in r['rows']if x['id']!='TRUE']
 pf=sum(x['filter'].get('seconds',15)for x in rows)/max(1,len(rows));surv=sum(x['filter']['status']!='UNSAT'for x in rows)/max(1,len(rows))
 prior=read(ROOT/'results/polegate_1178_20261107/PILOT_BUDGET_BOUND1178.json')
 charged_pf=max(pf,prior['filter_seconds_per_entry']);charged_surv=max(surv,prior['fraction'])
 return dict(entries=len(rows),own_prefilter_seconds=pf,own_survivor_fraction=surv,prefilter_seconds=charged_pf,survivor_fraction=charged_surv,prior=pin(ROOT/'results/polegate_1178_20261107/PILOT_BUDGET_BOUND1178.json'),full_survivor_charge_seconds=615,cost=charged_pf+charged_surv*615,interpretation='Conditional forecast takes the larger of own exposed wrong-form rates and pushed1178decoy rates, with615s charged per survivor. This is not a population bound; every actual survivor gets unchanged600internal/615outer.')

def run_pole(boundary=11100,continuation=False):
 clock('stage4_before'if not continuation else'pole_continuation_before');ct=packet();real=read(G/'menu/real.json');decoy=read(G/'menu/decoy.json');ix=read(G/'menu/parent_order.json')[:48]
 banks={'real':(ct,real),'decoy':(ct,decoy),'parent0':(parent(ct,1179300002),[real[i]for i in ix]),'parent1':(parent(ct,1179300003),[real[i]for i in ix])}
 rate=pilot_rate();room=remaining(boundary);affordable=max(0,int((max(0,room-120)/max(.001,rate['cost'])-96)/2));planned=min(len(real),affordable)
 if not continuation:write(R/'POLE_PLAN1179.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),remaining_seconds=room,planned_ranked_prefix=planned,mandatory_parent_entries_each=48,rates=rate,selection='Largest prefix under the600s charged conditional measured forecast; actual unused time continues the rank. Parent96 minimum is attempted even when forecast admits0real pairs.'))
 bases={b:pole_prepare(target,'eye_pole_'+b)for b,(target,_)in banks.items()};filters={b:{}for b in banks};rows=[];totals={b:len(es)for b,(_,es)in banks.items()}
 def process(bank,indices):
  target,entries=banks[bank]
  need=[]
  for i in indices:
   rp=G/f'rows/eye_POLEFIX17_{bank}_{i:05d}.json'
   if rp.exists()and read(rp)['status']!='UNRUN':rows.append(read(rp))
   else:need.append(i)
  if need and remaining(boundary)>15*len(need)+30:
   tag=f'eye_pole_{bank}_{need[0]:05d}_{need[-1]:05d}'
   fs=pole_filter(target,[entries[i]for i in need],tag,bases[bank])
   for i,f in zip(need,fs):
    filters[bank][i]=f;rows.append(do_entry('POLEFIX17',target,entries[i],bank,i,f,boundary))
  elif need:
   for i in need:
    rows.append(dict(name='POLEFIX17',bank=bank,index=i,id=entries[i]['id'],status='UNRUN',source='TIME_LIMIT_BEFORE_PREFILTER_CAP'))
  write(G/'POLEFIX17_ROWS.json',rows);counts=summary('POLEFIX17',rows,totals,R/'POLEFIX17_1179.json');print('POLE_PROGRESS',bank,indices[-1]+1,counts,flush=True)
 # Before the first full call, prefilter the entire mandatory parent banks.
 # This guarantees at least48entry filter verdicts per parent under equal15s caps.
 for bank in ['parent0','parent1']:
  target,entries=banks[bank];fs=[]
  for start in range(0,48,8):
   if remaining(boundary)<=150:break
   fs.extend(pole_filter(target,entries[start:start+8],f'eye_pole_{bank}_minimum_{start:03d}',bases[bank]))
  for i,f in enumerate(fs):filters[bank][i]=f
  write(G/f'pole_{bank}_minimum_filter.json',fs)
 # Frozen random interleave for an initially affordable real/decoy prefix.
 # All full calls retain the original random order restricted to that prefix.
 interleave=read(G/'menu/interleave.json');done=set()
 for bank,i in interleave:
  if i>=planned:continue
  process(bank,[i]);done.add((bank,i))
  if remaining(boundary)<640:break
 # Parent full calls alternate the two banks at each fixed ranked entry.
 for i in range(48):
  for bank in ['parent0','parent1']:
   if i in filters[bank]:
    target,entries=banks[bank];rows.append(do_entry('POLEFIX17',target,entries[i],bank,i,filters[bank][i],boundary))
   else:process(bank,[i])
  write(G/'POLEFIX17_ROWS.json',rows);summary('POLEFIX17',rows,totals,R/'POLEFIX17_1179.json')
 # Continue complete pairs in rank order. A pair is one frozen random interleave
 # restricted to that rank; equal caps and no score-based entry skipping.
 for i in range(len(real)):
  if remaining(boundary)<650:break
  for bank,j in interleave:
   if j==i and (bank,j)not in done:process(bank,[j]);done.add((bank,j))
 write(G/'POLEFIX17_ROWS.json',rows);summary('POLEFIX17',rows,totals,R/'POLEFIX17_1179.json')
 clock('stage4_complete'if not continuation else'pole_continuation_complete');return rows

def main():
 freeze=read(R/'FREEZE1179.json')
 if 'POLEFIX17'in freeze['consumers']:run_pole()
 checkpoint('stage4 equal-cap POLEFIX17 ranked prefix and parent banks')
 # The hard closeout reserve begins at3h20. Continue the ranked prefix before
 # the separate legacy bank. No cap is shortened to use a small final gap.
 if remaining(12000)>650 and 'POLEFIX17'in freeze['consumers']:run_pole(12000,True)
 if remaining(12000)>610 and 'TOFFOLI19'in freeze['consumers']:run_toff(12000,True)
 checkpoint('stage4 continuation and legacy bounded remainder')
if __name__=='__main__':main()
