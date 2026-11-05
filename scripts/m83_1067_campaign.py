"""Serial fixed-census execution, with published null outputs before each parent."""
from m83_1067_common import *
from m83_1067_eye import nulls,parent,verify

def main():
 clock('stage3_campaign_before');f=verify()
 for c in f['candidates']:
  name=c['candidate'];clock('stage3_candidate_before',candidate=name)
  nulls(name)
  paths=['scripts/m83_1067_eye.py','scripts/m83_1067_campaign.py',str(R/'NULL_INPUT_SEAL1067.json'),str(R/'PUBLISHED1067.json'),str(R/'CLOCK1067.jsonl'),str(R/'NULL_SEALS1067.json'),str(R/f'NULL_SEALS_{name}_1067.json')]+[str(R/f'GROUP_{name}_null{i}_1067.json')for i in range(4)]
  h=checkpoint(f'1067 seal all four {name} null menus before real census',paths);pub=read(R/'PUBLISHED1067.json');pub['null_'+name]=h;write(R/'PUBLISHED1067.json',pub)
  parent(name)
  h=checkpoint(f'1067 complete fixed {name} Eye and genre-decoy census',[str(R/f'GROUP_{name}_real_1067.json'),str(R/f'GROUP_{name}_decoy_1067.json'),str(R/f'EYE_{name}_1067.json'),str(R/'EYE_CENSUS1067.json'),str(R/'PUBLISHED1067.json'),str(R/'CLOCK1067.jsonl')]);pub=read(R/'PUBLISHED1067.json');pub['census_'+name]=h;write(R/'PUBLISHED1067.json',pub)
 clock('stage3_complete',candidates=len(f['candidates']))
if __name__=='__main__':main()
