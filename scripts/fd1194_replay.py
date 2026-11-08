"""Independent inverse-card-position replay of every returned puzzle key."""
from fd1194_common import *
from fd1194_sources import source_packet
from fd1194_model import draw

def physical(m,key,ct,expected=None):
 n=m['n'];sig=key['sigma'];rho=key['readers'];h=key['h']
 assert sorted(sig)==list(range(n));assert len(rho)==m['A']and len(set(rho))==m['A']and set(rho)<=set(m['pool']);assert len(h)==m['C']and all(0<=v<m['K']for v in h)
 inverse_actions=[]
 for u in m['actions']:
  assert sorted(u)==list(range(n));iv=[0]*n
  for dest,src in enumerate(u):iv[src]=dest
  inverse_actions.append(iv)
 reader_inverse={r:a for a,r in enumerate(rho)};all_pt=[];cells=0
 for b,row in enumerate(ct):
  positions=[0]*n
  for pos,g in enumerate(sig):positions[g]=pos
  pt=[]
  for t,g in enumerate(row):
   if positions[g]not in reader_inverse:return None
   a=reader_inverse[positions[g]];pt.append(a);cells+=1
   if expected is not None:assert a==expected[b][t]
   if t>=m['frozen']:
    iv=inverse_actions[h[m['classes'][a]]];positions=[iv[pos]for pos in positions]
  all_pt.append(pt)
 return all_pt

def main():
 clock('stage6_replay_start');returned=0;enumerated=0;cells=0;mutants=0;seals=0;complete=0
 for sp in sorted(R.glob('SEAL_*.json')):
  rec=read(sp);assert pin(ROOT/rec['input']['path'])==rec['input']
  if rec['output']is None:continue
  assert pin(ROOT/rec['output']['path'])==rec['output'];assert pin(ROOT/rec['monitor']['path'])==rec['monitor'];x=read(ROOT/rec['input']['path']);o=read(ROOT/rec['output']['path']);m=x['model'];ct=x['ct'];seals+=1
  for w in o.get('witnesses',[]):
   if x.get('mutant'):
    try:physical(m,w['key'],ct,w['plaintext'])
    except AssertionError:mutants+=1;continue
    raise AssertionError('Invalid mutant key unexpectedly passed independent physical replay')
   assert physical(m,w['key'],ct,w['plaintext'])==w['plaintext'];returned+=1;cells+=sum(map(len,ct));complete+=sum(map(len,ct))==1027
   if x.get('crib'):assert all(c<0 or a==c for r,s in zip(w['plaintext'],x['crib'])for a,c in zip(r,s))
  for text in o.get('keysets',[]):
   sig,rho,h=json.loads(text);key=dict(sigma=sig,readers=rho,h=h);pt=physical(m,key,ct);assert pt is not None
   if x.get('crib'):assert all(c<0 or a==c for r,s in zip(pt,x['crib'])for a,c in zip(r,s))
   enumerated+=1;cells+=sum(map(len,ct))
 extra=[]
 for p in sorted(G.glob('outputs/onecell_*.json'))+sorted(G.glob('outputs/gate_symmetry_*.json')):
  a=read(p);assert physical(a['model'],a['key'],a['ct'],a['plaintext'])==a['plaintext'];extra.append(pin(p));cells+=sum(map(len,a['ct']))
 regeneration=[]
 for p in sorted((G/'answers').glob('*.json')):
  a=read(p)
  if 'source_seed'not in a:continue
  pt,prov=source_packet(a['language'],a['source_seed']);assert pt==a['plaintext'];assert json.dumps(prov,sort_keys=True)==json.dumps(a['provenance'],sort_keys=True);assert draw(a['model'],a['key_seed'])==a['key'];assert physical(a['model'],a['key'],a['ct'],pt)==pt
  regeneration.append(dict(answer=pin(p),cells=sum(map(len,pt))))
 # Recount every current census decision from its sealed feature arrays.
 import numpy as np
 from fd1194_profile import design
 from fd1194_model import encode
 target=np.array([50,3,8,12,16,9,2,28,22,4,29,17]);recount=0;independent_profiles=0
 for di,row in enumerate(read(R/'SELECTION1194_V2.json')['rows']):
  for li,lang in enumerate(('EN','FI')):
   a=read(G/f'outputs/census_v2_{row["name"]}_{lang}.json');vv=np.asarray(a['features']);lo=np.quantile(vv,.025,axis=0,method='inverted_cdf');hi=np.quantile(vv,.975,axis=0,method='inverted_cdf');compatible=bool(np.all((lo<=target)&(target<=hi)));joint=int((np.all((lo<=vv)&(vv<=hi),axis=1)&np.array(a['mask'])).sum())if compatible else 0
   assert joint==row['languages'][lang]['joint'];assert sum(a['mask'])==row['languages'][lang]['mask'];assert [list(x)for x in zip(lo.tolist(),hi.tolist())]==row['languages'][lang]['bands'];recount+=len(vv)
   m=read(R/'DESIGN_FREEZE1194_V2.json')['designs'][di];seed=1194600000+di*10000+li*1000;pt,_=source_packet(lang,seed);key=draw(m,1194800000+di*10000+li*1000);ct=encode(m,key,[r[:49]for r in pt]);assert physical(m,key,ct,[r[:49]for r in pt])is not None
   counts=[0]*12
   for i,j,t,d in design():
    if ct[i][t]!=ct[j][t]:continue
    counts[0]+=1;bi=next(k for k,(low,high)in enumerate([(1,4),(5,8),(9,16),(17,24),(25,36),(37,48)])if low<=d<=high);counts[1+bi]+=1;counts[7+(i%2!=j%2)]+=1;counts[9+(0 if j<3 else 1 if i>=3 else 2)]+=1
   assert counts==a['features'][0];assert([u==v for u,v in zip(ct[0],ct[1])]==MASK)==a['mask'][0];independent_profiles+=1
 pins=[]
 for filename,field in [('PINS1194.json','pins'),('DECODER_FREEZE1194.json','code')]:
  for p in read(R/filename)[field]:assert pin(ROOT/p['path'])==p;pins.append(p)
 for filename in ['DESIGN_FREEZE1194.json','DESIGN_FREEZE1194_V2.json']:
  f=read(R/filename)
  for field in ['model','source','profile','scoring','old_rule']:assert pin(ROOT/f[field]['path'])==f[field];pins.append(f[field])
 monitors=[read(p)for p in (G/'logs').glob('*.monitor.json')];assert all(m['reaped']and m['max_consecutive_faults']==0 for m in monitors)
 write(R/'REPLAY1194.json',dict(status='PASS',method='Independent card-to-physical-position updates using inverse public actions; no sparse rotation, trie merge, CP-SAT channels or production encrypter.',returned_keys=returned,full_returned_keys=complete,enumerated_keys=enumerated,emitted_cells=cells,intentional_mutants_rejected=mutants,sealed_outputs_checked=seals,extra_equivalence_certificates=extra,regenerated_plants=len(regeneration),regeneration_manifest=regeneration,census_decisions_recounted=recount,independently_reencoded_profile_packets=independent_profiles,frozen_pins_checked=len(pins)))
 write(R/'RESOURCES1194.json',dict(children=len(monitors),all_reaped=all(m['reaped']for m in monitors),max_peak_rss_bytes=max(m['peak_rss_bytes']for m in monitors),monitor_faults=sum(m['max_consecutive_faults']for m in monitors),reasons=dict(collections.Counter(m['reason']for m in monitors)),workers_limit=2,library_threads=1,memory_cap_bytes=6*1024**3,scope='Only owned direct child PIDs inspected with libproc and reaped bywait4; no ps/top.'))
 clock('stage6_replay_complete')
if __name__=='__main__':main()
