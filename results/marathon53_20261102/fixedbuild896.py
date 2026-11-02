from common896 import *
s=(D/'source_native878.cpp').read_text();s=s[:s.index('extern "C" int null759')]
s=s[s.index('#include'):].replace('sample759(int A,int Q,','samplefixed896(int A,int Q,const int* fixed,')
s=s.replace('for(int g=0;g<Q;g++)values[g]=rng()%A;','for(int g=0;g<Q;g++)values[g]=fixed[g]>=0?fixed[g]:rng()%A;')
s=s.replace('for(int sweep=0;sweep<32;sweep++)for(int g=0;g<Q;g++){','for(int sweep=0;sweep<32;sweep++)for(int g=0;g<Q;g++){\n  if(fixed[g]>=0)continue;')
(D/'fixed_native896.cpp').write_text(s)
tic=time.monotonic();subprocess.run(['clang++','-std=c++17','-O3','-dynamiclib',str(D/'fixed_native896.cpp'),'-o',str(G/'fixed896.dylib')],check=True)
checkpoint('fixed_build_complete',seconds=time.monotonic()-tic)
