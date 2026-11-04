from gr1029_common import *
clock('stage1_profile_start')
s=(ROOT/'scripts/m76_1025_grow.cpp').read_text()
s=s.replace('bool closure(GrowthState&t){','uint64_t closeCalls=0,closeNanos=0,initCalls=0,selectNanos=0;\nbool closure(GrowthState&t){\n closeCalls++; auto tick=Clock::now(); struct Timer { Clock::time_point tick; ~Timer(){closeNanos+=chrono::duration_cast<chrono::nanoseconds>(Clock::now()-tick).count();}}timer{tick};')
s=s.replace('selectWord(w);GrowthState state{};initialize(state.s);','auto st=Clock::now(); selectWord(w);selectNanos+=chrono::duration_cast<chrono::nanoseconds>(Clock::now()-st).count(); GrowthState state{};initialize(state.s);initCalls++;')
s=s.replace('for(int step=0;step<(int)events.size();step++){','for(int step=0;step<min(3,(int)events.size());step++){')
s=s.replace('<<elapsed()<<"}\\n";\n}', '<<elapsed()<<",\\\"closure_calls\\\":"<<closeCalls<<",\\\"closure_seconds\\\":"<<closeNanos/1e9<<",\\\"parent_initializations\\\":"<<initCalls<<",\\\"select_seconds\\\":"<<selectNanos/1e9<<"}\\n";\n}')
(G/'profile.cpp').write_text(s)
subprocess.run(['clang++','-std=c++17','-O3','-I',str(ROOT/'scripts'),str(G/'profile.cpp'),'-o',str(G/'profile')],check=True)
p=ROOT/'results/marathon76_1025_20261104/generated/inputs/pilot_0_plant_grow.in'
out=G/'outputs/profile1025.jsonl'
with p.open()as f,out.open('w')as o:subprocess.run([str(G/'profile'),str(H13/'generated/models/A27_order5.bin')],stdin=f,stdout=o,check=True)
rows=[json.loads(x)for x in out.read_text().splitlines()]
write(R/'PROFILE1029.json',dict(status='PROFILED_UNCHANGED_LOGIC_FIRST_THREE_WAVES',source=pin(G/'profile.cpp'),output=pin(out),summary=rows[-1],historical=pin(ROOT/'results/marathon76_1025_20261104/generated/outputs/pilot_0_plant_grow.jsonl'),note='Timer-instrumented unchanged1025 grower; numerical logic unchanged, stop after wave2 (first8192 frontier). Whole run and nested closure/selection wall times; timer overhead included.'))
clock('stage1_profile_complete',summary=rows[-1])
