"""Restore public source bodies and regenerate exact synthetic TCWIDE inputs.

Default mode checks committed input/answer hashes, without reading retained
answers or running a solver. --refit replays every declared production call
under the same inclusive launcher; wall-clock soft stopping is not bit-stable.
"""
from wd1259_common import *
import urllib.request,html

def restore():
 for x in read(R/'PINS1259.json')['pins']:
  b=subprocess.check_output(['git','show',x['commit']+':'+x['original']]);assert sha(b)==x['sha256'];dest=ROOT/x['local']['path'];dest.parent.mkdir(parents=True,exist_ok=True)
  if dest.exists():assert sha(dest.read_bytes())==x['sha256']
  else:dest.write_bytes(b)
 for b in read(R/'SOURCES1259.json')['books']:
  bp=ROOT/b['body']['path']
  if bp.exists():assert pin(bp)==b['body'];continue
  raw=urllib.request.urlopen(urllib.request.Request(b['url'],headers={'User-Agent':'NoitaEyePuzzle public prose input replay'}),timeout=30).read();s=raw.decode('utf-8-sig')
  if b['language']=='EN':
   lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi;ps=[v for v in re.split(r'\n\s*\n',s[lo.end():hi.start()])if len(v)>200 and len(v.split())>35]
  else:
   ps=[html.unescape(re.sub('<[^>]+>','',v)).strip()for v in re.findall(r'<p\b[^>]*>(.*?)</p>',s,re.S)];ps=[v for v in ps if len(v)>160 and len(v.split())>25]
  write(bp,ps);assert pin(bp)==b['body'],'PUBLIC_SOURCE_BODY_CHANGED '+b['id']

def main():
 clock('scientific_input_regeneration',True);restore()
 from wd1259_puzzle import plant,model
 rows=[];cases_all=[]
 for cp in sorted(R.glob('INPUTS_width*.json'))+sorted(R.glob('INPUTS_cohort*.json')):
  cases=read(cp)['cases'];regen={};packets=[]
  for c in cases:
   if c['type']!='plant':continue
   p,a=plant(c['language'],c['seed'],c['support'],600,role='cohort'if cp.stem.startswith('INPUTS_cohort')else'pilot');ip=G/'replay'/(c['tag']+'.json');ap=G/'replay'/(c['tag']+'.answer.json');write(ip,p);write(ap,a);assert pin(ip)['sha256']==c['input']['sha256'];assert pin(ap)['sha256']==c['answer']['sha256'];regen[c['input']['path']]=p;packets.append(p);rows.append(dict(tag=c['tag'],input_hash_matches=True,regenerated_answer_hash_matches=True))
  for c in cases:
   if c['type']=='plant':continue
   if c['type']=='shuffle':
    ref=regen[c['reference']['path']];text=[r[:]for r in ref['crib']];rng=random.Random(c['seed'])
    for rr in text:rng.shuffle(rr)
    p=dict(ref,crib=text,copies=[])
   elif c['type']=='null':p,cert=model.matched_null(packets[0 if c['tag'].endswith('null0')else 2],c['seed'])
   else:raise AssertionError(c['type'])
   ip=G/'replay'/(c['tag']+'.json');write(ip,p);assert pin(ip)['sha256']==c['input']['sha256'];rows.append(dict(tag=c['tag'],input_hash_matches=True))
  cases_all+=cases
 for r in read(R/'ROUNDTRIPS1259.json')['rows']:
  i=int(r['tag'].removeprefix('roundtrip'));p,a=plant('EN'if i<5 else'FI',1259000001000+i,[4,8,16,24,32][i%5],30,supplied=True);path=G/'replay'/(r['tag']+'.json');write(path,p);assert pin(path)['sha256']==r['input']['sha256']
 dump('REGENERATED_INPUTS1259',dict(utc=utc(),status='PASS',rows=rows,known_roundtrips=10,no_retained_answers_read=True,no_solver_run='--refit'not in sys.argv,scope='Exact scientific inputs and generated answer hashes; original public fetch snapshots and obsolete accounting placeholders remain preserved by manifest, not refetched bit-for-bit.'))
 if '--refit'in sys.argv:
  for c in cases_all:launch('refit_'+c['tag'],read(G/'replay'/(c['tag']+'.json')))
 print('INPUT_REGENERATION_PASS',len(rows),'plus10known',flush=True)
if __name__=='__main__':main()
