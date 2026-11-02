"""Additional explicit data-asset pins before the published Eye freeze."""
from form944_common import *
def main():
 clock('stage4_asset_pins_before');t=time.monotonic();p=R/'EYE_FREEZE.json';f=read(p);models=read(R/'SCORER_INPUTS.json')
 for A in [27,30]:assert sha(G/f'scorebooks/lm{A}.npy')==models['models'][str(A)]
 for row in models['T_books']:assert sha(G/f'scorebooks/text{row["book"]}.txt')==row['normalized_sha256']
 for q in sorted((G/'scorebooks').iterdir()):
  if q.is_file():f['files'][str(q.relative_to(ROOT))]=sha(q)
 for q in list(R.glob('SKELETON_*.md'))+[R/'SKELETON_INPUT.json',R/'SKELETON_CONTROLS.json',R/'MASK_WITNESSES.json',R/'GATE_POSITIVE_RECOUNT.json']:
  f['files'][str(q.relative_to(ROOT))]=sha(q)
 for rel,row in read(R/'PINS.json')['files'].items():assert sha(ROOT/rel)==row['sha256']
 # Keep the equality-only input pinned in the actual run's checked file list.
 f['files'][str((G/'EYE_INPUT.json').relative_to(ROOT))]=sha(G/'EYE_INPUT.json');write(p,f)
 write(R/'PRE_EYE_PRESERVATION.json',dict(historical_pins=len(read(R/'PINS.json')['files']),unchanged=True,scorer_assets_pinned=True,all_owned_scripts_sha256={str(q.relative_to(ROOT)):sha(q) for q in sorted((ROOT/'scripts').glob('form944_*')) if q.is_file()}))
 charge('stage4_additional_scorer_data_pins',time.monotonic()-t);clock('stage4_asset_pins_complete')
if __name__=='__main__':main()
