from nfn994_common import *
def main():
 clock('stage0_pins_before');rows=[]
 paths=['scripts/lfn981_engine.cpp','scripts/lfn981_model.py','scripts/lfn981_controls.py','scripts/cll988_engine.cpp','scripts/cll988_fallback_engine.cpp','scripts/cll988_fallback_models.py','scripts/cll988_fallback_build.py','scripts/fpm991_engine.cpp','scripts/fpm991_models.py','scripts/fpm991_physical.py','scripts/fpm991_generate.py','scripts/fpm991_nulls.py','scripts/lfn981_null_kernel.cpp','scripts/lfn981_null_detect.cpp','scripts/alph967_models.py','scripts/alph969_shortmodel.py','scripts/c1k1_eye_frame933.py','results/leading_free_naming_981_20261103/ENGINE_SPEC981.md','results/cl_lookahead_988_20261104/FALLBACK_FREEZE988.json','results/free_prior_menu_991_20261104/FREEZE991.json','results/free_prior_menu_991_20261104/FREEZE991_V2.json','results/free_prior_menu_991_20261104/CORRECTION991_V2.json','results/free_prior_menu_991_20261104/PINS991.json','results/c1k1_eye_run_20261102/EYE_INPUT933.md','results/c1k1_eye_run_20261102/INPUT_RECEIPT.json']
 receipt=read(ROOT/paths[-1]);packet=ROOT/'results/c1k1_eye_run_20261102/generated/EYE_INPUT.json'
 if packet.exists():
  h=sha(packet);assert h==receipt['packet_sha256'] and h.startswith('92163ee3');rows.append(dict(path=str(packet.relative_to(ROOT)),sha256=h,hash_only=True))
 else:rows.append(dict(path=str(packet.relative_to(ROOT)),missing=True,expected=receipt['packet_sha256'],regenerate_in_stage4_only=True))
 for p in paths:rows.append(dict(path=p,sha256=sha(ROOT/p)))
 write(R/'PINS994.json',dict(start_utc=START.isoformat(),rows=rows,eye_values_read=False,owned=['scripts/nfn994_*','results/numeric_free_naming_994_20261104/','notes/NUMERIC_FREE_NAMING_20261104.md','notes/pending/step994_IDEAS_ROWS.md'],discovery_correction='Initial filename-only rg --files enumeration included results before exact path lists were established. No private fixture, Eye values or historical answer content was read; subsequent reads are exact allowlisted files.'))
 clock('stage0_pins_checkpoint',pins=len(rows))
if __name__=='__main__':main()
