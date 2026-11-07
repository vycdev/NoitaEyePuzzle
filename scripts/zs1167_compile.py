"""Build one-thread native puzzle solver; atomic executable replacement."""
from zs1167_common import *
subprocess.run(['clang++','-std=c++17','-O3','-DNDEBUG','scripts/zs1167_native.cpp','-o',str(G/'zsucc.new')],check=True)
os.replace(G/'zsucc.new',G/'zsucc')
