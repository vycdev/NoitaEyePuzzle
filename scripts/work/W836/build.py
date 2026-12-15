"""Use W790's packet reader with W821's per-panel digits and result transport."""
import os
import subprocess
import sys
from pathlib import Path

here=Path(__file__).resolve().parent
gen=here.parents[2]/'generated/work_W836'
gen.mkdir(exist_ok=True,parents=True)
os.environ.update(TMPDIR=str(gen),CLANG_MODULE_CACHE_PATH=str(gen/'modules'))
h=(here.parent/'W790/common.h').read_text()
h=h.replace('vector<int> K;', 'vector<vector<int>> K;')
h=h[:h.index('        cin>>n; K.resize')]+'''
        Y.resize(np); K.resize(np);
        for(int p=0;p<np;p++){
            cin>>n; assert(n>0 && n<=160);
            Y[p].resize(n); K[p].resize(n);
            for(int& v:Y[p]) {cin>>v; assert(v>=0 && v<N);}
            for(int& k:K[p]) {cin>>k; assert(k>=0 && k<=A);}
            assert(K[p][0]==0);
        }
'''+h[h.index('        cin>>n; fixed'):]
# Successful paths are checked in Python with the W821 recursive physical check.
h=h[:h.index('            for(const auto& y:Y)')]+h[h.index('            printf(" %d",row)'):]
h=h.replace('    void check()', '''    void branch(){
        if(branches>=5000000) throw Timeout{};
        ++branches;
    }
    void check()''')
(gen/'common.h').write_text(h)
for name in sys.argv[1:] or ['boolean','records']:
    subprocess.run(['c++','-std=c++17','-O3','-Wall','-Wextra','-I',str(gen),
                    str(here/(name+'.cpp')),'-o',str(gen/name)],check=True)
