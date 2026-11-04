"""Build only task-owned binaries with task-owned compiler temp/cache."""
from m73_1007_common import *
def main():
    commands=[['clang++','-O3','-std=c++17','-dynamiclib','scripts/m73_1007_engine.cpp','-o',str(G/'engine.dylib')],['clang++','-O3','-std=c++17','-dynamiclib','scripts/m73_1007_null_kernel.cpp','scripts/m73_1007_null_detect.cpp','-o',str(G/'null.dylib')]]
    for c in commands:subprocess.run(c,check=True,env=os.environ)
    write(R/'BINARIES1007.json',dict(commands=commands,rows=[dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size)for p in [G/'engine.dylib',G/'null.dylib']],compiler=subprocess.check_output(['clang++','--version'],text=True)))
if __name__=='__main__':stage('stage3_build',main)
