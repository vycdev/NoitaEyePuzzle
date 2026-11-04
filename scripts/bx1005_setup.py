from bx1005_common import *
def main():
 clock('stage0_begin')
 files=['scripts/mo1003_engine.cpp','results/middle_out_1003_20261104/ENGINE_SPEC1003.md','results/middle_out_1003_20261104/STATE_AT_COPY1003.md','scripts/fpm991_engine.cpp','scripts/a30fn993_engine.cpp','scripts/fpm991_physical.py','scripts/a30fn993_physical.py','scripts/c1k1_eye_frame933.py','results/c1k1_eye_run_20261102/EYE_INPUT933.md','scripts/fpm991_nulls.py','scripts/lfn981_null_kernel.cpp','scripts/lfn981_null_detect.cpp','scripts/mo1003_reference.cpp','scripts/mo1003_physical_cl.py','scripts/mo1003_physical_a30.py']
 paths=[ROOT/p for p in files]+[S991/'generated/inputs/GATEV2_M61_A4_p0_m0246.in',S991/'generated/outputs/GATEV2_M61_A4_p0_m0246.jsonl',S991/'generated/tables/M61_A4.actions',S993/'generated/tables/M61_A4.actions',S1003/'generated/inputs/pilot_middle_p0.in',S1003/'generated/outputs/pilot_middle_p0.jsonl',S1003/'generated/inputs/pilot_middle_p1.in',S995/'generated/inputs/anatomy_p0.in',S995/'generated/inputs/anatomy_p1.in',S981/'generated/answers/ladder2_0.json',S981/'generated/answers/ladder2_1.json']
 assert all(p.exists()for p in paths),[str(p)for p in paths if not p.exists()]
 write(R/'PINS1005.json',dict(rows=[dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size)for p in paths],eye_values_read_or_hashed=False))
 for src,dst in [('mo1003_engine.cpp','middle.cpp'),('mo1003_reference.cpp','reference.cpp'),('fpm991_engine.cpp','gate.cpp'),('mo1003_physical_cl.py','physical_cl.py'),('mo1003_physical_a30.py','physical_a30.py'),('fpm991_physical.py','physical_a27.py')]:
  (ROOT/'scripts'/('bx1005_'+dst)).write_bytes((ROOT/'scripts'/src).read_bytes())
 for name in ['middle','reference','gate']:
  subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts'/f'bx1005_{name}.cpp'),'-o',str(G/name)],check=True,capture_output=True)
 p,ex=parse(S991/'generated/inputs/GATEV2_M61_A4_p0_m0246.in');hs,s=call('replay991_gate0',p,G/'gate',S991/'generated/tables/M61_A4.actions')
 old=[json.loads(x)for x in (S991/'generated/outputs/GATEV2_M61_A4_p0_m0246.jsonl').read_text().splitlines()]
 assert hs==old[:-1]and s['nodes']==old[-1]['nodes']and s['status']==old[-1]['status']
 p,ex=parse(S1003/'generated/inputs/pilot_middle_p0.in');hs,m=call('replay1003_pilot0',p,G/'middle','-',extra=ex)
 assert not hs and m['status']=='UNKNOWN'and not m['exhaustive']
 write(R/'REPLAY1005.json',dict(passed=True,gate=s,middle=m,gate_exact_ordered_witness_and_nodes=True,timed_middle_nodes_not_expected_equal=True))
 clock('stage0_complete')
if __name__=='__main__':main()
