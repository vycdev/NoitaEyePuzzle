"""Seed replay and independent exact certificates; never reads answer files."""
from nm1260_puzzle import *
import urllib.request,html

def restore():
 got=[]
 for x in read(R/'PINS1260.json')['pins']:
  if x.get('commit') and Path(x['path']).name in ('tc1245_common.py','tc1245_model.py','tc1245_sat.py','tc1245_fold.py'):
   dest=G/'frozen'/Path(x['path']).name;b=subprocess.check_output(['git','show',x['commit']+':'+x['path']]);assert sha(b)==x['sha256'];dest.write_bytes(b)
 for b in read(R/'SOURCES1260.json')['books']:
  bp=ROOT/b['body']['path']
  if bp.exists():assert pin(bp)==b['body'];continue
  raw=urllib.request.urlopen(urllib.request.Request(b['url'],headers={'User-Agent':'NoitaEyePuzzle synthetic source replay'}),timeout=30).read();rp=G/'books'/('restore_'+sha(b['id'].encode())[:12]+'.raw');rp.write_bytes(raw);s=raw.decode('utf-8-sig')
  if b['language']=='EN':
   lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi;ps=[v for v in re.split(r'\n\s*\n',s[lo.end():hi.start()]) if len(v)>200 and len(v.split())>35]
  else:
   ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',s,re.S)];ps=[v for v in ps if len(v)>160 and len(v.split())>25]
  out=G/'replay'/('body_'+sha(b['id'].encode())[:12]+'.json');write(out,ps);assert pin(out)['sha256']==b['body']['sha256'],'PUBLIC_BODY_CHANGED '+b['id'];bp.write_bytes(out.read_bytes());got.append(b['id'])
 return got


def main():
 event('REPLAY_CLOCK1260',dict(stage='input_only_replay',scope='No search; deadline-independent input/certificate audit'));fetched=restore() if '--fetch-sources' in sys.argv else [];rows=[];replayed={}
 for i in range(10):
  p,a=plant('EN' if i<5 else 'FI',1260000001000+i,0,30,'K');tag=f'roundtrip{i}';write(G/'replay'/(tag+'.json'),p);assert pin(G/'replay'/(tag+'.json'))['sha256']==pin(G/'inputs'/(tag+'.json'))['sha256'];rows.append(tag)
 for k in (1,4,8):
  for i,lang in enumerate(('EN','FI')):
   tag=f'control_k{k}_{lang}';ip=G/'inputs'/(tag+'.json')
   if not ip.exists():continue
   p,a=plant(lang,1260000003000+k*10+i,k,600);write(G/'replay'/(tag+'.json'),p);assert pin(G/'replay'/(tag+'.json'))['sha256']==pin(ip)['sha256'];rows.append(tag)
 p0,ans=plant('EN',1260000001000,0,30,'K');bad=[z[:] for z in p0['ciphertext']];bad[0][0]=next(x for x in range(83) if x not in (bad[0][0],bad[0][1]));post=[];rs=model.banks(83,27)
 for text in ans['plaintext']:
  deck=[ans['q'].index(v) for v in range(83)];rr=[]
  for x in text:
   deck=deck[1:]+deck[:1]
   for u,v in model.canonical_tape(ans['T'][x]):deck[u],deck[v]=deck[v],deck[u]
   rr.append(deck[rs[x]])
  post.append(rr)
 for tag,ct in [('reset_fault',bad),('timing_fault',post)]:
  write(G/'replay'/(tag+'.json'),dict(p0,ciphertext=ct));assert pin(G/'replay'/(tag+'.json'))['sha256']==pin(G/'inputs'/(tag+'.json'))['sha256'];rows.append(tag)
 for i,(n,a) in enumerate(((6,2),(7,2),(8,2),(6,3))):
  rng=random.Random(1260000002000+i);key=model.uniform_key(1260000002100+i,n,a);text=[[rng.randrange(a) for _ in range(21+i)],[rng.randrange(a) for _ in range(25+i)]];p=dict(n=n,a=a,crib=text,ciphertext=model.physical(text,key['T'],key['q'],n,a),fixed_actions={'0':key['T'][0]},cap=90,copies=[],soft_seconds=20,soft_iterations=240,fold_words=True);tag='tiny'+str(i);write(G/'replay'/(tag+'.json'),p);assert pin(G/'replay'/(tag+'.json'))['sha256']==pin(G/'inputs'/(tag+'.json'))['sha256'];rows.append(tag)
 ip=G/'inputs'/'supplied_names_k26.json'
 if ip.exists():
  historical=ROOT/'generated/rd1256/inputs/pilot26_plant1_FI.json'
  if pin(ip)['sha256']==pin(historical)['sha256']:p=read(historical)
  else:p,_=plant('EN',1260000003900,26,600,'K')
  write(G/'replay'/'supplied_names_k26.json',p);assert pin(G/'replay'/'supplied_names_k26.json')['sha256']==pin(ip)['sha256'];rows.append('supplied_names_k26')
 ip=G/'inputs'/'pinned1256_names_k26.json'
 if ip.exists():
  expected=read(R/'CONTROLS1260.json')['supplied_names_k26']['exact1256input'];src=ROOT/expected['path'];assert pin(src)==expected and pin(ip)['sha256']==pin(src)['sha256'];rows.append('pinned1256_names_k26')
 for rp in sorted(R.glob('INPUTS_*.json')):
  cases=read(rp)['cases'];plants=[]
  for c in cases:
   if c['type']!='plant':continue
   p,a=plant(c['language'],c['seed'],c['k'],600,c.get('rung','T'),c['role']);write(G/'replay'/(c['tag']+'.json'),p);assert pin(G/'replay'/(c['tag']+'.json'))['sha256']==c['input']['sha256'];replayed[c['input']['path']]=p;plants.append(p);rows.append(c['tag'])
  for c in cases:
   if c['type']=='shuffle':
    base=replayed[c['reference']['path']];ct=[r[:] for r in base['crib']];rng=random.Random(c['seed'])
    for r in ct:rng.shuffle(r)
    p=dict(base,crib=ct,copies=[])
   elif c['type']=='null':p,cert=model.matched_null(plants[0 if c['tag'].endswith('null0') else 2],c['seed']);assert cert==read(ROOT/c['certificate']['path'])
   else:continue
   write(G/'replay'/(c['tag']+'.json'),p);assert pin(G/'replay'/(c['tag']+'.json'))['sha256']==c['input']['sha256'];rows.append(c['tag'])
 keys=0
 for op in sorted((G/'outputs').glob('*.json')):
  ip=G/'inputs'/op.name
  if not ip.exists():continue
  out=read(op)
  for key in out.get('keys',[]):model.verify(read(ip),key);keys+=1
 dump('REPLAY1260',dict(utc=utc(),status='PASS',inputs=rows,certificates=keys,no_retained_answer_files_read=True,fetched=fetched));print('REPLAY PASS',len(rows),'inputs',keys,'certificates',flush=True)

if __name__=='__main__':main()
