"""Frozen synthetic pilots, owner recovery gates and matched Eye puzzle calls."""
from cs1221_controls import *
from cs1221_stat import geometry
_,FORKS,_=geometry()
def fork(i,j):return FORKS[min(i,j),max(i,j)]
# Same1219/1205 chunk-null algorithm, now protecting corrected contiguous spans.
COPIES=[(a,ALIGN[a]+s,b,ALIGN[b]+s,e-s)for group in(range(3),range(3,9))for a,b in itertools.combinations(group,2)for s,e in read(R/'SKELETON1221.json')['spans']['0'if a<3 else'3']]
defs(ROOT/'scripts/sk1205_stage1.py',{'structural_null'},globals())

def plant(d,lang,seed,role,j,tag):
 bb=[x['book']for x in read(R/'SOURCES1221.json')['books']if x['language']==lang and x['role']==role];book=bb[j%len(bb)];pt,prov=source_packet(lang,seed,book=book);k,s=draw(seed+500000,d);ct=encode(d,k,s,pt);assert replay(d,k,s,pt)==ct and ties_hold(pt,SK)
 ap=G/f'answers/{tag}.json';ip=G/f'inputs/packet_{tag}.json';write(ap,dict(host=d,key=k,sigma=s,plaintext=pt,ciphertext=ct,provenance=prov,language=lang,seed=seed,book=book));write(ip,dict(host=d,ct=ct,ties=SK));return dict(answer=pin(ap),packet=pin(ip),seed=seed,book=book,language=lang),ct

def pilot(d,seed,not_after=None):
 name=d['name'];freeze=dict(utc=utc(),design=d,skeleton=pin(R/'SKELETON1221.json'),source=pin(R/'SOURCES1221.json'),binary=pin(G/'solver'),serializer=pin(ROOT/'scripts/cs1221_engine.py'),model=pin(ROOT/'scripts/cs1221_models.py'),cap_seconds=1800,plant_seeds=[seed,seed+1],null_seed=seed+500,sealing='All3outputs sealed before answers; unknown16orientations and arbitrary83!naming; no literal letter crib or source text passed to solver.',selection='First chronological exact SAT, same native search as1219.',powered='BothEN/FIexact1027/1027with independent complete legal reencryption and nullcompleteUNSAT.',null='Pinned1219structural chunk-null algorithm, adapted only protectedS2cspans;959kernel used separately for physicalEyeparents. Synthetic parents may have adjacent doubles; they are not feasibility-reselected.',not_after=(not_after or CUTOFF).isoformat(),no_plants=True)
 fn='PILOT_FREEZE1221_'+name;dump(fn,freeze);checkpoint('stage4 push pilot freeze '+name);pushed(fn);cases=[];entries=[];nct=None
 for i,lang in enumerate(('EN','FI')):
  tag=f'pilot_{name}_{lang}';p,ct=plant(d,lang,seed+i,'pilot',0,tag);cases.append(p);entries.append((tag,dict(host=d,ct=ct,ties=SK),1800))
  if i==0:nct,cert=structural_null(ct,seed+500)
 entries.append((f'pilot_{name}_null',dict(host=d,ct=nct,ties=SK),1800));dump('PILOT_INPUT1221_'+name,dict(cases=cases,null=cert));oo=wave(entries,'pilot_'+name,not_after);dump('PILOT_OUTPUT_SEAL1221_'+name,dict(utc=utc(),all_outputs_before_answers=True,outputs=[pin(G/f'outputs/{tag}.json')for tag in oo if(G/f'outputs/{tag}.json').exists()]));gg=[grade(oo[f'pilot_{name}_{l}'],d,read(ROOT/p['answer']['path']),1800)for l,p in zip(('EN','FI'),cases)];no=oo[f'pilot_{name}_null'];nr=dict(status=no['status'],seconds=no['seconds'],readable=False)
 if no['status']=='SAT':verify(no,d,nct);nr['features']=score(no['plaintext']);nr['readable']=bool(nr['features']['accepted_v3'])
 status='POWERED'if all(g['status']=='SAT'and g['correct']==1027 for g in gg)and no['status']=='UNSAT'else'UNPOWERED';rr=dict(name=name,status=status,plants=gg,null=nr);dump('PILOT1221_'+name,rr);print('PILOT',name,status,gg,nr,flush=True);checkpoint('stage4 pilot '+name+' '+status);return rr

def gate(d,pilot,seed,not_after=None):
 name=d['name'];cap=max(60,8*max(g['seconds']for g in pilot['plants']));end=min(CUTOFF,not_after or CUTOFF)
 if (end-dt.datetime.now(dt.timezone.utc)).total_seconds()<4*(cap+3)+20:return dict(name=name,status='NOT_RUN_TIME_LIMIT',cap_seconds=cap)
 gf=dict(utc=utc(),design=d,cap_seconds=cap,source=pin(R/'SOURCES1221.json'),pilot=pin(R/('PILOT1221_'+name+'.json')),decoder=pin(R/('PILOT_FREEZE1221_'+name+'.json')),skeleton=pin(R/'SKELETON1221.json'),plant_seeds=[seed+i for i in range(4)],null_seeds=[seed+500+i for i in range(4)],languages=['EN','EN','FI','FI'],rule='Owner98%+provablyequivalent: >=3/4freshplants >=1007/1027; every residual is certified by two complete legal keys reencrypting exactly the same ciphertext. Unique plaintext needs exact. All4matched nulls must produce no readable text; requirecompleteUNSATas stronger frozen rule. CapsfailrecoveryandremainUNKNOWNforexclusion. All8outputs sealed beforeanswers.',no_gate_plants=True)
 fn='GATE_FREEZE1221_'+name;dump(fn,gf);checkpoint('stage4 push4plus4 gate freeze '+name);pushed(fn);entries=[];pp=[];nulls=[];certs=[]
 for i,lang in enumerate(gf['languages']):
  tag=f'gate_{name}_{i}';p,ct=plant(d,lang,seed+i,'gate',i,tag);pp.append(p);nu,cert=structural_null(ct,seed+500+i);nulls.append(nu);certs.append(cert);entries.extend([(tag,dict(host=d,ct=ct,ties=SK),cap),(tag+'_null',dict(host=d,ct=nu,ties=SK),cap)])
 dump('GATE_INPUT1221_'+name,dict(cases=pp,null_certificates=certs));oo=wave(entries,'gate_'+name,end);dump('GATE_OUTPUT_SEAL1221_'+name,dict(utc=utc(),all8outputs_before_answers=True,outputs=[pin(G/f'outputs/{tag}.json')for tag in oo if(G/f'outputs/{tag}.json').exists()]));gg=[];nn=[]
 for i,p in enumerate(pp):
  gg.append(grade(oo[f'gate_{name}_{i}'],d,read(ROOT/p['answer']['path']),cap));no=oo[f'gate_{name}_{i}_null'];nr=dict(status=no['status'],seconds=no['seconds'],readable=False)
  if no['status']=='SAT':verify(no,d,nulls[i]);nr['features']=score(no['plaintext']);nr['readable']=bool(nr['features']['accepted_v3'])
  nn.append(nr)
 passed=sum(g['success']for g in gg)>=3 and all(n['status']=='UNSAT'and not n['readable']for n in nn);rr=dict(name=name,status='PASS'if passed else'FAIL',plants=gg,nulls=nn,cap_seconds=cap,owner_gate_credit=passed);dump('GATE1221_'+name,rr);print('GATE',name,rr['status'],gg,flush=True);checkpoint('stage4 owner gate '+name+' '+rr['status']);return rr

def location(o):return {k:o.get(k)for k in ('status','seconds','branches','max_depth','orientations_tested','where','certificate')}
def alert(d,o,ct,tag,gated):
 if o['status']!='SAT':return None
 verify(o,d,ct);ft=score(o['plaintext']);text='\n'.join(''.join(ABC[a]for a in row)for row in o['plaintext']);rr=dict(name=d['name'],gated=gated,features=ft,readable=bool(ft['accepted_v3']),exact_text=text,all1027_reencrypted=True,output=pin(G/f'outputs/{tag}.json'));dump('ALERT_EYE1221_'+d['name'],rr)
 if rr['readable']:
  p=ROOT/'notes/COPYSPAN_20261109.md';p.write_text('**READABLE EYE CANDIDATE**\n\n'+text+'\n\n'+p.read_text());checkpoint('readable Eye candidate exact reencryption STOP');raise SystemExit('READABLE_EYE_STOP')
 return rr

def eye(d,gated=True,not_after=None,parents=4,cap=3600,tagprefix='Eye'):
 name=d['name'];freeze=dict(utc=utc(),design=d,skeleton=pin(R/'SKELETON1221.json'),binary=pin(G/'solver'),model=pin(ROOT/'scripts/cs1221_models.py'),serializer=pin(ROOT/'scripts/cs1221_engine.py'),runner=pin(Path(__file__)),gate=pin(R/('GATE1221_'+name+'.json'))if gated else None,cap_seconds=cap,parents=parents,contrasts=4 if gated else 0,one_Eye_call=True,scope='GatedRrecovery, no literalcrib'if gated else'Owner-authorized exact legality only; no recoverygatecredit',source_pins=pin(R/'PINS1221.json'),parent_pins=pin(R/'PARENTS1221.json'),not_after=(not_after or CUTOFF).isoformat());fn=('FREEZE1221_'if gated else'TAIL_FREEZE1221_')+name;dump(fn,freeze);checkpoint('push frozen '+tagprefix+' call '+name);pushed(fn)
 from cs1221_audit import load_packets
 ct=load_packets()[0][1];prs=[read(ROOT/x['packet']['path'])['ct']for x in read(R/'PARENTS1221.json')['rows'][:parents]];tag=tagprefix+'_'+name;entries=[(tag,dict(host=d,ct=ct,ties=SK),cap)]+[(f'{tagprefix}_parent_{name}_{j}',dict(host=d,ct=nu,ties=SK),cap)for j,nu in enumerate(prs)]
 if gated:
  for j,c in enumerate(read(R/('CONTROLS1221_'+name+'.json'))['contrasts']):entries.append((f'{tagprefix}_contrast_{name}_{j}',read(ROOT/c['packet']['path']),cap))
 oo=wave(entries[:1],tag,not_after);a=alert(d,oo[tag],ct,tag,gated);oo.update(wave(entries[1:],tag+'_comparisons',not_after));rr=dict(name=name,Eye=location(oo[tag]),gated=gated,parents=[location(oo[f'{tagprefix}_parent_{name}_{j}'])for j in range(parents)],contrasts=[location(oo[f'{tagprefix}_contrast_{name}_{j}'])for j in range(4)]if gated else[],readable=False if a is None else a['readable'])
 for j,nu in enumerate(prs):verify(oo[f'{tagprefix}_parent_{name}_{j}'],d,nu)
 if gated:
  for j,c in enumerate(read(R/('CONTROLS1221_'+name+'.json'))['contrasts']):
   v=oo[f'{tagprefix}_contrast_{name}_{j}'];assert v['status']!='UNSAT','KNOWN_LEGAL_UNSAT_STOP_DESIGN';verify(v,d,read(ROOT/c['packet']['path'])['ct'])
 if oo[tag]['status']=='CAPPED':dump('REQUEST_DRAFT_1221',dict(submitted=False,design=d,skeleton=pin(R/'SKELETON1221.json'),last=rr,purpose='Longer exact legality/recovery puzzle run requires new owner/orchestratordirection; no jobslotread/write'))
 dump(('EYE1221_'if gated else'TAIL1221_')+name,rr);print('EYE',name,rr['Eye'],flush=True);checkpoint('Eye result '+name+' '+str(rr['Eye']['status']));return rr

def main():
 clock('stage4_start');end=min(CUTOFF,dt.datetime.now(dt.timezone.utc)+dt.timedelta(minutes=60));dump('STAGE4_START1221',dict(utc=utc(),not_after=end.isoformat()));prepare();ds=[d for d in designs()if d['name']in read(R/'ROOT1221.json')['retained']];dump('PILOT_FREEZE1221',dict(utc=utc(),designs=ds,skeleton=pin(R/'SKELETON1221.json'),budget='1800s perpilot;3perdesign;2workers;entireStage4<=60minutes',not_after=end.isoformat(),settings='Per-design freeze pushed beforeplants'));checkpoint('stage4 pilot protocol before fresh cases');rows=[]
 for d in ds:
  p=pilot(d,1221500000+d['order']*1000,end);row=dict(name=d['name'],pilot=p)
  if p['status']=='POWERED':
   g=gate(d,p,1221600000+d['order']*1000,end);row['gate']=g
   if g['status']=='PASS':row['Eye']=eye(d,True,end)
  rows.append(row);dump('STAGE4_1221',dict(rows=rows,utc=utc(),not_after=end.isoformat()))
 checkpoint('stage4 pilots gates and conditional Eye results')

# Frozen A27v3 exact table/training reused; no new thresholds.
import numpy as np
_MODEL=None
defs(ROOT/'scripts/ic1219_readability.py',{'prepare','score'},globals())
# prepare's output receipt retains the historical name; owned path makes it unambiguous.
if __name__=='__main__':main()
