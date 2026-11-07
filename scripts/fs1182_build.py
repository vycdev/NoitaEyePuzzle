from fs1182_common import *
os.execvp('clang++',['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/fs1182_native.cpp'),'-o',str(G/'fs1182.dylib')])
