"""Pre-repair isolated profiling; historical puzzle runner remains untouched."""
from cb1129_runner import *
def parse1122(ref):
 p=ROOT/ref['result']['input']['path'];assert sha(p)==ref['result']['input']['sha256']
 lines=p.read_text().splitlines();h=list(map(float,lines[0].split()));ne=int(h[4]);B=int(h[5]);at=2+ne
 ct=[list(map(int,s.split()))[1:] for s in lines[at:at+B]]
 crib=[list(map(int,s.split())) for s in lines[at+B:at+2*B]]
 return ct,crib

def main():
 clock('stage1_diagnosis_before')
 old=read(ROOT/'results/cribbatch_1127_20261106/FAILED_CONTROL1127.json');ref=old['first_differing_call'];ct,crib=parse1122(ref);m=next(x['model'] for x in read(R/'MEMBERS1129.json') if x['uid']==ref['uid'])
 (R/'DIAGNOSIS1129.md').write_text('''# DIAGNOSIS1129 — written before runner repairs

The isolated call is pilot_r18_wrong2_c6_u253. Historical 1122 completed EMPTY at 2,439 nodes / 6.602019291 search seconds / 6.680135208 wall seconds. 1127 capped at 1,024 nodes / 12.531572625 seconds. A cap is UNKNOWN and does not contradict a completed empty set. Checking only every 256 nodes allowed 2.531573 seconds overshoot. Historical cost per visited node is 2.706855 ms versus 12.237864 ms in 1127, but the two search orders differ.

1122 sets its steady-clock search start after input parsing, model/circuit construction and application of supplied naming/map/crib constraints. Its elapsed search includes DFS, propagation, physical deck walks, learning and backtrack undo; it excludes construction, output serialization, and the unused probe object constructed after search. Its subprocess wall time includes these. The repaired search cap uses this same placement; end-to-end pricing includes everything.

Before altering search, rerun the old call alone with the original 10 s / 10 million-node caps, then an instrumented copy. Profiling records source, map, gate and matching task time, undo and total elapsed. Generated instrumentation does not change logical decisions; it adds timing overhead and cannot serve as a speed claim. Source pins and results follow in DIAGNOSTIC_PROFILE1129.json. No Eye input is involved.
''')
 # Original code is compiled into our owned generated directory, never modified.
 src=ROOT/'scripts/cb1127_native.cpp';bin=G/'old_batch';subprocess.run(['clang++','-O3','-std=c++17',str(src),'-o',str(bin)],check=True)
 p=G/'diagnosis/isolated.txt';p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('w') as f:f.write('1\n');serialize_block(f,m,ct,[dict(label='discrepant_old',crib=crib,seconds=10)])
 def call(binary,name):
  out=p.with_name(name+'.jsonl');t=time.perf_counter()
  with p.open() as f,out.open('w') as o:subprocess.run([str(binary)],stdin=f,stdout=o,check=True)
  return dict(wall_seconds=time.perf_counter()-t,result=read(out),output=pin(out))
 baseline=call(bin,'baseline')
 text=src.read_text();text=text.replace('using Bits=','double profile_ns[5]={};\nstruct Meter{int k;chrono::steady_clock::time_point t;Meter(int x):k(x),t(chrono::steady_clock::now()){} ~Meter(){profile_ns[k]+=chrono::duration<double,nano>(chrono::steady_clock::now()-t).count();}};\nusing Bits=')
 text=text.replace('void undo(size_t mark){','void undo(size_t mark){Meter meter(4);')
 text=text.replace('auto [type,oi]=tasks[ti];','auto [type,oi]=tasks[ti];Meter meter(type);')
 text=text.replace('int main(){','int main(){').replace('E.run(label,seconds,cap,crib,fn,fh);','E.run(label,seconds,cap,crib,fn,fh);cerr<<"PROFILE";for(double x:profile_ns)cerr<<" "<<x/1e9;cerr<<endl;')
 ps=G/'diagnosis/profile.cpp';ps.write_text(text);pb=G/'profile_batch';subprocess.run(['clang++','-O3','-std=c++17',str(ps),'-o',str(pb)],check=True)
 out=p.with_name('profile.jsonl');err=p.with_name('profile.txt');t=time.perf_counter()
 with p.open() as f,out.open('w') as o,err.open('w') as e:subprocess.run([str(pb)],stdin=f,stdout=o,stderr=e,check=True)
 profile=dict(wall_seconds=time.perf_counter()-t,result=read(out),timings=err.read_text(),output=pin(out),source=pin(ps))
 write(R/'DIAGNOSTIC_PROFILE1129.json',dict(call=ref['result']['label'],old_source=pin(src),historical=ref['result'],baseline=baseline,instrumented=profile,columns=['source','shared_map','gate','matching','undo'],Eye_reads=0))
 clock('stage1_diagnosis_complete',baseline_seconds=baseline['result']['seconds'],profile=profile['timings'])
if __name__=='__main__':main()
