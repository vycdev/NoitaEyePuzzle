"""Pins and literal historical replay, with no Eye input access."""
from mo1003_common import *
def main():
 clock('stage0_begin')
 files=['scripts/fpm991_engine.cpp','scripts/fpm991_search.py','scripts/fpm991_models.py','scripts/fpm991_physical.py','scripts/a30fn993_engine.cpp','scripts/a30fn993_search.py','scripts/a30fn993_models.py','scripts/a30fn993_physical.py','scripts/lfn981_engine.cpp','scripts/lfn981_model.py','scripts/clrt992_engine.cpp','scripts/clrt992_controls.py','scripts/n1x995_baseline.cpp','scripts/n1x995_engine_r2.cpp','scripts/n1x995_cp.py','scripts/c1k1_eye_frame933.py','results/c1k1_eye_run_20261102/EYE_INPUT933.md','scripts/lfn981_null_kernel.cpp','scripts/lfn981_null_detect.cpp','scripts/fpm991_nulls.py','scripts/clrt992_nulls.py','results/leading_free_naming_981_20261103/ENGINE_SPEC981.md']
 paths=[ROOT/p for p in files]
 paths += [S991/'generated/inputs/GATEV2_M61_A4_p0_m0246.in',S991/'generated/outputs/GATEV2_M61_A4_p0_m0246.jsonl',S991/'generated/tables/M61_A4.actions',S993/'generated/tables/M61_A4.actions',S995/'generated/inputs/anatomy_p0.in',S995/'generated/outputs/anatomy_p0.jsonl',S995/'PILOT995.json',S995/'WALL995.json']
 missing=[str(p)for p in paths if not p.exists()]
 write(R/'PINS1003.json',dict(rows=[dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size)for p in paths if p.exists()],missing=missing,eye_read_or_hash=False))
 assert not missing,missing
 for source,name in [('fpm991_engine.cpp','replay_a27'),('n1x995_engine_r2.cpp','replay_995')]:
  dst=ROOT/'scripts'/('mo1003_'+name+'.cpp');dst.write_bytes((ROOT/'scripts'/source).read_bytes())
  subprocess.run(['clang++','-O3','-std=c++17',str(dst),'-o',str(G/name)],check=True,capture_output=True)
 gate=parse(paths[len(files)])
 hits,s=call('replay991_gate0',gate,G/'replay_a27',S991/'generated/tables/M61_A4.actions')
 old=[json.loads(s)for s in paths[len(files)+1].read_text().splitlines()]
 assert hits==old[:-1]and s['status']==old[-1]['status']and s['nodes']==old[-1]['nodes']
 wall=parse(S995/'generated/inputs/anatomy_p0.in','995')
 hits2,s2=call('replay995_wall0',wall,G/'replay_995','-',format='995')
 assert not hits2 and s2['status']=='UNKNOWN'
 write(R/'REPLAY1003.json',dict(passed=True,gate=s,wall=s2,gate_ordered_witnesses_and_exhaustive_nodes_identical=True,wall_cap_not_expected_to_match_timed_node_count=True))
 clock('stage0_complete')
if __name__=='__main__':main()
