"""Restore public bodies and reproduce inputs without reading retained answers."""
from rd1256_puzzle import *
import urllib.request,html

def restore():
 got=[]
 for x in read(R/'PINS1256.json')['pins']:
  if x.get('commit') and Path(x['path']).name in ('tc1245_common.py','tc1245_model.py','tc1245_sat.py','tc1245_fold.py'):
   dest=G/'frozen'/Path(x['path']).name;b=subprocess.check_output(['git','show',x['commit']+':'+x['path']]);assert sha(b)==x['sha256'];dest.write_bytes(b)
 for b in read(R/'SOURCES1256.json')['books']:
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
 fetched=restore() if '--fetch-sources' in sys.argv else [];rows=[]
 for cp in sorted(R.glob('INPUTS_*.json')):
  cases=read(cp)['cases'];packets=[];regen={}
  for c in cases:
   if c['type']!='plant':continue
   p,a=plant(c['language'],c['seed'],c['k'],600,c['rung']);ip=G/'replay'/(c['tag']+'.json');ap=G/'replay'/(c['tag']+'.answer.json');write(ip,p);write(ap,a);assert pin(ip)['sha256']==c['input']['sha256'];assert pin(ap)['sha256']==c['answer']['sha256'];packets.append(p);regen[c['input']['path']]=p;rows.append(dict(tag=c['tag'],input_matches=True,regenerated_answer_hash_matches=True))
  for c in cases:
   if c['type']=='shuffle':
    p=regen[c['reference']['path']];text=[z[:] for z in p['crib']];rng=random.Random(c['seed'])
    for row in text:rng.shuffle(row)
    p=dict(p,crib=text,copies=[])
   elif c['type']=='null':
    index=0 if c['tag'].endswith('null0') else 2;p,cert=model.matched_null(packets[index],c['seed']);assert cert==read(ROOT/c['certificate']['path'])
   else:continue
   ip=G/'replay'/(c['tag']+'.json');write(ip,p);assert pin(ip)['sha256']==c['input']['sha256'];rows.append(dict(tag=c['tag'],input_matches=True))
 for i in range(10):
  p,a=plant('EN' if i<5 else 'FI',1256000001000+i,0,30);ip=G/'replay'/f'roundtrip{i}.json';write(ip,p);assert pin(ip)['sha256']==pin(G/'inputs'/f'roundtrip{i}.json')['sha256']
 p,a=plant('EN',1256000001000,0,30);bad=[z[:] for z in p['ciphertext']];bad[0][0]=next(x for x in range(83) if x not in (bad[0][0],bad[0][1]));post=[];rs=model.banks(83,27)
 for text in a['plaintext']:
  deck=[a['q'].index(v) for v in range(83)];rr=[]
  for x in text:
   deck=deck[1:]+deck[:1]
   for u,v in model.canonical_tape(a['T'][x]):deck[u],deck[v]=deck[v],deck[u]
   rr.append(deck[rs[x]])
  post.append(rr)
 for tag,ct in [('reset_fault',bad),('timing_fault',post)]:
  ip=G/'replay'/(tag+'.json');write(ip,dict(p,ciphertext=ct));assert pin(ip)['sha256']==pin(G/'inputs'/(tag+'.json'))['sha256']
 for k in (1,2,4,8):
  for i,lang in enumerate(('EN','FI')):
   p,a=plant(lang,1256000003000+k*10+i,k,600);ip=G/'replay'/f'control_k{k}_{lang}.json';write(ip,p);assert pin(ip)['sha256']==pin(G/'inputs'/f'control_k{k}_{lang}.json')['sha256']
 dump('REPLAY1256',dict(utc=utc(),status='PASS',rows=rows,known_roundtrip_inputs=10,ladder_control_inputs=8,fault_inputs=2,no_retained_answer_files_read=True,fetched=fetched));print('REPLAY PASS',len(rows),'campaign inputs',flush=True)
if __name__=='__main__':main()
