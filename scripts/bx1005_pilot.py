"""Frozen 300-second bidirectional bridge calls on the two known wall plants."""
from bx1005_common import *
from bx1005_controls import verify,bridge_extra

def main():
 clock('stage3_pilot_begin');assert read(R/'CONTROLS1005.json')['passed']and read(R/'SPARSE_CONTROLS1005.json')['passed']and read(R/'REPLAY1005.json')['passed']
 sources=[];jobs=[]
 for i in range(2):
  p,ex=parse(S1003/f'generated/inputs/pilot_middle_p{i}.in');assert ex[:4]==['6','37','71','18']and sum(map(len,p['crib']))==151
  old=parse(S995/f'generated/inputs/anatomy_p{i}.in','995')[0];assert all(p[k]==old[k]for k in ['ct','crib','domains','fixed'])
  pairs=[list(map(int,ex[4+j:9+j]))for j in range(0,18*5,5)]
  jobs.append(dict(name=f'pilot_bridge_p{i}',packet=p,engine=G/'bridge',table='-',cap=300,extra=list(map(int,ex))+[28,0]))
  sources.append(dict(plant=i,input_sha256=sha(S1003/f'generated/inputs/pilot_middle_p{i}.in'),keyword=[d[0]for d in p['domains']],anchor=6,seed_start=37,seed_length=34,bridge_start=20,bridge_length=17,meet=28,pairs=pairs))
 freeze=dict(model='Pinned CL action law; A27 free83-card naming; supplied truekeyword',solver_source_sha256=sha(ROOT/'scripts/bx1005_engine.cpp'),solver_binary_sha256=sha(G/'bridge'),proof_sha256=sha(R/'BRIDGE_SPEC1005.md'),cap_seconds=300,workers=2,memory_table_mib=64,sqlite_cache_mib=16,rss_ceiling_mib=384,disk_limit_gib=2,sources=sources,seed_rule='Identical to1003maximum copy-class weight/repeat strength/shortest bridge; body6start37length34',meeting_rule='Opening20 plus floor(17/2)=8: position28, then9backwards bridge letters',success='BRIDGE_OPENS if either returns the planted physical witness or exhausts its true-keyword subtree with that witness. Otherwise BRIDGE_SAME_WALL then sparse bridge-length diagnostic.',owner_gate=False,eye_access=False)
 write(R/'PILOT_FREEZE1005.json',freeze)
 result=parallel(jobs)
 write(R/'PILOT_SEAL1005.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),outputs=[dict(name=s['name'],sha256=s['output_sha256'])for hs,s in result]))
 grades=[]
 for i,(hs,s)in enumerate(result):
  ans=read(S981/f'generated/answers/ladder2_{i}.json');p=jobs[i]['packet'];chars=verify(hs,p,'CL',sources[i]['pairs'])
  exact=any(h['text']==ans['source']['plaintext']and h['w']==ans['w']and h['q']==ans['q']for h in hs)
  equivalent=any(h['text']==ans['source']['plaintext']for h in hs)
  if s['exhaustive']:assert equivalent,'EXHAUSTIVE_OMITTED_PLANT'
  grades.append(dict(plant=i,exact_planted_key=exact,exact_planted_text=equivalent,physical_characters=chars,summary=s))
 label='BRIDGE_OPENS'if any(g['exact_planted_key']or(g['summary']['exhaustive']and g['exact_planted_text'])for g in grades)else'BRIDGE_SAME_WALL'
 write(R/'PILOT1005.json',dict(label=label,rows=grades,development_not_blind=True,gate_credit=0))
 clock('stage3_pilot_complete',label=label)
if __name__=='__main__':main()
