"""Rebuild only synthetic1121inputs in a new ignored directory; no Git/Eye."""
import os,sys,argparse
from pathlib import Path
parser=argparse.ArgumentParser();parser.add_argument('--synthetic',action='store_true',required=True);parser.add_argument('--name',default='manual');parser.add_argument('--solve',action='store_true');args=parser.parse_args()
root=Path(__file__).resolve().parents[1];dest=root/'generated/wd1121'/('replay_'+args.name)
assert args.name and all(c.isalnum() or c in '_-' for c in args.name);assert not dest.exists(),'Chooseanewreplayname; frozenoutputsare neveroverwritten'
os.environ['WD1121_GENERATED']=str(dest)
from wd1121_stage3 import *
def main():
 source=root/'generated/wd1121';pins=read(R/'PINS1121.json')
 for p in pins['files']:assert sha(root/p['path'])==p['sha256']
 subprocess.run(['clang++','-O2','-std=c++17',str(root/'scripts/wd1121_census.cpp'),'-o',str(G/'census')],check=True);build_support()
 sources={}
 for phase in ['PILOT','GATE']:
  p=R/f'{phase}_SOURCES1121.json'
  if not p.exists():continue
  for b in read(p)['books']:
   original=root/b['normalized']['path'];target=G/'books'/Path(b['normalized']['path']).name
   if original.exists():assert sha(original)==b['normalized']['sha256'];shutil.copyfile(original,target)
   else:
    rebuilt=fetch(b['book']);assert rebuilt['normalized']['sha256']==b['normalized']['sha256'];target=root/rebuilt['normalized']['path']
   sources[b['book']]=target
 if args.solve:
  sel=source/'selector27.bin'
  if not sel.exists():sel=locate('generated/fs1076/selector27.bin')
  assert sha(sel)==TABLE_SHA;shutil.copyfile(sel,G/'selector27.bin')
 cases=[]
 for j in range(5):
  p=R/f'PILOT_ROUND{j}_1121.json'
  if p.exists():cases+=read(p)['cases']
 if (R/'GATE_INPUTS1121.json').exists():cases+=read(R/'GATE_INPUTS1121.json')['cases']
 rows=[]
 for row in cases:
  rng=random.Random(row['seed']);h=rng.randrange(row['count']);q=rng.randrange(83);sig=list(range(83));random.Random(row['seed']+3000).shuffle(sig);D=catalogue(row['model'],row['family'])[h]
  try:pt,prov=source_join_d(row['model'],q,row['seed'],sources[row['book']].read_text(),D);ct=encode_d(row['model'],q,pt,sig,D)
  except RuntimeError as e:
   assert read(root/row['plant']['path'])['status']=='SOURCE_BUILDER_ATTEMPT_CAP';rows.append(dict(seed=row['seed'],source_failure_reproduced=True));continue
  tag=label(row)+f'_{row["phase"]}_{row["i"]}';p=G/f'inputs/{tag}_plant.json';write(p,dict(ciphertext=ct,status='BUILT'));assert sha(p)==row['plant']['sha256']
  write(G/f'answers/{tag}.json',dict(model=row['model'],family=row['family'],count=row['count'],seed=row['seed'],hidden=h,D=D,q=q,naming=sig,plaintext=pt,provenance=prov));assert sha(G/f'answers/{tag}.json')==row['answer']['sha256']
  try:child,cert=strict_null(ct,row['nullseed'])
  except ValueError as e:child=None;cert=json.loads(str(e))
  except RuntimeError as e:child=None;cert=dict(status='NULL_BUILD_ATTEMPT_CAP',seed=row['nullseed'],error=str(e),no_redraw=True)
  np_=G/f'inputs/{tag}_null.json';write(np_,dict(ciphertext=child,status=cert.get('status','CERTIFIED')));assert sha(np_)==row['null']['sha256'];cp=G/f'inputs/{tag}_nullcert.json';write(cp,cert);assert sha(cp)==row['null_certificate']['sha256'];out=[]
  if args.solve:
   for kind,x in [('plant',ct),('null',child)]:
    if x is not None:
     obj,call=solve_wide(row['model'],row['family'],row['count'],x,tag+'_'+kind,cap=30,score=True);out.append(dict(kind=kind,status=obj['status'],keys=obj['accepted_keys'],call=call))
  rows.append(dict(model=row['model'],family=row['family'],count=row['count'],seed=row['seed'],all_input_hashes_equal=True,replayed_calls=out))
 write(G/'REGENERATION1121.json',dict(status='PASS',rows=rows,Eye_imports=0,git_calls=0,frozen_receipt_writes=0,qualification='Inputhashreplayis exact. Timedcensuscompletionmayvaryunderthesamecap;regenerationearnsnofreshpowerorownergatecredit.'));print('PASS',len(rows),'syntheticinputreplays',G)
if __name__=='__main__':main()
