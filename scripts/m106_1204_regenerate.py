"""Rebuild sealed synthetic inputs in a NEW ignored folder, never rerun a solver.

Usage: python scripts/m106_1204_regenerate.py --out generated/m106_1204/replay_exports/verification1
Add --profiles to reproduce the two main200-per-language censuses. This is exposed
verification, no gate credit. No Eye input, historical answer, or scheduler access.
"""
from m106_1204_models import *
import argparse,urllib.request,html

def main():
 worker_policy('exposed_synthetic_regeneration')
 ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--profiles',action='store_true');ap.add_argument('--replacement',action='store_true');a=ap.parse_args();out=a.out.resolve();assert out.is_relative_to(G)and out!=G;out.mkdir(parents=True,exist_ok=False);(out/'.gitignore').write_text('*\n');(out/'books').mkdir();sources=read(R/'SOURCES1204.json');rebuilt=[]
 for x in sources['books']:
  dst=out/f'books/PG{x["book"]}.body.txt';src=ROOT/x['body']['path']
  if src.exists():assert pin(src)==x['body'];shutil.copyfile(src,dst)
  else:
   raw=urllib.request.urlopen(x['url'],timeout=45).read().decode('utf-8-sig');lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw);hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert lo and hi;dst.write_text(raw[lo.end():hi.start()])
  assert pin(dst)['sha256']==x['body']['sha256'],('PUBLIC_BODY_CHANGED',x['book']);rebuilt.append(x|dict(body=pin(dst)))
 write(out/'SOURCES1204.json',dict(books=rebuilt))
 # Redirect only the copied-source module's metadata root. Historical task
 # files remain unchanged, and normalized prose never enters the exact solver.
 import m106_1204_sources as srcmod
 srcmod.R=out
 cfg=next(d for d in read(R/'DESIGNS1204_R2.json')['designs']if d['name']=='PFXCOUNT7');rows=[]
 for tag,seed,rung in [('pilot_PFXCOUNT7_R',1204300000,'R'),('pilot_PFXCOUNT7_C12',1204310000,'C12')]:
  seal=R/f'INPUT_SEAL_{tag}.json'
  if not seal.exists():continue
  if not all((R/f'SEAL_{tag}_{l}.json').exists()for l in('EN','FI')):
   rows.append(dict(tag=tag,status='DEFERRED_UNSEALED_PAIR',answers_not_regenerated=True));continue
  sealed=read(seal)
  for li,l in enumerate(('EN','FI')):
   book=next(x['book']for x in sources['books']if x['language']==l and x['role']=='pilot');pt,prov=srcmod.source_packet(l,seed+li,book=book);k,s=draw(seed+li+9000000,cfg);ct=encode(cfg,k,s,pt);assert replay(cfg,k,s,pt)==ct;answer=dict(key=k,sigma=s,plaintext=pt,ciphertext=ct,provenance=prov,language=l,book=book);spec=dict(config=cfg,ct=ct)
   if rung!='R':spec['crib']=[r[:int(rung[1:])]for r in pt]
   ip=out/f'{tag}_{l}_export.json';bp=out/f'{tag}_{l}_answer.json';write(ip,spec);write(bp,answer)
   assert pin(ip)['sha256']==sealed['inputs'][li]['sha256'];assert pin(bp)['sha256']==sealed['answers'][li]['sha256'];rows.append(dict(tag=tag,language=l,input=pin(ip),answer=pin(bp),original_seals_match=True))
 for seal in sorted(R.glob('TAIL_INPUT_SEAL1204_*.json')):
  z=read(seal);seed=z['seed'];l=z['language'];wave=int(seal.stem.rsplit('_',1)[1]);tag=f'tail_R_{wave}_{l}'
  if not(R/f'SEAL_{tag}.json').exists():continue
  book=next(x['book']for x in sources['books']if x['language']==l and x['role']=='pilot');pt,prov=srcmod.source_packet(l,seed,book=book);k,s=draw(seed+9000000,cfg);ct=encode(cfg,k,s,pt);answer=dict(key=k,sigma=s,plaintext=pt,ciphertext=ct,language=l,book=book,provenance=prov);bp=out/f'{tag}_answer.json';ip=out/f'{tag}_export.json';write(bp,answer);write(ip,dict(config=cfg,ct=ct));assert pin(bp)['sha256']==z['answer']['sha256'];assert pin(ip)['sha256']==read(R/f'SEAL_{tag}.json')['input']['sha256'];rows.append(dict(tag=tag,input=pin(ip),answer=pin(bp),original_seals_match=True))
 if a.profiles:
  from m106_1204_admission import feats,mask
  for rnd in(1,2):
   ds=read(R/('DESIGNS1204.json'if rnd==1 else'DESIGNS1204_R2.json'))['designs']
   for di,d in enumerate(ds):
    for li,l in enumerate(('EN','FI')):
     books=[x['book']for x in sources['books']if x['language']==l and x['role']=='panel'];vv=[];mm=[];forks=[]
     for i in range(200):
      seed=1204100000+(rnd-1)*100000+di*2000+li*500+i;pt,_=srcmod.source_packet(l,seed,book=books[i%2]);k,s=draw(seed+9000000,d);ct=encode(d,k,s,pt);vv.append(feats(ct));mm.append(mask(ct))
      from m106_1204_stat import geometry
      _,ff,_=geometry();forks.append(all(next(t for t,(x,y)in enumerate(zip(ct[b],ct[c]))if x!=y)==f for(b,c),f in ff.items()))
     p=out/f'joint_r{rnd}_{d["name"]}_{l}.json';write(p,dict(features=vv,mask=mm,forks=forks));adm=read(R/f'ADMISSION1204_R{rnd}.json');expected=next(x for x in adm['rows']if x['name']==d['name'])['languages'][l]['bulk']['sha256'];assert pin(p)['sha256']==expected;rows.append(dict(profile=pin(p),original_arrays_match=True))
 if a.replacement:
  from m106_1204_admission import feats,mask
  from m106_1204_stat import geometry
  _,ff,_=geometry()
  v2=read(R/'SOURCES1204_V2.json');sub=out/'replacement';sub.mkdir();(sub/'books').mkdir();bb=[]
  for x in v2['books']:
   dst=sub/'books'/(str(x['book']).replace(':','_')+'.body.txt');src=ROOT/x['body']['path']
   if src.exists():assert pin(src)==x['body'];shutil.copyfile(src,dst)
   else:
    raw=urllib.request.urlopen(x['url'],timeout=45).read()
    if str(x['book']).startswith('RB:'):
     try:s=raw.decode('utf-8-sig')
     except UnicodeDecodeError:s=raw.decode('latin1')
     dst.write_text(html.unescape(re.sub('<[^>]+>',' ',s)))
    else:
     s=raw.decode('utf-8-sig');lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi;dst.write_text(s[lo.end():hi.start()])
   assert pin(dst)['sha256']==x['body']['sha256'];bb.append(x|dict(body=pin(dst)))
  write(sub/'SOURCES1204.json',dict(books=bb));srcmod.R=sub;srcmod.Corpus.cache_clear();replacement=read(R/'REPLACEMENT_ADMISSION1204.json');ds=read(R/'DESIGNS1204.json')['designs']+read(R/'DESIGNS1204_R2.json')['designs']
  for di,d in enumerate(ds):
   for li,l in enumerate(('EN','FI')):
    books=[x['book']for x in bb if x['language']==l and x['role']=='panel'];vv=[];mm=[];forks=[]
    for i in range(200):
     seed=1204730000+di*2000+li*500+i;pt,_=srcmod.source_packet(l,seed,book=books[i%2]);k,s=draw(seed+9000000,d);ct=encode(d,k,s,pt)
     if i==0:assert replay(d,k,s,pt)==ct
     vv.append(feats(ct));mm.append(mask(ct));forks.append(all(next(t for t,(x,y)in enumerate(zip(ct[b],ct[c]))if x!=y)==f for(b,c),f in ff.items()))
    p=sub/f'joint_r1_{d["name"]}_{l}.json';write(p,dict(features=vv,mask=mm,forks=forks));expected=next(x for x in replacement['rows']if x['name']==d['name'])['languages'][l]['bulk']['sha256'];assert pin(p)['sha256']==expected;rows.append(dict(replacement_profile=pin(p),original_arrays_match=True,first_packet_independent_physical_replay=True))
 write(out/'REGENERATION1204.json',dict(utc=utc(),status='PASS',rows=rows,public_sources=rebuilt,solver_calls=0,Eye_reads=0,owner_gate_credit=False));print(json.dumps(dict(status='PASS',records=len(rows),out=str(out))),flush=True)
if __name__=='__main__':main()
