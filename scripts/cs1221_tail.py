"""Open-ended owned puzzle tail, continuing until the closeout reserve."""
from cs1221_campaign import *
import cs1221_campaign as campaign
import cs1221_models as models
import cs1221_engine as engine
import cs1221_root as roots
import cs1221_admission as admission
from cs1221_legacy import main as legacy_main

BASE_CHART=models.chart
@lru_cache(None)
def entrance(kind,b):
 if kind.startswith('CSHIFT_'):
  q=int(kind.split('_')[1]);return tuple((z+q*(b+1))%83 for z in range(83))
 if kind.startswith('CMULT_'):
  q=int(kind.split('_')[1]);assert (b+q)%83;return tuple((z*(b+q))%83 for z in range(83))
 if kind.startswith('CCYCLE_'):
  _,split,power=kind.split('_');split,power=int(split),int(power);out=[];off=0
  for ln in(split,83-split):out.extend(off+(z+power*(b+1))%ln for z in range(ln));off+=ln
  return tuple(out)
 return BASE_CHART(kind,b)

def independent_new(d,k,sigma,pt):
 kind=d.get('chart','IDENTITY')
 if kind.startswith('CSHIFT_'):code=1000+int(kind.split('_')[1])
 elif kind.startswith('CMULT_'):code=2000+int(kind.split('_')[1])
 elif kind.startswith('CCYCLE_'):
  _,a,p=kind.split('_');code=3000+100*int(a)+int(p)
 else:return OLD_INDEPENDENT(d,k,sigma,pt)
 data=f"{d['index']} {k} {len(pt)} 0 {code}\n"+' '.join(map(str,sigma))+'\n'+''.join(str(len(r))+' '+' '.join(map(str,r))+'\n'for r in pt);disk('before_tail_independent',True);o=subprocess.run([str(G/'tail_replay')],input=data,capture_output=True,text=True,check=True,timeout=30);return[list(map(int,r.split()))for r in o.stdout.splitlines()]
OLD_INDEPENDENT=engine.independent

def activate():
 for mod in(models,engine,roots,admission,campaign):mod.chart=entrance
 engine.independent=independent_new

def chart_digest(kind):return hashlib.sha256(json.dumps([list(entrance(kind,b))for b in range(9)],separators=(',',':')).encode()).hexdigest()
def candidates():
 # Every candidate is fixed public arithmetic and pays zero added key bits.
 for power in range(1,83):
  if power==1:
   for q in range(2,83):yield 'CSHIFT_'+str(q)
   for q in range(1,75):yield 'CMULT_'+str(q)
  for split in range(1,42):yield f'CCYCLE_{split}_{power}'

def freeze_new(d,j):
 fn='DESIGN_FREEZE1221_'+d['name'];dump(fn,dict(utc=utc(),design=d,skeleton=pin(R/'SKELETON1221.json'),code=pin(Path(__file__)),replay=pin(ROOT/'scripts/cs1221_tail_replay.cpp'),binary=pin(G/'tail_replay'),admission=pin(R/'ROOT_FREEZE1221.json'),root_amendment=pin(R/'ROOT_AMEND_FREEZE1221.json'),chart_table_sha256=chart_digest(d['chart']),copy_qualification='S2cnearcopyonly;finite-memoryhistorychecked. Noresetornewtieadded.',extra_bits=0,prior='OwnerorderedfurtherpublicSHIFT/MULTIPLY/CYCLEentrancecharts; postS2cauditproposals,notheld-outstructure.',seeds=dict(admission=1222000000+j*100000,controls=1221220000+1000*d['order'],pilot=1223000000+j*10000,gate=1224000000+j*10000),novelty='Exact9x83publiccharttablesmustdifferfromallold1219chartsandallpriortailcharts; primitivepermutationsarenotclaimednew. Bothunderlyingatlasesarepairedpernewchart. NoEye/plantgeneratedunderthisdesignbeforefreeze.'));checkpoint('stage5 push new public entrance chart '+d['name']);pushed(fn)

def run_new(d,j,eye_ct,parent_cts):
 freeze_new(d,j);rec=dict(name=d['name'],chart=d['chart'],extra_bits=0);ad=admission.admission(d,1222000000+j*100000);rec['admission']=ad['admitted'];r=roots.root(d,eye_ct);pp=[roots.root(d,c)for c in parent_cts];counts=collections.Counter(p['status']for p in pp);rec['root']=dict(Eye=r['status'],parents=dict(counts),EYE_CONTRAST1221=(r['status']=='REJECTS'and counts['SURVIVES']>=6)or(r['status']=='SURVIVES'and counts['REJECTS']>=6));dump('TAIL_ROOT1221_'+d['name'],dict(Eye=r,parents=pp));print('NEWROOT',d['name'],rec['root'],flush=True)
 if ad['admitted']:
  remaining=(CUTOFF-dt.datetime.now(dt.timezone.utc)).total_seconds()
  if remaining>1820:
   c=controls(d);rec['controls']=c['status']
   if c['status']=='PASS':
    p=pilot(d,1223000000+j*10000,CUTOFF);rec['pilot']=p
    if p['status']=='POWERED':
     g=gate(d,p,1224000000+j*10000,CUTOFF);rec['gate']=g
     if g['status']=='PASS':rec['Eye']=eye(d,True,CUTOFF)
  else:rec['pilot']=dict(status='NOT_RUN_TIME_LIMIT',reason='Full1800secondpilotcapcannotfitbeforecloseoutreserve')
 dump('TAIL_DESIGN1221_'+d['name'],rec);checkpoint('stage5 new design disposition '+d['name']);return rec

def main():
 clock('stage5_start');dump('TAIL_START1221',dict(utc=utc(),cutoff=CUTOFF.isoformat(),sequence='Unretainedadmitted1800sEye+2parents; CARRY1212/M1-6/A30legacy1800s+2parents; repeatednewchartadmission/root/pilot/gate/frozenEyeuntilcutoff',no_early_stop=True));checkpoint('stage5 open-ended tail start')
 old=designs();retained=read(R/'ROOT1221.json')['retained'];admitted=read(R/'ADMISSION1221.json')['admitted'];unretained=[]
 for d in old:
  if d['name']in admitted and d['name']not in retained:unretained.append(eye(d,False,CUTOFF,parents=2,cap=1800,tagprefix='tailEye'))
 dump('UNRETAINED1221',dict(rows=unretained));checkpoint('stage5 unretained designs complete');legacy_main()
 clock('stage5_new_charts');activate();z=run(['clang++','-O3','-std=c++17','scripts/cs1221_tail_replay.cpp','-o',str(G/'tail_replay')],'compile_tail_replay');assert z['code']==0
 # Reduced exact physical controls of all new arithmetic branches before any
 # source draw: 81SHIFT,74MULT,41*82CYCLEtables,9bodies,83sitesarebijections.
 branch=[]
 for kind in ['CSHIFT_2','CMULT_1','CCYCLE_17_3']:
  for b in range(9):assert sorted(entrance(kind,b))==list(range(83))
  base=old[0]|dict(chart=kind);pt=[[((a*a+3*a+b)%27)for a in range(n)]for b,n in enumerate(L)];k,sigma=draw(1221900000+len(branch),base);ct=encode(base,k,sigma,pt);assert replay(base,k,sigma,pt)==ct and independent_new(base,k,sigma,pt)==ct;branch.append(dict(kind=kind,characters=1027,independent=True))
 dump('TAIL_CHART_CONTROLS1221',dict(rows=branch,code=pin(Path(__file__)),replay=pin(ROOT/'scripts/cs1221_tail_replay.cpp')));dump('TAIL_CHART_FREEZE1221',dict(utc=utc(),code=pin(Path(__file__)),controls=pin(R/'TAIL_CHART_CONTROLS1221.json'),cutoff=CUTOFF.isoformat(),catalog='SHIFTq2..82,MULTq1..74;then2cycleswithsplit1..41andpublicpower1..82;pairedBUTTERFLY/SWAP;exacttableduplicatesomitted',timing='Continueadmission/rootonlywhenfullpilotcapcannotfit;nevercallacaparejection. Noartificialfinite-stopbeforecutoff.'));checkpoint('stage5 freeze public arithmetic chart tail after independent branch controls')
 from cs1221_audit import load_packets
 ct=load_packets()[0][1];prs=[read(ROOT/x['packet']['path'])['ct']for x in read(R/'PARENTS1221.json')['rows']];seen={chart_digest(d['chart'])for d in old};rows=[];j=0
 for kind in candidates():
  if dt.datetime.now(dt.timezone.utc)>=CUTOFF:break
  dg=chart_digest(kind)
  if dg in seen:continue
  seen.add(dg)
  for base in(old[0],old[1]):
   if dt.datetime.now(dt.timezone.utc)>=CUTOFF:break
   j+=1;d=base|dict(name='COPYSPAN_'+kind+'_'+('BUTTERFLY'if base['index']==10 else'SWAP'),chart=kind,order=100+j,extra_bits=0)
   # If even a60s physical witness cannot fit, finish with cheap table/root
   # evidence only, keeping the complete requested cap for every launchedcall.
   if(CUTOFF-dt.datetime.now(dt.timezone.utc)).total_seconds()<75:
    heartbeat('tail_final_roots');r=roots.root(d,ct);rows.append(dict(name=d['name'],root=r['status'],stage='ROOT_ONLY_TIME_LIMIT',seconds=r['seconds']));time.sleep(min(2,max(.01,(CUTOFF-dt.datetime.now(dt.timezone.utc)).total_seconds())))
   else:
    rows.append(run_new(d,j,ct,prs));dump('TAIL_PROGRESS1221',dict(utc=utc(),designs=len(rows),rows=rows[-8:],cutoff=CUTOFF.isoformat()))
   if len(rows)%5==0:write(G/'outputs/new_tail_rows.json',rows)
 else:raise RuntimeError('FINITE_CATALOG_EXHAUSTED_BEFORE_CUTOFF')
 write(G/'outputs/new_tail_rows.json',rows);dump('TAIL1221',dict(utc=utc(),rows=pin(G/'outputs/new_tail_rows.json'),new_designs=len(rows),unretained=len(unretained),cutoff_reached=dt.datetime.now(dt.timezone.utc)>=CUTOFF));checkpoint('stage5 cutoff reached open-ended tail sealed')
if __name__=='__main__':main()
