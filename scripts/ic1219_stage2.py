"""Unchanged1216 admission and independently implemented root comparison."""
from ic1219_models import *
from ic1219_root import root,keyroot,copy_arcs,load_packets
from ic1219_sources import source_packet
from ic1219_stat import geometry,eligible
import numpy as np
NAMS,F,E=geometry();CELLS=np.asarray(eligible(9,F,E));AA,BB,TT,DD=CELLS.T
TARGET=np.asarray([50,3,8,12,16,9,2,28,22,4,29,17,18]);ORDER=read(ROOT/'results/marathon108_1216_20261109/ADMISSION_FREEZE1216.json')['features'];MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
COPIES=[(a,ALIGN[a],b,ALIGN[b],34) for group in (range(3),range(3,9)) for a,b in itertools.combinations(group,2)]
# Admission routines are the unchanged rule's pinned implementation. No old
# necessary/root filter is extracted, imported, executed or used as a shortcut.
defs(ROOT/'scripts/ac1217_stage2.py',{'feats','mask','physical_metrics','unary','source_geometry','witness'},globals())

def freeze():
 clock('stage2_freeze');dump('ROOT_FREEZE1219',dict(utc=utc(),root=pin(ROOT/'scripts/ic1219_root.py'),models=pin(ROOT/'scripts/ic1219_models.py'),stage2=pin(ROOT/'scripts/ic1219_stage2.py'),host_freeze=pin(R/'ISOCOPY1219.json'),pins=pin(R/'PINS1219.json'),admission='Exactly1216 bands/counting/unary/joint physical witness;200freshEN+200freshFIper design. Redteam first, before any design run. Then200fresh copied-source controls per admitted design.',redteam='Two unmodified hosts only necessary screening, no pilot/gate/decoder. Compare per-packet statuses with pinnedROOT1216. Any discrepancy explained before continuation; stop if unsound.',selection=read(R/'ISOCOPY1219.json')['selection'],source_seeds=1219200000,root_seeds=1219300000,Eye_access='One disclosed screen cohort: raw sealed Eye plus8parents, no plaintext fitting; not held-out. Prior all-nine target geometry disclosed.'))
 checkpoint('stage2 freeze clean-room root and unchanged admission before Eye screen')

def main():
 clock('stage2_start');assert subprocess.check_output(['git','show','origin/main:results/isocopy_1219_20261109/ROOT_FREEZE1219.json'])==(R/'ROOT_FREEZE1219.json').read_bytes();packets=load_packets();old=read(ROOT/'results/marathon108_1216_20261109/ROOT1216.json');hosts=read(ROOT/'results/marathon108_1216_20261109/HOSTS1216.json')['hosts'];red=[]
 for name in ('BUTTERFLY_EDGE83','SADDLE_REFRACTION83'):
  d=next(x for x in hosts if x['name']==name);expected=next(x for x in old['rows'] if x['name']==name)
  for pname,ct in packets:
   disk('redteam:'+name+':'+pname);r=root(d,ct);alias='Eye_PFXWORD7' if pname=='Eye' else pname;prior=next(x for x in expected['packets'] if x['packet']==alias);agree=r['status']==prior['status'];p=G/f'outputs/redteam_{name}_{pname}.json';write(p,r);red.append(dict(host=name,packet=pname,old_packet=alias,old=prior['status'],new=r['status'],comparison='AGREE' if agree else 'DISAGREE',seconds=r['seconds'],artifact=pin(p)))
 dump('REDTEAM1219',dict(utc=utc(),rows=red,agree=sum(x['comparison']=='AGREE' for x in red),total=18,unmodified_host_decoder_calls=0,scope='Unary/Hall necessary filter only, as specifically authorized.'))
 if any(x['comparison']=='DISAGREE' for x in red):raise RuntimeError('REDTEAM_DISAGREEMENT_REQUIRES_EXPLANATION')
 print('REDTEAM',len(red),'AGREE',flush=True)
 ds=read(R/'ISOCOPY1219.json')['hosts'];panel={l:[x['book'] for x in read(R/'SOURCES1219.json')['books'] if x['language']==l and x['role']=='panel'] for l in ('EN','FI')};rows=[]
 for di,d in enumerate(ds):
  clock('stage2_admission:'+d['name']);disk('admission:'+d['name']);rec=dict(name=d['name'],languages={})
  for li,l in enumerate(('EN','FI')):
   vv=[];mm=[]
   for j in range(200):
    seed=1219200000+di*10000+li*1000+j;pt,_=source_packet(l,seed,book=panel[l][j%2]);k,s=draw(seed+9000000,d);ct=encode(d,k,s,pt);vv.append(feats(ct));mm.append(mask(ct))
   a=np.asarray(vv);lo,hi=np.quantile(a,[.025,.975],axis=0,method='inverted_cdf');target_ok=bool(np.all((lo<=TARGET)&(TARGET<=hi)));inside=np.all((lo<=a)&(a<=hi),axis=1);count=int(np.sum(inside&mm)) if target_ok else 0;p=G/f'outputs/admission_{d["name"]}_{l}.json';write(p,dict(features=vv,masks=mm));rec['languages'][l]=dict(n=200,joint_pass=count,mask_pass=sum(mm),bands=list(map(list,zip(lo.tolist(),hi.tolist()))),target_misses=[ORDER[j] for j in range(len(TARGET)) if not lo[j]<=TARGET[j]<=hi[j]],bulk=pin(p))
  rec['unary']=unary(d);rec['physical']=witness(d);rec['counting']=read(ROOT/'results/marathon108_1216_20261109/COUNTING1216.json')['pass_counting'];rec['admitted']=rec['counting'] and rec['unary']['status']=='WITNESS' and rec['physical']['status']=='WITNESS' and all(x['joint_pass']>=10 for x in rec['languages'].values());rows.append(rec);dump('ADMISSION_PROGRESS1219',dict(rows=rows));print('ADMISSION',d['name'],rec['admitted'],[(l,x['joint_pass'],x['target_misses']) for l,x in rec['languages'].items()],rec['physical']['status'],flush=True)
 dump('ADMISSION1219',dict(utc=utc(),rows=rows,admitted=[r['name'] for r in rows if r['admitted']]))
 screen=[]
 for di,(d,ad) in enumerate(zip(ds,rows)):
  if not ad['admitted']:continue
  clock('stage2_root:'+d['name']);ctrl=[]
  for j in range(200):
   lang=('EN','FI')[j%2];pt,_=source_packet(lang,1219300000+di*1000+j,book=panel[lang][j//2%2]);k,s=draw(1219390000+di*1000+j,d);ct=encode(d,k,s,pt);arcs,error=copy_arcs(d,ct);assert error is None;r,dom=keyroot(d,k,ct,arcs);inverse={g:z for z,g in enumerate(s)};assert r['status']=='SURVIVES' and all(inverse[g] in sites for g,sites in dom.items());z=root(d,ct);assert z['status']=='SURVIVES';ctrl.append(dict(case=j,key=k,known=r['status'],unknown=z['status']))
  cp=G/f'outputs/root_controls_{d["name"]}.json';write(cp,ctrl);rs=[]
  for name,ct in packets:
   disk('screen:'+d['name']+':'+name);rr=root(d,ct);p=G/f'outputs/root_{d["name"]}_{name}.json';write(p,rr);rs.append(dict(packet=name,status=rr['status'],seconds=rr['seconds'],keys_tested=rr['keys_tested'],first_constraint=next((r.get('constraint') for r in rr['rows'] if r['status']=='REJECTS'),None),artifact=pin(p)))
  eye=rs[0]['status'];parents=collections.Counter(r['status'] for r in rs[1:]);contrast=(eye=='REJECTS' and parents['SURVIVES']>=6) or (eye=='SURVIVES' and parents['REJECTS']>=6);row=dict(name=d['name'],Eye=eye,parent_counts=dict(parents),EYE_CONTRAST1219=contrast,extra_bits=d['extra_bits'],order=di,controls=200,control_artifact=pin(cp),packets=rs);screen.append(row);dump('ROOT_PROGRESS1219',dict(rows=screen));print('ROOT',d['name'],eye,dict(parents),flush=True)
 ranked=sorted(screen,key=lambda x:({'SURVIVES':0,'UNKNOWN':1,'REJECTS':2}[x['Eye']],x['extra_bits'],x['order']));retained=[x['name'] for x in ranked[:3]];dump('ROOT1219',dict(utc=utc(),rows=screen,retained=retained,EYE_CONTRAST1219=any(x['EYE_CONTRAST1219'] for x in screen),implementation=pin(ROOT/'scripts/ic1219_root.py')));dump('STAGE2_1219',dict(utc=utc(),admitted=len(screen),retained=retained,redteam_agree=len(red),elapsed=clock('stage2_complete')))
 with (ROOT/'notes/ISOCOPY_20261109.md').open('a') as f:f.write('\nStage2: clean-room redteam18/18AGREE before design runs. Admission applies the pinned1216rule unchanged, including200draws per language. '+str(len(screen))+' designs admitted; retained '+str(retained)+'. New root includes exact copy-map arc constraints and unary/Hall naming;200fresh legal plants per admitted design survive with their true inverse names retained. Eye access is disclosed selection only. Full per-packet results are in ROOT1219; no recovery or readable-text claim follows from root survival.\n')
 checkpoint('stage2 admission independent root controls and disclosed Eye screen')
if __name__=='__main__':globals()[sys.argv[1]]()
