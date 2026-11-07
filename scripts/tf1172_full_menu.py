"""UNSUBMITTED frozen4096entry continuation, only for a later owner-directed run.

Uses the already-imported framed packet, skips every finished short-job entry,
and never writes a scheduler REQUEST.json. Stops on the first sealed full SAT.
"""
import sys,os,json,hashlib,argparse,datetime,time
from pathlib import Path
sys.dont_write_bytecode=True

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--request',type=Path,required=True);ap.add_argument('--preflight',action='store_true');ap.add_argument('--run',action='store_true');a=ap.parse_args();assert a.preflight!=a.run
 import tf1172_common as c
 req=c.read(a.request);assert req['status']=='READY'and req['unsubmitted'];assert req['workers']==1 and req['max_hours']==44
 for p in req['pins']:assert c.pin(c.ROOT/p['path'])==p,p['path']
 assert isinstance(req['command'],list)and req['command'][0]==c.PY and req['command'][1]=='-B'
 # Preflight is source/shape only. It never opens the original or cached Eye.
 menu=c.read(c.ROOT/req['menu']['path']);decoy=c.read(c.ROOT/req['decoy']['path']);null_menu=c.read(c.ROOT/req['null_menu64']['path']);assert len(menu)==len(decoy)==4096 and len(null_menu)==64
 from tf1172_sources import tree_check
 assert all(tree_check(e['prefixes'])for e in menu+decoy+null_menu)
 if a.preflight:print('FULL_MENU_DRAFT_PREFLIGHT_PASS:4096+4096+128; no Eye read',flush=True);return
 # A later scheduler submission of this explicit --run command is required.
 c.START=datetime.datetime.now(datetime.timezone.utc);c.DEADLINE=c.START+datetime.timedelta(hours=44);base_results=c.R;c.R=base_results/'full_menu_job';c.R.mkdir(exist_ok=True)
 import tf1172_run as runner
 from tf1172_prefilter import Prefilter,numeric
 from tf1172_reference import encrypt,public_charts
 packet=c.read(base_results/'EYE_IMPORT1172.json')['cache'];assert c.pin(c.ROOT/packet['path'])==packet;ct=c.read(c.ROOT/packet['path'])['ciphertext'];nulls=[c.read(c.G/'outputs'/f'parent_build_{1172300000+i}.json')['ciphertext']for i in range(2)]
 old={}
 for p in (c.G/'eye_rows').glob('*.json'):
  row=c.read(p)
  if row['status']not in ('UNRUN_TIME_LIMIT',):old[(row['kind'],row['entry_sha256'])]=row
 work=c.G/'full_menu_job';work.mkdir(exist_ok=True);done=[]
 def summary(status):
  c.write(c.R/'RESULT.json',dict(status=status,counts={k:dict(__import__('collections').Counter(r['status']for r in done if r['kind']==k))for k in ('menu','decoy','parent0','parent1')},completed=len(done),total=8320,old_finished_preserved=True,original_source_reads=0,cached_framed_packet=packet,per_call_seconds=600,solver_seconds=590,workers=1))
 for kind,target,entries in [('menu',ct,menu),('decoy',ct,decoy),('parent0',nulls[0],null_menu),('parent1',nulls[1],null_menu)]:
  pf=Prefilter(target)
  for i,e in enumerate(entries):
   key=(kind,c.digest(e));rp=work/f'{kind}_{i:04d}.json'
   if rp.exists():row=c.read(rp)
   elif key in old:row=dict(old[key],inherited_short_job=True);c.write(rp,row)
   else:
    pre=pf.run(numeric(e['prefixes']));row=dict(kind=kind,index=i,entry_id=e['id'],entry_sha256=c.digest(e),prefilter=pre)
    if pre['status']=='UNSAT':row['status']='UNSAT'
    elif(c.DEADLINE-datetime.datetime.now(datetime.timezone.utc)).total_seconds()<615:summary('CHECKPOINTED_TIME_LIMIT');return
    else:
     tag=f'full_menu_{kind}_{i:04d}';z=runner.call(dict(name='TOFFOLI19',ct=target,crib=numeric(e['prefixes']),seconds=590,horizons=True),tag,600);row.update(status=z['status'],output=c.pin(c.G/'outputs'/f'{tag}.json'))
     if z['status']=='SAT':
      assert encrypt(z['plaintext'],z['key'],z['sigma'],public_charts())==target;c.write(rp,row);done.append(row);summary('SEALED_SAT_NEEDS_FULL_TEXT_REVIEW');print(json.dumps(dict(entry=e,output=row['output'],text=[''.join(c.ABC[x]for x in b)for b in z['plaintext']],key=z['key'],sigma=z['sigma'])),flush=True);return
    c.write(rp,row)
   done.append(row)
   if i%64==63:summary('RUNNING')
 summary('COMPLETE_WITH_UNKNOWN_CAPS'if any(r['status']=='CAPPED'for r in done)else'COMPLETE_NO_SAT')
if __name__=='__main__':main()
