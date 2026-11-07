"""Compiler replaces timed child PID; no detached compiler descendants."""
from m102_1181_common import *
source,target=sys.argv[1:];os.execvp('clang++',['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts'/source),'-o',str(G/target)])
