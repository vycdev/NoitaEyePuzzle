"""Frozen all-unknown power pilot; outputs sealed before answer grading."""
from m66_968_common import *
import m66_968_models as M
import m66_968_search as S
from m66_968_source import packet
from m66_968_nulls import null904
from m66_968_verify import certcheck,provenance

def pins():
 fr=read(R/'ENGINE_FREEZE.json')
 for p,h in fr['files'].items():assert sha(ROOT/p)==h,(p,'FROZEN_SOURCE_CHANGED')
 for n,h in fr['binaries'].items():assert sha(G/n)==h
 assert sha(R/'PROPOSALS.json')==fr['proposals_sha256']

def solve(m,ct,seconds=45.,depth=False):
 pins();a=S.census(m,ct,seconds=seconds);rows=S.candidates(m,ct,a);a.pop('keys');a['candidates']=rows
 if depth:
  ds=[]
  for b in range(9):
   z=S.census(m,ct,mode=b,seconds=2.);ds.append({k:v for k,v in z.items()if k!='keys'})
  a['body_censuses']=ds
 return a

def main():
 clock('stage2_pilot_before');start=time.monotonic();pins();p=read(R/'PROPOSALS.json');models=[r['machine']for r in p['proposals']if r['status']=='SCREEN_PASSES'];books=[20003,20004]
 write(R/'PILOT_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),models=models,books=books,source_seed='968200000+100j+i',key_seed='968210000+100j+i',null_seed='968220000+100j+i',all7coordinates_unknown=True,per_joint_call_seconds=45,per_body_diagnostic_seconds=2,body_cap_interpretation='UNKNOWN lower bound on maximal legal depth, never empty. Planted full-body maxima certified by the known legal witness after grading.',selection='numeric smallest legal key, no language score',forecast='2*max full joint nodes/min joint nodes per second +max setup; <600s. Forecast uses finished packet observations only; cap is SEARCH_TOO_SLOW.',stop='fewer than2PILOT_RECOVERS => stop before gates',before_generation=True,proposals_sha256=sha(R/'PROPOSALS.json'),engine_sha256=sha(R/'ENGINE_FREEZE.json')))
 names=[];commit=[];certs=[]
 for j,m in enumerate(models):
  for i,bid in enumerate(books):
   k=M.drawkey(968210000+100*j+i);src=packet(m,bid,968200000+100*j+i);ct=M.encode(m,k,src['plaintext']);validate_framing(ct);assert M.physical_encrypt(m,k,src['plaintext'])==ct;assert provenance(src)==1027
   nn,cert=null904(ct,968220000+100*j+i,src['pairs']);assert nn is not None,('NULL_BUILD_BLOCKED',m,i,cert);certcheck(ct,nn,cert,src['pairs']);name=f'PILOT_{m}_{i}'
   write(G/'answers'/f'{name}.json',dict(key=k,source=src))
   for suf,c in [('',ct),('_NULL',nn)]:write(G/'inputs'/f'{name+suf}.json',dict(machine=m,ciphertext=c));names.append(name+suf)
   commit.append(dict(name=name,input_sha256=sha(G/'inputs'/f'{name}.json'),null_sha256=sha(G/'inputs'/f'{name}_NULL.json'),answer_sha256=sha(G/'answers'/f'{name}.json')));certs.append(dict(name=name,certificate=cert))
 write(R/'PILOT_INPUT_COMMITMENT.json',dict(rows=commit,before_search=True));write(R/'PILOT_NULL_CERTIFICATES.json',dict(rows=certs))
 seals=[]
 for name in names:
  assert time.monotonic()-start<3300,'Stage2 pilot time reserve'
  inp=read(G/'inputs'/f'{name}.json');o=solve(inp['machine'],inp['ciphertext'],depth=name.endswith('_NULL'));path=G/'outputs'/f'{name}.json';assert not path.exists();write(path,o);seals.append(dict(name=name,sha256=sha(path)));write(R/'PILOT_PROGRESS.json',dict(seals=seals,grades_not_opened=True));clock('pilot_search_checkpoint',name=name,legal=o['legal'],status=o['status'],seconds=o['seconds'])
 write(R/'PILOT_OUTPUT_SEAL.json',dict(rows=seals,all_sealed_before_answer_grading=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 rows=[]
 for m in models:
  cases=[];finished=[];loose=False
  for i,bid in enumerate(books):
   name=f'PILOT_{m}_{i}';o=read(G/'outputs'/f'{name}.json');nn=read(G/'outputs'/f'{name}_NULL.json');ans=read(G/'answers'/f'{name}.json');pt=ans['source']['plaintext'];cc=o['candidates'];selected=cc[0]if cc else None;texts={r['text_sha256']for r in cc};loose|=len(texts)>30
   good=bool(selected and all(c['independent_reencrypts']for c in cc));correct=sum(a==b for x,y in zip(pt,selected['plaintext'])for a,b in zip(x,y))if selected else 0
   if len(texts)==1:good&=correct==1027
   depths=[z['depths'][b]for b,z in enumerate(nn['body_censuses'])];depth_exact=[z['status']=='EXHAUSTIVE'or depths[b]==L[b]for b,z in enumerate(nn['body_censuses'])]
   cases.append(dict(case=i,book=bid,legal=o['legal'],distinct_texts=len(texts),correct=correct,exact=correct==1027,certified=good,null_legal=nn['legal'],null_status=nn['status'],plant_status=o['status'],plant_depths=L if selected else o['depths'],null_depths=depths,null_depths_exact=depth_exact,plant_depth_witness=bool(selected),plant_nodes=o['nodes'],null_nodes=nn['nodes'],plant_seconds=o['seconds'],null_seconds=nn['seconds']))
   finished.extend([o,nn])
  complete=all(z['status']=='EXHAUSTIVE'for z in finished);forecast=2*max(z['nodes']for z in finished)/min(z['nodes_per_second']for z in finished)if complete else None
  ok=complete and not loose and all(c['certified']and c['null_legal']==0 for c in cases)and forecast<600
  label='LEGALITY_LOOSE'if loose else'SEARCH_TOO_SLOW'if not complete or forecast>=600 else'PILOT_RECOVERS'if ok else'PILOT_FAILS'
  rows.append(dict(machine=m,label=label,forecast_seconds=forecast,full_domain=DOMAIN,cases=cases,all_unknown=True));clock('pilot_grade_checkpoint',machine=m,label=label,correct=[c['correct']for c in cases],forecast_seconds=forecast)
 write(R/'PILOT.json',dict(rows=rows,recovering=sum(r['label']=='PILOT_RECOVERS'for r in rows),owner_stop=sum(r['label']=='PILOT_RECOVERS'for r in rows)<2,no_eye_access=True))
 clock('stage2_pilot_checkpoint',recovering=sum(r['label']=='PILOT_RECOVERS'for r in rows),seconds=time.monotonic()-start)
if __name__=='__main__':stage('stage2_pilot',main)
