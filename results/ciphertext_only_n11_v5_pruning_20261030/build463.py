"""Create a separate v5 tree; frozen v4 sources are never modified."""
import json,subprocess
import common463 as c
c.install()

def build():
    c.clock('stage1_before')
    old=(c.FROZEN/'search349.cpp').read_text()
    new=old.replace('// Step349 v4:', '// Step463 v5: exact source-support pruning plus349 v4:')
    new=new.replace('Vec bodyorder;array<Vec,3> bodyorders;', '#include "support463.hpp"\nVec bodyorder;array<Vec,3> bodyorders;')
    new=new.replace('if(letter<0){', '''if(pruning463&&!support463(st)){
  ++support_rejections463;
  // A conservative dependency: every assigned action and the permanent base.
  // This retains v4 conflict soundness even for cross-body source constraints.
  unsigned reason=base;for(int j=0;j<a;j++)if(chosen[j]>=0)reason|=1u<<j;
  return reason;
 }
 if(letter<0){''',1)
    new=new.replace('sites.resize(n);iota(sites.begin()', 'read_source463(in);\n sites.resize(n);iota(sites.begin()')
    new=new.replace('<<",\\\"seconds\\\":"<<chrono', '<<",\\\"source_support_tests\\\":"<<support_tests463<<",\\\"source_support_rejections\\\":"<<support_rejections463<<",\\\"seconds\\\":"<<chrono')
    (c.ROOT/'search463.cpp').write_text(new)
    builds=[]
    for version,path in [('v4',c.FROZEN/'search349.cpp'),('v5',c.ROOT/'search463.cpp')]:
        target=c.ROOT/f'generated/search_{version}'
        cmd=['clang++','-std=c++17','-O3',str(path),'-o',str(target)]
        r=subprocess.run(cmd,capture_output=True,text=True,check=True)
        builds.append(dict(version=version,source=c.digest(path),binary=c.digest(target),command=cmd,stderr=r.stderr))
    c.save('BUILD.json',dict(rows=builds,checkpoint=c.clock('stage1_build_checkpoint')))

if __name__=='__main__':build()
