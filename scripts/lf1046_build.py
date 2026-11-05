from lf1046_io import *
clock('stage1_build_before')
for src,out in [('lf1046_roots.cpp','roots'),('lf1046_checker.cpp','checker')]:
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts'/src),'-o',str(G/out)],check=True)
src=(ROOT/'scripts/cl1030_null_detect.cpp').read_text()
src=src.replace('extern "C" {','extern "C" {\nint lengths1046[9];\nvoid set_lengths1046(const int* p){std::copy(p,p+9,lengths1046);}')
src=src.replace('int L[]={98,102,117,101,136,123,118,119,113},O[9]={0};','int L[9],O[9]={0};std::copy(lengths1046,lengths1046+9,L);')
# Keep task-owned source reviewable and pin its precise adaptation.
(ROOT/'scripts/lf1046_null_detect.cpp').write_text(src)
subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/cl1030_null_kernel.cpp'),str(ROOT/'scripts/lf1046_null_detect.cpp'),'-o',str(G/'null947.dylib')],check=True)
write(R/'BUILD1046.json',dict(tables=[table(7,2),table(83,27),table(83,30)],binaries=[pin(G/s)for s in ['roots','checker','null947.dylib']]))
clock('stage1_build_complete')
