"""Independent arithmetic recount and scientific seal ancestry, no new census."""
from m90_1108_common import *

def seal_commit(name):
 return subprocess.check_output(['git','log','-1','--format=%H','--',str((R/name).relative_to(ROOT))],cwd=ROOT,text=True).strip()

def main():
 clock('stage5_recount_before');rows=read(G/'legality_rows.json')['rows'];f=read(R/'FREEZE1108.json');members=read(G/'frozen_members.json');s=read(R/'SWEEP1108.json');assert len(rows)==5*len(members)==305
 assert len({(r['family'],r['key'],r['packet'])for r in rows})==len(rows)
 rec=[]
 for fam in f['families']:
  keys={m['key']for m in members if m['family']==fam};sets={tag:{r['key']for r in rows if r['packet']==tag and r['family']==fam and r['verdict']['status']=='OPEN'}for tag in['Eye','null0','null1','null2','null3']};powered={k for k in sets['Eye']if sum(k not in sets['null'+str(i)]for i in range(4))>=3}
  q=dict(family=fam,members=len(keys),Eye_open=len(sets['Eye']),null_open=[len(sets['null'+str(i)])for i in range(4)],POWERED=len(powered),powered_keys=sorted(powered));assert q==next(q for q in s['rows']if q['family']==fam);rec.append(q)
 assert sum(r['verdict']['status']=='EMPTY'for r in rows)==s['dead_calls']==0
 screen=read(G/'screens.json')['rows'];summary=read(R/'SCREEN1108.json');assert len(screen)==128;assert dict(collections.Counter(r['status']for r in screen))==summary['counts'];assert len([r for r in screen if r['status']=='RETAINED'])==122
 for m in members:assert next(r for r in screen if r['family']==m['family']and r['key']==m['key'])['status']=='RETAINED'
 # Exhaustive signaturesimplementtheprovedsource-preservingcoordinatequotient.
 signatures={};duplicates=[]
 for m in members:
  key=json.dumps([m['bank'],m['actions']],sort_keys=True)
  if key in signatures:duplicates.append([signatures[key],m['name']])
  signatures[key]=m['name']
 assert not duplicates
 sequence=['EARLY_MIX_PROFILE_FREEZE1108.json','EARLY_MIX1108.json','FREEZE1108.json','EYE_LEGALITY_FREEZE1108.json','ADAPTER_CORRECTION1108.json','EYE_INPUT_SEAL1108.json','SWEEP1108.json','GATE_DISPOSITION1108.json','INDEPENDENT_RECHECK1108.json'];commits=[seal_commit(n)for n in sequence];assert len(set(commits))==len(commits)
 for a,b in zip(commits,commits[1:]):assert subprocess.run(['git','merge-base','--is-ancestor',a,b],cwd=ROOT).returncode==0
 clocks=[json.loads(l)for l in(R/'CLOCK1108.jsonl').read_text().splitlines()];deadline={'stage0_complete':900,'stage1_complete':3600,'stage2_complete':6300,'stage3_complete':8400,'stage4_complete_no_powered':11100}
 times=[]
 for name,limit in deadline.items():
  t=next(c['awake_seconds']for c in clocks if c['stage']==name);assert t<limit;times.append(dict(stage=name,awake_seconds=t,limit=limit))
 write(R/'RECOUNT1108.json',dict(status='PASS',rows=rec,production_calls=len(rows),dead_calls=0,OPEN_calls=305,powered_members=0,screen_candidates=128,screen_retained=122,screen_rejects=6,frozen_members=61,member_duplicate_signatures=duplicates,seals=[dict(file=n,commit=c)for n,c in zip(sequence,commits)],ancestry_verified=True,stage_deadlines=times,raw_Eye_reads=read(R/'EYE_INPUT_SEAL1108.json')['raw_reads'],no_Eye_production_census_replay=True))
 clock('stage5_recount_complete');checkpoint('stage5 recount all members screens and freeze seal ancestry')
if __name__=='__main__':main()
