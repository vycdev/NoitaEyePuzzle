#!/usr/bin/env python3
import hashlib,json,math,re,importlib.util
from pathlib import Path
P=Path(__file__).resolve().parent; root=Path('/Users/vycdev/code'); r13=root/'NoitaEyePuzzle-lane13';r2=root/'NoitaEyePuzzle-lane2'
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def sha(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
 return h.hexdigest()
def auth(path,expected):
 assert sha(path)==expected,(str(path),sha(path));return {'path':str(path),'bytes':path.stat().st_size,'sha256':expected}
def field(line,key):
 m=re.search(r'"'+re.escape(key)+r'"\s*:\s*',line);assert m,key
 return json.JSONDecoder().raw_decode(line[m.end():])[0]
def take_packets(path,kind):
 out=[]
 with open(path) as f:
  for line in f:
   if kind==113 and (field(line,'level')!=3 or field(line,'m')!=16):continue
   out.append({'trial':field(line,'trial'),'id':field(line,'id') if kind==121 else None,'S':field(line,'S'),'rows':field(line,'rows')})
   if len(out)==8:break
 assert len(out)==8;return out
def chosen(path,ids,fields, level=None, with_id=False):
 out={}
 with open(path) as f:
  for line in f:
   t=(field(line,'trial'),field(line,'id')) if with_id else field(line,'trial')
   if t in ids and (level is None or field(line,'level')==level):
    # No other fields are decoded or retained.
    try: out[t]={k:field(line,k) for k in fields}
    except AssertionError: raise
    if len(out)==len(ids):break
 assert len(out)==len(ids),(path,len(out));return out
p13=r13/'results/two_class_redteam_20261029/generated/confirm_packets.jsonl';s13=p13.with_name('confirm_scores.jsonl');rec13=r13/'results/tc_key_regime_audit_20261029/generated/records.jsonl';p21=r2/'results/tc_late_onset_20261029/generated/confirm_packets.jsonl';s21=p21.with_name('confirm_scores.jsonl');sh21=r2/'results/tc_lag_profile_20261029/generated/saved_shape_scores.jsonl'
pins=[auth(p13,'3674ff4dd34266fb78b3736026e675b965e8e726a5d060f7ed339affb8df7d21'),auth(s13,'344ccb2d6e6ad50514ee7fb2c632b31fdbf1bc01baae1642ace64589d5433ced'),auth(rec13,'1b2618d4899fd98015c1a2c02e586959d4b6e447f4780f9fd6fe9a6450b1f657'),auth(p21,'5b09b19d5a186161110146529c8820e58c90ce779bd105424292aacb67ac74a3'),auth(s21,'8613b50eaf622423e8b4d486bb46cb828900812f21557cde12a2e62e7d6673c5'),auth(sh21,'ff5c7cfb54615e2e07f63a9058e9068610f2eabbf5b0daa9508c0acd317101d0')]
o=load('oracle',P/'step145_oracle.py');a=load('onset',P/'generated/onset_runtime.py');sh=load('shape',P/'generated/shape_runtime.py');lag=load('lag139',P/'generated/step139_lag_adapter.py'); result=[]
for kind,p,s in [(113,p13,s13),(121,p21,s21)]:
 packets=take_packets(p,kind);ids={(p['trial'],p['id']) if kind==121 else p['trial'] for p in packets};scores=chosen(s,ids,['S2','E8'] if kind==113 else ['S2','E8','P8','median_onset','pairs_with_returns','lag_counts','opportunities','bins'], level=3 if kind==113 else None, with_id=kind==121); records=chosen(rec13,ids,['counts','opportunities','S2','E8']) if kind==113 else chosen(sh21,ids,['shape','S2','E8','lag_counts','opportunities'],with_id=True)
 for q in packets:
  b=q['S'];pairs=[(b[i],b[j]) for i in range(len(b)) for j in range(i+1,len(b))];m=o.metrics(pairs); x=a.recount(b); c,opp=lag.lag(b);key=(q['trial'],q['id']) if kind==121 else q['trial'];score=scores[key];rr=records[key]
  
  if not (c==m['returns']==x['lag_counts'] and opp==m['opportunities']==x['opportunities'] and score['S2']==m['S2']==rr['S2']):
   print('MISMATCH',kind,q['trial'],'S2 oracle/onset/139/saved/record',m['S2'],x['S2'],sum(c[:32]),score['S2'],rr['S2'],'counts',c==m['returns']==x['lag_counts'],'opp',opp==m['opportunities']==x['opportunities']);raise RuntimeError('stop affected integration')
  assert rr['counts' if kind==113 else 'lag_counts']==c and rr['opportunities']==opp
  for z in ['E8']:
   exact=None if m[z] is None else float(o.Fraction(m[z]));assert score[z]==rr[z]==exact
  if kind==121:
   for z in ('P8','median_onset','pairs_with_returns','lag_counts','opportunities','bins'):assert score[z]==x[z]
  rows=q['rows']; ct=[sum(k in row['distances'] for row in rows) for k in range(1,33)];op=[sum(row['start']<=row['divergence']+k<row['end'] for row in rows) for k in range(1,33)];assert ct==c[:32] and op==opp[:32]
  d=sh.from_lags(c,opp)['shape']; expected=rr.get('shape');
  if expected is not None:assert abs(d-expected)<1e-9
  result.append({'cohort':kind,'trial':q['trial'],'id':q['id'],'S2':m['S2'],'E8_numerator':sum(c[:8]),'E8_denominator':m['S2'],'P8_numerator':m['P8_numerator'],'P8_denominator':m['P8_denominator'],'D66':d,'saved_D66':expected,'status':'PASS'})
out={'status':'PASS','scope':'16 selected rows; 113 D66 is calculated but not available as saved scalar; 113 P8 not saved; 64 lags independently checked against step139 records; 121 full saved 64 lags and D66 checked','pins':pins,'rows':result,'totals':{'S2':sum(r['S2'] for r in result),'E8_numerator':sum(r['E8_numerator'] for r in result),'P8_numerator':sum(r['P8_numerator'] for r in result),'P8_denominator':sum(r['P8_denominator'] for r in result)}}
(P/'INTEGRATION.json').write_text(json.dumps(out,indent=2)+'\n');print('integration PASS',len(result),out['totals'])
