"""Final protocol and artifact verification; no Noita puzzle census is run."""
from bs1094_recount import seal_commit
from bs1094_sweep import sweep_rows,member
from bs1094_common import *
def main():
 clock('final_validation_before');f=read(R/'FAMILY_FREEZE1094.json');rows=[];edges=[]
 def ancestor(a,b):
  x,y=seal_commit(a),seal_commit(b);assert x and y and x!=y
  assert subprocess.run(['git','merge-base','--is-ancestor',x,y],cwd=ROOT).returncode==0
  edges.append(dict(before=str(a.relative_to(ROOT)),after=str(b.relative_to(ROOT)),before_commit=x,after_commit=y))
 for name in ['RESIST','FAMILY']:
  freeze=R/f'{name}_FREEZE1094.json';ins=R/f'{name}_INPUT_SEAL1094.json';out=R/f'{name}_OUTPUT_SEAL1094.json';grade=R/f'{name}_GRADE1094.json';ef=R/f'{name}_EYE_FREEZE1094.json';ni=R/f'{name}_EYE_NULL_INPUT_SEAL1094.json';no=R/f'{name}_EYE_NULL_OUTPUT_SEAL1094.json';cs=R/f'{name}_EYE_CLASS_SEAL1094.json'
  for a,b in [(freeze,ins),(ins,out),(out,grade),(grade,ef),(ef,ni),(ni,no),(no,cs)]:ancestor(a,b)
 def audit_packet(sw,ct):
  rs=sweep_rows(sw);assert [r['pair'] for r in rs]==f['member_pairs'] and len(rs)==351
  for row in rs:
   c=row['call'];d=read(ROOT/c['input']['path']);assert d['ciphertext']==ct and d['recipe']==member(row['pair']);assert c['cap_seconds']==120 and c['class_cap']==65536
  rows.append(dict(label=sw['label'],members=len(rs),status_counts=sw['status_counts'],identical_packet_all_members=True))
 inputs=read(R/'FAMILY_INPUT_SEAL1094.json')['cases']
 for c in read(R/'FAMILY_OUTPUT_SEAL1094.json')['calls']:audit_packet(c['sweep'],read(ROOT/inputs[c['i']][c['kind']]['path'])['ciphertext'])
 ns=read(R/'FAMILY_EYE_NULL_INPUT_SEAL1094.json')['rows']
 for c in read(R/'FAMILY_EYE_NULL_OUTPUT_SEAL1094.json')['rows']:audit_packet(c['sweep'],read(ROOT/ns[c['i']]['input']['path'])['ciphertext'])
 eye=read(R/'FAMILY_EYE_CLASS_SEAL1094.json')['sweep'];audit_packet(eye,read(G/'inputs/FAMILY_eye.json')['ciphertext'])
 calls=[json.loads(s) for s in (G/'calls1094.jsonl').read_text().splitlines()];labels=[c['label'] for c in calls];assert len(labels)==len(set(labels))==4760
 assert sum(s.startswith('FAMILY_gate_') for s in labels)==8*351
 assert sum(s.startswith('FAMILY_eye_null') for s in labels)==4*351
 assert sum(s.startswith('FAMILY_eye_parent_') for s in labels)==351
 assert sum(s=='eye_RESIST_parent' for s in labels)==1
 assert all(c['status']=='COMPLETE' for c in calls)
 # Sealed unary-domain certificates suffice for every empty Eye call: no search replay.
 eye_calls=[c for c in calls if c['label'].startswith('FAMILY_eye_') or c['label'].startswith('eye_RESIST_')];rootcerts=[]
 for c in eye_calls:
  obj=read(ROOT/c['output']['path']);empty=[int(y) for y,v in obj['initial_domains'].items() if not v];assert empty and obj['classes']==0
  rootcerts.append(dict(label=c['label'],empty_domain_glyph=min(empty),output=c['output']))
 rp=G/'eye_root_empty_certificates.json';write(rp,rootcerts)
 for p in read(R/'PINS1094.json')['files']+f['execution_pins']:assert pin(ROOT/p['path'])==p,p['path']
 # The final source code and generated snapshots are reviewable; only manifest() changes packaging.
 write(R/'FINAL_VALIDATION1094.json',dict(status='PASS',measured_awake_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds(),all_calls=4760,all_complete=True,duplicate_labels=0,family_packets=rows,protocol_commit_order=edges,eye_empty_unary_certificates=len(rootcerts),root_certificates=pin(rp),no_eye_census_replay=True,frozen_execution_and_historical_pins_preserved=True,source_files=[pin(p) for p in sorted((ROOT/'scripts').glob('bs1094*.py'))]))
 clock('final_validation_complete',calls=4760,root_empty_eye_calls=len(rootcerts))
if __name__=='__main__':main()
