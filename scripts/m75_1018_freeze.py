"""Check local persona novelty and record the pre-plant proposal freeze."""
from m75_1018_common import *
def main():
    clock('stage1_before');p=read(R/'PROPOSALS1018.json')
    notes=['MARATHON66_20261103.md','MARATHON67_20261103.md','MARATHON68_FORM_CRIBS_20261103.md','MARATHON69_20261103.md','MARATHON70_NOITA_NATIVE_20261104.md','MARATHON71_20261104.md','MARATHON72_NATURAL_CRIBS_20261104.md','MARATHON73_DECODE_ATTACKS_20261104.md','MARATHON74_FORM_SKELETON_20261104.md']
    matches={name:[n for n in notes if name.lower()in(ROOT/'notes'/n).read_text().lower()]for name in p['personas']}
    assert not any(matches.values());assert len(p['proposals'])>=6 and sum(r['novelty']=='NEW_SCOPED'for r in p['proposals'])>=3
    # Coordinates are previously published structural metadata, not a new Eye fit.
    path=ROOT/'results/repeat_map_soft_crib_inventory_20261029/SOFT_CRIBS.json'
    old=read(path);names=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
    pairs=[]
    for z in old['observed_passages']:
        a,s,e=z['a'];b,t,f=z['b'];assert e-s==f-t
        pairs.append([names.index(a),s,names.index(b),t,e-s])
    assert len(pairs)==18
    write(R/'STRUCTURE1018.json',dict(pairs=pairs,source_metadata_path=str(path.relative_to(ROOT)),source_metadata_sha256=sha(path),only_coordinates_used=True,warning='The old metadata explicitly enables zero hard plaintext constraints. Copied plaintext is an additional model hypothesis, not a forced reading.',mask=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13))
    write(R/'PERSONAS1018.json',dict(personas=p['personas'],exact_name_collisions=matches,prior_note_sha256={n:sha(ROOT/'notes'/n)for n in notes},before_plants=True,local_scope_only=True))
    write(R/'PROPOSAL_FREEZE1018.json',dict(proposals_sha256=sha(R/'PROPOSALS1018.json'),prior_sha256=sha(R/'PRIOR_CRIB_CUTS1018.md'),structure_sha256=sha(R/'STRUCTURE1018.json'),before_new_plants=True,new=3,extensions=3))
    clock('stage1_frozen',proposals=6,new=3)
if __name__=='__main__':main()
