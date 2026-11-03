"""Recreate the verified portable toolchain from its committed official release pins.
Never installs a global Java, Ghidra, compiler, or package manager.
Initial release selection used GitHub's official /releases/latest APIs; TOOLCHAIN.json
freezes that selection. JDK 21 is retained; Ghidra 12.2 additionally requires JDK 25.
"""
from pathlib import Path
import hashlib,json,os,shutil,subprocess,tarfile,zipfile
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'results/eye_counter_trace_20261103'
GEN=OUT/'generated';TOOLS=GEN/'tools'
def main():
    TOOLS.mkdir(parents=True,exist_ok=True);(GEN/'tmp').mkdir(exist_ok=True)
    env=os.environ.copy();env['TMPDIR']=str(GEN/'tmp')
    pins=json.loads((OUT/'TOOLCHAIN.json').read_text())
    for row in pins['downloads']:
        p=ROOT/row['file'];url=row['release_url'].replace('/tag/','/download/')+'/'+p.name
        if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest()!=row['sha256']:
            subprocess.run(['curl','-fL','--retry','2','--max-time','900','-o',str(p),url],check=True,env=env)
        assert hashlib.sha256(p.read_bytes()).hexdigest()==row['published_sha256']
        if p.name.endswith('.zip'):
            with zipfile.ZipFile(p) as z:
                z.extractall(TOOLS)
                for m in z.infolist():
                    f=TOOLS/m.filename;mode=m.external_attr>>16
                    if f.is_file() and mode&0o111:f.chmod(mode&0o777)
        else:
            with tarfile.open(p) as t:t.extractall(TOOLS,filter='data')
    gh=next(TOOLS.glob('ghidra_*_PUBLIC'));src=gh/'Ghidra/Features/Decompiler/src/decompile/cpp'
    subprocess.run(['make','-j1','ghidra_opt','CXX=clang++ -std=c++17','ARCH_TYPE=-arch arm64','ADDITIONAL_FLAGS=-mmacosx-version-min=13.0','OSDIR=mac_arm_64'],cwd=src,env=env,check=True)
    dest=gh/'Ghidra/Features/Decompiler/os/mac_arm_64';dest.mkdir(parents=True,exist_ok=True);shutil.copyfile(src/'ghidra_opt',dest/'decompile');(dest/'decompile').chmod(0o755)
    for build,name in [('oct2020','noita.exe'),('oct2020','noita_dev.exe'),('current','noita.exe')]:
        d=GEN/build;d.mkdir(exist_ok=True);shutil.copyfile(Path('/Users/vycdev/noita_game')/build/name,d/name)
if __name__=='__main__':main()
