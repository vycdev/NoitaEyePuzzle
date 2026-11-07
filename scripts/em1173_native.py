from em1173_common import *
if sys.argv[1]=='compile':os.execvp('clang++',['clang++','-std=c++17','-O3','-DNDEBUG','scripts/em1173_search.cpp','-o',str(G/'search')])
else:os.execv(str(G/'search'),[str(G/'search'),*sys.argv[1:]])
