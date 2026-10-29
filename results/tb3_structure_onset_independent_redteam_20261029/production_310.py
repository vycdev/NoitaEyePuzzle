"""Step 310 independent production route. No predecessor code imports."""
import json,hashlib,statistics,sys,time
from collections import Counter
from fractions import Fraction
from pathlib import Path
from rebuild_310 import sufficient,direct,onset,physical,scan,structure,auxiliary
from certificates_310 import verify
from inference_310 import FIELDS,inference
D=Path(__file__).parent/'generated'; LIMITS=(18,13,4,69,119,25)

def encode(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode()
def digest(x):return hashlib.sha256(json.dumps(x,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def save(path,x):Path(path).write_bytes(encode(x))
def identify(q):return (q['trial'],q['source_trial'],q['key_trial'])

def inputs():
 jobs=json.loads((D/'main_v2_jobs.json').read_text()); jobs=[q for q in jobs if q['id']=='TB3' and q['stage']=='main_v2']; expected={identify(q):q for q in jobs}
 assert len(expected)==len(jobs)==256
 packets=[]
 for q in map(json.loads,(D/'main_v2_packets.jsonl').open()):
  if q['id']!='TB3' or q['stage']!='main_v2':continue
  k=identify(q); assert k in expected and all(q[a]==b for a,b in expected[k].items())
  packets.append(q)
 assert len(packets)==len({identify(q) for q in packets})==256 and {identify(q) for q in packets}==set(expected)
 assert Counter(q['language'] for q in packets)=={'en':128,'fi':128}
 assert all(q['book']['language']==q['language'] for q in packets)
 assert all(len({q[k] for q in packets})==256 for k in ('trial','source_trial','key_trial'))
 return packets

def compute(q):
 assert digest(q['pt'])==q['source_hash'] and digest(q['key'])==q['key_hash']
 assert len(q['S'])==len(q['pt'])==9
 nchar=physical(q); x=sufficient(q['S']);assert direct(q['S'])==(x['b'],x['C6'])
 H=scan(q['S']);g=structure(q['S'],H);verify(q['S'],H,g)
 hits={f:g[f]>=threshold for f,threshold in zip(FIELDS,LIMITS)}
 hits['closures']=g['closure_status']!='UNKNOWN' and g['closures']>=69
 hits['triangle_agreements']=hits['triangle_agreements'] and g['triangle_failures']==0
 return {'trial':q['trial'],'source_trial':q['source_trial'],'key_trial':q['key_trial'],'language':q['language'],'book':q['book']['id'],'book_start':q['book']['start'],'source_hash':q['source_hash'],'key_hash':q['key_hash'],'cipher_hash':digest(q['S']),'nchar':nchar,'b':str(x['b']),'C6':str(x['C6']),'S2':x['S2'],'early':x['early'],'lags':x['lags'],'opportunities':x['opportunities'],'n':x['n'],'counts':x['counts'],'onset':onset(x),'E8_only':x['S2']>0 and 1000*x['early']<=227*x['S2'],'sensitivity_15_66':x['b']>=Fraction(110904,1000) and x['S2']<=66 and x['S2']>0 and 66*x['early']<=15*x['S2'],'hits':hits,'graph':g,'passages':H,'auxiliary':auxiliary(q['S'],H)}

def validate(rows,expected_ids=None):
 assert len(rows)==256 and len({(r['trial'],r['source_trial'],r['key_trial']) for r in rows})==256
 if expected_ids is not None:assert {(r['trial'],r['source_trial'],r['key_trial']) for r in rows}==expected_ids
 assert Counter(r['language'] for r in rows)=={'en':128,'fi':128}
 for r in rows:
  assert sum(r['lags'])==r['S2'] and sum(r['lags'][:8])==r['early'] and len(r['lags'])==len(r['opportunities'])==32
  assert all(0<=a<=b for a,b in zip(r['lags'],r['opportunities']))
  cs=[Counter({int(a):v for a,v in c.items()}) for c in r['counts']]; ns=[sum(c.values()) for c in cs];n=sum(ns)
  assert n==r['n'] and len(cs)==9 and n>0 and r['nchar']==1027
  pooled=sum(cs,Counter()); b=Fraction(83*sum(v*v for v in pooled.values())-n*n,n)
  cross=sum(cs[i][a]*cs[j][a] for i in range(9) for j in range(i+1,9) for a in range(83))
  c6=Fraction(166*cross-2*sum(ns[i]*ns[j] for i in range(9) for j in range(i+1,9)),n)
  x={'b':Fraction(r['b']),'C6':Fraction(r['C6']),'S2':r['S2'],'early':r['early']};assert (x['b'],x['C6'])==(b,c6) and r['onset']==onset(x)
  corner=b>=Fraction(110904,1000) and 0<r['S2']<=66
  assert r['E8_only']==(r['S2']>0 and 1000*r['early']<=227*r['S2'])
  assert r['sensitivity_15_66']==(corner and 66*r['early']<=15*r['S2'])
  g=r['graph'];hits={f:g[f]>=t for f,t in zip(FIELDS,LIMITS)};hits['closures']=g['closure_status']!='UNKNOWN' and g['closures']>=69;hits['triangle_agreements']=hits['triangle_agreements'] and g['triangle_failures']==0
  assert r['hits']==hits and g['closures']==len(g['closure_certificates'])
  assert g['closure_status'] in ('EXACT','AT_LEAST','UNKNOWN')
  assert (g['closure_status']=='AT_LEAST')==(g['closures']>=69)
  assert g['passages']==len(r['passages'])
 return True

def analysis(rows):
 cooked=[{**r,**r['hits'],'b':Fraction(r['b']),'C6':Fraction(r['C6'])} for r in rows];tests=inference(cooked); summaries={};tables={};intersections={};sensitivity={};veto={}
 for lang in ('en','fi','pooled'):
  sub=[r for r in cooked if lang=='pooled' or r['language']==lang]
  tables[lang]={};summaries[lang]={};intersections[lang]={};sensitivity[lang]={'n':len(sub),'onset':sum(r['onset'] for r in sub),'E8_only':sum(r['E8_only'] for r in sub),'sensitivity_15_66':sum(r['sensitivity_15_66'] for r in sub)};veto[lang]={}
  for flag in (True,False):
   part=[r for r in sub if r['onset']==flag];label=str(flag).lower();intersections[lang][label]=sum(all(r['hits'].values()) for r in part)
   veto[lang][label]={'closures_unknown':sum(r['graph']['closure_status']=='UNKNOWN' for r in part),'triangle_veto':sum(r['graph']['triangle_failures']>0 for r in part)}
  for f in FIELDS[:6]:
   groups=[[r for r in sub if r['onset']==v] for v in (True,False)];cells=[[sum(r[f] for r in group),sum(not r[f] for r in group)] for group in groups]
   diff=Fraction(cells[0][0],len(groups[0]))-Fraction(cells[1][0],len(groups[1])) if all(groups) else None
   tables[lang][f]={'onset_hit_miss':cells[0],'nononset_hit_miss':cells[1],'risk_difference':str(diff) if diff is not None else None}
  for f in FIELDS[6:]:
   summaries[lang][f]={}
   for flag in (True,False):
    vals=sorted(r[f] for r in sub if r['onset']==flag)
    summaries[lang][f][str(flag).lower()]={'n':len(vals),'min':str(vals[0]) if vals else None,'median':str(Fraction(statistics.median(vals))) if vals else None,'max':str(vals[-1]) if vals else None}
 return {'tables':tables,'scalar_distributions':summaries,'all_hit_intersection':intersections,'E8_sensitivity':sensitivity,'unknown_and_veto':veto,'tests':tests,'holm_order':sorted(FIELDS,key=lambda f:(Fraction(tests[f]['p']),FIELDS.index(f))),'books':dict(sorted(Counter(str(r['book'])+':'+r['language'] for r in rows).items())),'identity_counts':{k:len({r[k] for r in rows}) for k in ('trial','source_trial','key_trial','source_hash','key_hash','cipher_hash')}}

def report(a):
 out=['# Independent TB3 association census','',f"Packets {sum(x['n'] for k,x in a['E8_sensitivity'].items() if k!='pooled')}; primary onsets {a['E8_sensitivity']['pooled']['onset']}.",'','| Floor | Onset hit/miss | Other hit/miss |','|---|---:|---:|']
 for f in FIELDS[:6]:
  t=a['tables']['pooled'][f];out.append(f"| {f} | {t['onset_hit_miss']} | {t['nononset_hit_miss']} |")
 out+=['','| Test | exact p | Holm | reject |','|---|---:|---:|---:|']
 for f in FIELDS:
  t=a['tests'][f];out.append(f"| {f} | {t['p']} | {t['holm']} | {t['reject']} |")
 return '\n'.join(out)+'\n'

def run(outdir):
 out=Path(outdir);out.mkdir(parents=True,exist_ok=False);packets=inputs();rows=[]
 for i,q in enumerate(packets):
  rows.append(compute(q))
  if (i+1)%32==0: print('packets',i+1,flush=True)
 validate(rows,{identify(q) for q in packets})
 (out/'rows.jsonl').write_bytes(b''.join(encode(r) for r in rows));a=analysis(rows);save(out/'aggregate.json',a);(out/'report.md').write_text(report(a));
 return rows,a
if __name__=='__main__':run(sys.argv[1])
