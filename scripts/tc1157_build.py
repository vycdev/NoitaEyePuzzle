"""Build one task-owned native puzzle SAT helper with pinned public headers."""
from tc1157_common import *
import urllib.request

def main():
    clock('stage1_lazy_native_build_before');inc=G/'include';inc.mkdir(exist_ok=True)
    url='https://raw.githubusercontent.com/nlohmann/json/v3.11.3/single_include/nlohmann/json.hpp'
    header=inc/'json.hpp'
    if not header.exists():
        previous=ROOT/'generated/tc1154/include/json.hpp'
        header.write_bytes(previous.read_bytes() if previous.exists() else urllib.request.urlopen(url,timeout=25).read())
    import importlib.util
    spec=importlib.util.find_spec('z3');base=Path(spec.origin).parent
    command=['clang++','-O2','-std=c++17','-fintegrated-cc1','-I'+str(inc),'-I'+str(base/'include'),str(ROOT/'scripts/tc1157_native.cpp'),'-L'+str(base/'lib'),'-lz3','-Wl,-rpath,'+str(base/'lib'),'-o',str(G/'native1157')]
    start=time.monotonic();subprocess.run(command,check=True,timeout=120,cwd=ROOT,env=os.environ.copy())
    write(R/'NATIVE_BUILD1157.json',dict(status='PASS',command=command,seconds=time.monotonic()-start,source=pin(ROOT/'scripts/tc1157_native.cpp'),header=dict(url=url,**pin(header)),z3_headers=pin(base/'include/z3++.h') if (base/'include/z3++.h').is_relative_to(ROOT) else dict(path=str(base/'include/z3++.h'),sha256=hashlib.sha256((base/'include/z3++.h').read_bytes()).hexdigest()),binary=pin(G/'native1157'),z3_library=dict(path=str(base/'lib/libz3.dylib'),bytes=(base/'lib/libz3.dylib').stat().st_size,sha256=hashlib.sha256((base/'lib/libz3.dylib').read_bytes()).hexdigest()),threads=1,compiler_parent_timeout_seconds=120))
    clock('stage1_lazy_native_build_checkpoint')

if __name__=='__main__':main()
