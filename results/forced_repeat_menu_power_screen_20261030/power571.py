import json,pathlib,subprocess,random,statistics,datetime,sys,math
P=pathlib.Path(__file__).resolve().parent
O=[24,24,24,5,9,5,20,20,20];keys=['coverage97','coverage300','coverage32','top1','top8','cross_same','long_fraction','long_short','same8','opportunity_ratio','long_count']; menu=['coverage97','coverage300','coverage32','top1','top8','top8_z','cross_same','long_fraction','long_short','top8_z_contrast','long_count_z'];doses=[0,5,10,20]
def save(name,x): (P/name).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def shuffle(b,seed):
 r=random.Random(seed);out=[];ma=0
 for i,body in enumerate(b):
  for n in range(1,10001):
   t=body[O[i]+1:];r.shuffle(t);a=body[:O[i]+1]+t
   if all(x!=y for x,y in zip(a,a[1:])):out.append(a);ma=max(ma,n);break
  else:raise RuntimeError('shuffle cap')
 return out,ma
def jobs(start,n):
 # Balanced languages without selecting outcomes; residues 0-2 are English, 3-8 Finnish.
 trials=[];x=start
 for language in ['en','fi']:
  count=0
  while count<n//2:
   if (x%9<3)==(language=='en'):trials.append(x);count+=1
   x+=1
 return [{'trial':t,'dose':d} for t in trials for d in doses]
def run(label,start,n,chosen=None):
 js=jobs(start,n);jp=P/'generated'/f'{label}_jobs.json';jp.write_text(json.dumps(js));raw=P/'generated'/f'{label}_packets.jsonl';subprocess.run(['node',str(P/'generate571.cjs'),str(jp),str(raw)],check=True)
 packets=[json.loads(l) for l in raw.read_text().splitlines()]; assert len(packets)==n*4
 inputs=[];ma=0
 for p in packets:
  inputs.append(p['S'])
  for i in range(16):
   a,at=shuffle(p['S'],p['trial']*1000+p['dose']*20+i+571000000);inputs.append(a);ma=max(ma,at)
 text=''.join('9\n'+''.join(str(len(b))+' '+' '.join(map(str,b))+'\n' for b in p) for p in inputs)
 r=subprocess.run([str(P/'generated/scan571')],input=text,text=True,capture_output=True,check=True);scores=[dict(zip(keys,map(float,l.split()))) for l in r.stdout.splitlines()];assert len(scores)==len(inputs)
 rows=[]
 for i,p in enumerate(packets):
  s=scores[i*17];sh=scores[i*17+1:i*17+17]
  def z(k):return (s[k]-statistics.mean(x[k] for x in sh))/max(1,statistics.stdev(x[k] for x in sh))
  vals={k:s[k] for k in menu if k in s};vals.update(top8_z=z('top8'),top8_z_contrast=z('cross_same'),long_count_z=z('long_count'))
  if chosen is not None: vals={k:vals[k] for k in chosen}
  rows.append({'trial':p['trial'],'dose':p['dose'],'language':p['language'],'values':vals})
 out={'rows':rows,'max_shuffle_proposals':ma,'packet_controls':'PASS','packet_count':len(rows)};save('generated/'+label+'_scores.json',out);return out
def power(base,ys):
 n=len(base)
 return sum(((k:=sum(x<y for x in base))**n+n*k**(n-1)*(n-k))/n**n for y in ys)/len(ys)
def values(o,k,d):return [r['values'][k] for r in o['rows'] if r['dose']==d]
def powers(o,k,base=None):
 b=values(o,k,0) if base is None else base
 return {str(d):power(b,values(o,k,d)) for d in doses}
def fer_leave(b):return sum(x>sorted(b[:i]+b[i+1:])[math.ceil(.95*(len(b)-1))-1] for i,x in enumerate(b))/len(b)
def clock(stage):
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})+'\n')
def main():
 o=json.loads((P/'generated/pilot_scores.json').read_text());table={k:powers(o,k)['20'] for k in menu};passed=[k for k in menu if table[k]>=.3];save('PILOT.json',{'power_20':table,'passing':passed,'power_by_dose':{k:powers(o,k) for k in menu},'max_shuffle_proposals':o['max_shuffle_proposals'],'n_per_dose':8,'status':'PASS' if passed else 'STATISTIC_INSENSITIVE'});print(json.dumps(table),flush=True)
 if not passed:return
 clock('stage3 development start');o=run('development',571100000,32,passed);dev={k:powers(o,k) for k in passed};candidates=[]
 for k in passed:
  passing=[d for d in doses if d and dev[k][str(d)]>=.8];candidates.append((min(passing) if passing else 999,fer_leave(values(o,k,0)),menu.index(k),k))
 if min(candidates)[0]==999:
  save('SELECTION.json',{'selected':None,'reason':'no development candidate reached 0.8 at any positive dose','development_power':dev,'candidates':candidates,'frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});clock('development complete: no eligible selection');return
 _,fer,_,winner=min(candidates);save('SELECTION.json',{'selected':winner,'development_power':dev,'candidates':candidates,'selected_development_leave_one_out_fer':fer,'frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});print('winner',winner,flush=True)
 clock('development complete / confirmation start');c=run('confirmation',571200000,32,[winner]);b=values(o,winner,0);conf=powers(c,winner,b);cut=sorted(b)[30];false=sum(x>cut for x in values(c,winner,0))/32;hit=[d for d in [5,10,20] if conf[str(d)]>=.8];verdict='STATISTIC_FOUND' if hit and min(hit)<=10 and false<=.1 else 'STATISTIC_WEAK' if hit and min(hit)==20 else 'STATISTIC_INSENSITIVE' if not hit else 'CONFIRMATION_FALSE_EXCEEDANCE';save('POWER.json',{'verdict':verdict,'selected':winner,'development':dev[winner],'confirmation':conf,'false_exceedance':false,'development_cutoff_rank31':cut,'winner_curse_drop':{str(d):dev[winner][str(d)]-conf[str(d)] for d in doses},'max_shuffle_proposals':max(o['max_shuffle_proposals'],c['max_shuffle_proposals'])});clock('stage3 complete');print(verdict,conf,false,flush=True)
if __name__=='__main__':main()
