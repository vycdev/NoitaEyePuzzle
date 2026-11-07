from em1170_common import *
target=sys.argv[1]
args={'cert':['-O3','-DNDEBUG','scripts/em1170_cert.cpp','-o',str(G/'certifier')],
      'viterbi':['-O3','-dynamiclib','scripts/em1170_viterbi.cpp','-o',str(G/'viterbi.dylib')],
      'null':['-O2','-dynamiclib','scripts/rt1065_native.cpp','-o',str(G/'independent.dylib')]}[target]
# Replace this Python child so libproc measures the compiler itself.
os.execvp('clang++',['clang++','-std=c++17',*args])
