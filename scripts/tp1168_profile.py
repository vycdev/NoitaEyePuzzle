"""One pre-fresh profiling fix: split large endpoint domains before naming endpoints."""
from tp1168_common import *

def apply():
    clock('stage1_profile_fix_before');dev=read(R/'DEVELOPMENT1168.json');arow=next(r for r in dev['rows'] if r['mode']=='A');assert all(r['status']=='CAPPED' for r in arow['rows'])
    source=ROOT/'scripts/tp1168_native.cpp';old=source.read_text();(G/'native_v0.cpp').write_text(old);(G/'native_v0').write_bytes((G/'native').read_bytes())
    needle='''if(kind==0){size_t count=len[index];std::vector<uint32_t> choices'''
    replacement='''if(kind==0&&len[index]>32){
    // Large complete-action guesses caused sparse-information branching walls.
    // Two disjoint endpoint subsets cover the parent exactly, and card paths
    // propagate after each split. Exact endpoint enumeration resumes at <=32.
    size_t count=len[index],middle=count/2;std::vector<uint32_t> parent(act[index].begin(),act[index].begin()+count);
    for(int half=0;half<2;half++){
      std::copy(parent.begin(),parent.end(),act[index].begin());size_t lo=half?middle:0,hi=half?count:middle;
      if(lo)std::rotate(act[index].begin(),act[index].begin()+lo,act[index].begin()+hi);
      len[index]=hi-lo;dirty[index]=true;
      bool done=dfs(depth+1,path+"s"+std::to_string(index)+"="+std::to_string(half)+";");restore(mark,old);if(done)return true;if(timed)return false;
    }
  }else if(kind==0){size_t count=len[index];std::vector<uint32_t> choices'''
    assert needle in old;source.write_text(old.replace(needle,replacement))
    from tp1168_sampler_patch import patch
    patch(source)
    start=time.monotonic();subprocess.run(['clang++','-O2','-std=c++17','-fintegrated-cc1','-I'+str(G/'include'),str(source),'-o',str(G/'native')],check=True,timeout=120)
    write(R/'PROFILE_FIX1168.json',dict(status='BUILT_REQUIRES_CONTROLS',diagnosis='Whole endpoint enumeration after sparse card-path information: about0.08–0.12nodes/s and5–7cell first-group replay horizons after300seconds.',single_fix='Split a large action domain into two exhaustive disjoint subsets, propagate both; resume exact endpoints at<=32.',before_source=pin(G/'native_v0.cpp'),after_source=pin(source),before_binary=pin(G/'native_v0'),after_binary=pin(G/'native'),build_seconds=time.monotonic()-start,development=pin(R/'DEVELOPMENT1168.json')))

if __name__=='__main__':apply()
