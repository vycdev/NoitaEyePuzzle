import time,json,hashlib,subprocess
from pathlib import Path
from replay import HERE,CELLS,BOOKS,KFILE,clock,save,normalize
from pipeline_fixed import CEL,BOOK,keyfile,uniform
from execute_fixed import compare
from fractions import Fraction as F
clock('final_freeze_start'); paths=[HERE/'replay.py',HERE/'pipeline_fixed.py',HERE/'census_fixed.cpp',HERE/'execute_fixed.py',HERE/'pilot_fixed.py',HERE/'controls_fixed.py',CELLS,BOOKS,KFILE];save(HERE/'FREEZE_CORRECTED.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'definitions':'read then update; natural, absorbed and duration-matched uniform; K>=128 censored; equal books per language then languages equally weighted; 36 opportunities per lag','forecast_rule':'twice the projected combined full census and rebuild, plus 1200 seconds, must fit 10800 seconds from 06:15:44 UTC','code_and_inputs_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}});clock('final_freeze_checkpoint')
def route(name):
 d=HERE/'generated'/name;d.mkdir(exist_ok=False);res={}; timings=[]
 for lang,A in [('en',27),('fi',30)]:
  book=next(b for b in BOOK if b['language']==lang);cells=[next(c for c in CEL if c['A']==A and c['group']==g) for g in ['C83','D83']]; t=time.monotonic();p=d/'book.bin';p.write_bytes(normalize(book));keyfile(cells,d/'keys.txt');out=d/f"{book['book']}.json";subprocess.run([str(HERE/'generated/census_fixed'),str(p),str(d/'keys.txt'),str(out)],check=True);z=json.loads(out.read_text());assert z['pairs']==book['eligible_fork_pairs'] and z['histogram']==book['histogram'];res[lang]={'pairs':z['pairs'],'histogram':z['histogram'],'keys':{c['id']:{**v,'uniform':[str(x) for x in uniform(c,book['histogram'])]} for c,v in zip(cells,z['keys'])}};timings.append({'language':lang,'seconds':time.monotonic()-t,'pair_keys':2*z['pairs']})
 menu={};report=[]
 for g in ['C83_two','D83_two']:
  menu[g]={}
  for law in ['natural','absorbed','uniform']:
   curve=[]
   for l in range(32):
    vals=[]
    for lang in ['en','fi']:
     n=res[lang]['keys'][g][law][l];vals.append(F(n) if law=='uniform' else F(n,res[lang]['pairs']))
    curve.append(sum(vals)/2)
   s=sum(curve);menu[g][law]=str(36*s);report.append(f'{g} {law} {float(36*s):.9f}')
 res['menu']=menu;res['report']='\n'.join(report);save(d/'result.json',res);return res,timings
clock('final_pilot_start');t=time.monotonic();first,ft=route('corrected_pilot_first');second,st=route('corrected_pilot_rebuild');m=compare(first,second);assert not m;rate=min(x['pair_keys']/x['seconds'] for x in ft+st);num=sum(b['eligible_fork_pairs']*16 for b in BOOK);forecast=4*num/rate+1200;import calendar
remaining=10800-(time.time()-calendar.timegm(time.strptime('2026-10-30 06:15:44','%Y-%m-%d %H:%M:%S')));save(HERE/'PILOT_CORRECTED.json',{'timings_first':ft,'timings_rebuild':st,'complete_route_seconds':time.monotonic()-t,'rate':rate,'forecast_seconds':forecast,'remaining_seconds':remaining,'comparison':m,'verdict':'PASS' if forecast<remaining else 'INFEASIBLE_FORECAST'});clock('final_pilot_checkpoint');print(json.dumps(json.loads((HERE/'PILOT_CORRECTED.json').read_text()),indent=2))
