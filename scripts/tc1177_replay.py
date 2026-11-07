"""Independent physical replay of every returned puzzle key, original input only."""
from tc1177_common import *

def physical(pt,key,sigma,alphabet):
 assert len(key)==19 and all(len(k)==2 and 0<=k[0]<64 and 0<=k[1]<83 for k in key);assert sorted(sigma)==list(range(83))
 charts=[]
 for b in range(9):
  exponent=2*b+1
  while math.gcd(exponent,82)!=1:exponent+=1
  charts.append(list(range(83))if b==0 else[(pow((q+3*b)%83,exponent,83)+b*b)%83 for q in range(83)])
 out=[]
 for b,row in enumerate(pt):
  emitted=[]
  for t,a in enumerate(row):
   assert 0<=a<alphabet;clock=t if t<49 else t-ALIGN[b];k,w=key[clock%19];x=pow(a+1,5,83)
   if x<64:
    values=[(x//(2**j))%2 for j in range(6)];new=[]
    for j in range(6):new.append(values[j]^(((k//(2**j))%2)*math.prod(values[:j])))
    x=sum(v*2**j for j,v in enumerate(new))
   x=(x+w)%83
   if t>=49:x=charts[b][x]
   emitted.append(sigma[x])
  out.append(emitted)
 return out

def main():
 rows=[];chars=0
 for p in sorted((G/'outputs').glob('*.json')):
  z=read(p)
  if z.get('status')!='SAT'or not all(k in z for k in('key','sigma','plaintext')):continue
  ip=G/'inputs'/p.name
  assert ip.exists(),('Returned key missing original input',p)
  spec=read(ip);ct=spec.get('ct');assert ct is not None,ip;alphabet=z.get('alphabet',30 if 'gate_30_'in p.name or p.name=='K30.json'else 27);got=physical(z['plaintext'],z['key'],z['sigma'],alphabet);assert got==ct,('REENCRYPTION_FAILURE',p)
  n=sum(map(len,ct));chars+=n;rows.append(dict(output=pin(p),input=pin(ip),alphabet=alphabet,cells=n,exact_reencryption=True))
 planted=[]
 for p in sorted((G/'answers').glob('plant_*.json')):
  ans=read(p);seed=int(p.stem.split('_')[-1]);alphabet=30 if 1177420000<=seed<1177420004 else 27
  assert physical(ans['plaintext'],ans['key'],ans['sigma'],alphabet)==ans['ciphertext'],('PLANT_REPLAY_FAILURE',p)
  planted.append(dict(answer=pin(p),alphabet=alphabet,cells=sum(map(len,ans['ciphertext'])),exact_reencryption=True))
 write(R/'REPLAY1177.json',dict(status='PASS',returned_keys=len(rows),characters=chars,rows=rows,generated_plant_keys=len(planted),generated_plant_characters=sum(r['cells']for r in planted),generated_plants=planted,method='Independent explicit input-bit polynomial, bank exponent, body chart and naming; every complete returned key checked against its archived original input packet.'))
 # Preserve every original pin and frozen setting. No protected source is read.
 for p in read(R/'PINS1177.json')['files']:assert pin(ROOT/p['path'])==p
 for p in read(R/'FREEZE1177M.json')['code']:assert pin(ROOT/p['path'])==p
 write(R/'PRESERVATION1177.json',dict(status='PASS',historical_pins_unchanged=True,initial_menu_code_unchanged=True))
 metadata()
 print(canon(dict(replay='PASS',keys=len(rows),characters=chars)),flush=True)

def metadata():
 monitors=[read(p)for p in(G/'logs').glob('*.monitor.json')];assert all(m['reaped']for m in monitors)
 write(R/'RESOURCE_AUDIT1177.json',dict(children=len(monitors),all_reaped=True,peak_rss_bytes=max([m['peak_rss_bytes']for m in monitors]or[0]),reasons=dict(collections.Counter(m['reason']for m in monitors)),workers=1,threads=1,memory_cap_bytes=6*1024**3,scope='Direct owned children only; resource preflights separately have intentional1GiB limits. Long job observed read-only, never altered.'))
 files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and p.name!='.gitignore'and not p.name.startswith('checkpoint_')];write(R/'GENERATED_MANIFEST1177.json',dict(files=files,total_bytes=sum(p['bytes']for p in files),bulk_ignored=True,dependencies='Python3.12,numpy,OR-Tools,clang++17,libproc; existing venv only, no installation.',replay_command=PY+' -B scripts/tc1177_replay.py',regeneration='Public books: exact URLs/hashes in SOURCES1177. Menu: exact1172pinned FULL_MENU4096/FULL_DECOYS4096. New engine: clang++ -O3 -std=c++17 -dynamiclib scripts/tc1177_engine.cpp -o generated/tc1177/engine.dylib. Each numerical output: original JSON in generated/tc1177/inputs passed to its matching tc1177 script under600/120caps. Source plants: tc1177_build[30].py with recorded book/seed before decoding; all public source normalization/source/null seeds preserved. Eye packet imported once from public derived messages; subsequent access only owned cache under frozen permission.'))

if __name__=='__main__':main()
