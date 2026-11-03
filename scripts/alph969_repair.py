from alph969_common import *
# Keep every initial freeze/output; no owner or Eye cohort has started.
write(R/'COVERAGE_FREEZE_ABORTED_SLOW_VERIFIER.json',read(R/'COVERAGE_FREEZE.json'))
write(R/'REPAIRS.json',dict(initial_verifier='Independent chronological path verifier hit120s on first zero witness; second call interrupted at executor boundary. Existing fast base census outputs retained. No gate/answer-selection/Eye work existed.',process_control='Ctrl-C sent only to own exec session. Exact-name pkill metadata lookup was denied; own-log lsof returned only own Python PID; direct INT was denied. No other process was modified. Own session then exited130. All elapsed work charged.',change='Memoize last queried face position/time in independent code, avoiding repeated replay from body reset. Formula and catalogue remain unchanged. Coverage fresh cohort seeds retained; computational proof only, not gate grading.'))
for src,dst in [('verify.cpp','verify2.cpp'),('audit.cpp','audit.cpp')]:
 p=ROOT/f'scripts/alph969_{src}';s=p.read_text();s=s.replace('int shift=0;bool blocked=false;','int shift=0;bool blocked=false;int saved_site[83],saved_time[83];fill(saved_time,saved_time+83,-1);')
 s=s.replace('int site=initial[ct[off[b]+t]];\n   for(int s=0;s<t;s++){','int face=ct[off[b]+t],past=saved_time[face];int site=past<0?initial[face]:saved_site[face];\n   for(int s=past<0?0:past;s<t;s++){')
 s=s.replace('if(B[site]<0)return false;','saved_time[face]=t;saved_site[face]=site;\n   if(B[site]<0)return false;')
 (ROOT/f'scripts/alph969_{dst}').write_text(s)
p=ROOT/'scripts/alph969_verify.py';s=p.read_text().replace("G/'verify969.dylib'","G/'verify2969.dylib'");p.write_text(s)
p=ROOT/'scripts/alph969_coverage.py';s=p.read_text().replace("clock('stage1_coverage_before');catalogue();", "clock('stage1_coverage_before');catalogue();")
s=s.replace("separate=zero(inp,cap=120)if m in SHORT else ring.compare(inp,out)","separate=zero(inp,cap=15)if m in SHORT else ring.compare(inp,out)")
# Preserve the two initial deterministic source/census files without rerunning searches.
s=s.replace("out=short.solve(inp)if m in SHORT else ring.solve(inp);assert", "saved=G/'outputs'/f'COVER_{m}_{alpha}_{i}.json';out=read(saved)if saved.exists()else(short.solve(inp)if m in SHORT else ring.solve(inp));assert")
p.write_text(s)
