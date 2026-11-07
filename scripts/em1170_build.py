from em1170_common import *
subprocess.run(['clang++','-std=c++17','-O3','-DNDEBUG','scripts/em1170_cert.cpp','-o',str(G/'certifier')],check=True)
subprocess.run(['clang++','-std=c++17','-O3','-dynamiclib','scripts/em1170_viterbi.cpp','-o',str(G/'viterbi.dylib')],check=True)
