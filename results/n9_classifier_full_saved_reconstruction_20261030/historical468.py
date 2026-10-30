"""Post-seal shared-metadata selectors and comparison; never opens answer packets."""
import hashlib,json,pathlib,re,sys,os
from fractions import Fraction
from engine468 import analyse,grading
R=pathlib.Path(os.environ.get('N9_468_DEST',pathlib.Path(__file__).resolve().parent)).resolve()
P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane5/results/ciphertext_only_n9_v4_20261030')
TAGS={str(t) for t in [289100001,289100003,289100005,289100007,*range(349200000,349200008),*range(349300000,349300008)]}
# Only scalar diagnostic metadata; never select key, text, ciphertext, or answer fields.
PAT=re.compile(r'(discover|plant.*(mass|posterior)|(?:mass|posterior).*plant|distance|accuracy|certificate|equivalen|reencrypt|reversal|reverse|label|miss|success|pipeline|timeout|reject|agreement|lower|upper|delta|seed_sd|bootstrap|centre|center|hash|draws)',re.I)
DENY=re.compile(r'(plaintext|ciphertext|(?:^|_)key(?:_|$)|answer|(?:^|_)text(?:_|$)|source_text)',re.I)
def fields(obj):
 out={}
 def visit(x,path,tag=None):
  if isinstance(x,dict):
   local=tag
   for k,v in x.items():
    if str(k) in TAGS: local=str(k);break
    if k in ('tag','id','packet','packet_tag') and str(v) in TAGS:local=str(v);break
   for k,v in x.items():
    subtag=str(k) if str(k) in TAGS else local
    visit(v,path+[str(k)],subtag)
  elif isinstance(x,list):
   for i,v in enumerate(x):visit(v,path+[str(i)],tag)
  elif tag is not None and isinstance(x,(str,int,float,bool,type(None))):
   name='.'.join(path);tail=path[-1]
   if PAT.search(name) and not DENY.search(name) and not ('plant' in name.lower() and 'hash' in name.lower()) and (not isinstance(x,str) or len(x)<=128):out.setdefault(tag,[]).append({'path':name,'value':x})
 visit(obj,[])
 return out
def select(rows):
 groups={'discovered':[],'conditional':[],'posterior':[],'distance':[],'certificate':[],'reversal':[],'label':[]}
 for row in rows:
  path=row['path'].lower();v=row['value'];leaf=path.rsplit('.',1)[-1]
  if 'plant' in path and 'discover' in path and isinstance(v,bool):groups['discovered'].append(v)
  if 'plant' in path and ('mass' in path) and 'posterior' not in path and isinstance(v,(str,int,float)) and not isinstance(v,bool):
   try:Fraction(str(v));groups['conditional'].append(v)
   except (ValueError,ZeroDivisionError):pass
  if 'plant' in path and 'posterior' in path and isinstance(v,(str,int,float)) and not isinstance(v,bool):
   try:Fraction(str(v));groups['posterior'].append(v)
   except (ValueError,ZeroDivisionError):pass
  if 'distance' in leaf and isinstance(v,(int,float)) and not isinstance(v,bool):groups['distance'].append(v)
  if ('certificate' in path or 'equivalen' in path) and isinstance(v,bool):groups['certificate'].append(v)
  if ('reversal' in path or 'reverse' in path) and isinstance(v,bool):groups['reversal'].append(v)
  if ('label' in leaf or leaf=='miss') and isinstance(v,str) and v in ('DISCOVERY','NOISE','STABLE-INFORMATION','INFORMATION','UNRESOLVED','SUCCESS'):groups['label'].append(v)
 def unique(vals):
  vals=list(dict.fromkeys(vals));return vals[0] if len(vals)==1 else None
 meta={k:unique(v) for k,v in groups.items()}
 meta['success']= (meta['distance']<=9 and meta['certificate'] is True) if meta['distance'] is not None and meta['certificate'] is not None else None
 return meta,groups

def extract():
 # Only closed, published tables, not the evaluator or private answers.
 paths=[P/'STAGE2.json',P/'DEVELOPMENT.json',P/'RUNG.json',pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane15/results/n9_miss_bootstrap_independent_rebuild_20261030')/'MEASUREMENTS.json',pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane15/results/n9_miss_bootstrap_independent_rebuild_20261030')/'COMPARISON.json']
 out={}
 for p in paths:
  data=json.loads(p.read_text());out[str(p.name)]=fields(data)
 return out

def main():
 seal=R/'POOL_SEAL.json'
 if not seal.exists():raise SystemExit('pool seal required')
 historical=extract(); (R/'generated'/'historical_selected.json').write_text(json.dumps(historical,sort_keys=True,indent=2)+'\n')
 output={}
 for tag in sorted(TAGS):
  ep=R/'generated'/'exports'/f'{tag}.json';pp=R/'generated'/'pools'/f'{tag}.json'
  if not ep.exists() or not pp.exists():output[tag]={'status':'missing reconstructed packet'};continue
  packet=json.loads(ep.read_text());summary,p=analyse(packet,476)
  group=packet['group'];table={'miss':'STAGE2.json','dev':'DEVELOPMENT.json','rung':'RUNG.json'}[group]
  rows=historical.get(table,{}).get(tag,[]);meta,groups=select(rows)
  result=grading(p,meta,summary);output[tag]={'shared_metadata':meta,'metadata_candidates':groups,'grading':result,'producer_fields':rows,'prior423_fields':historical.get('MEASUREMENTS.json',{}).get(tag,[]),'prior423_comparison_fields':historical.get('COMPARISON.json',{}).get(tag,[])}
 path=R/'generated'/'comparison.json';path.write_text(json.dumps(output,sort_keys=True,indent=2)+'\n');print('comparison',hashlib.sha256(path.read_bytes()).hexdigest())
if __name__=='__main__':main()
