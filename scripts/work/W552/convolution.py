"""Reconcile both complete integer capacity tables under W4 demand."""
import json
import os
from pathlib import Path
import subprocess
import time
from test_screen import OUT,digest,eye

def main():
    before = time.perf_counter()
    temp = Path('generated/work_W552').resolve()
    env = dict(os.environ,TMPDIR=str(temp),CLANG_MODULE_CACHE_PATH=str(temp/'clang'))
    source = Path(__file__).with_suffix('.cpp')
    prog = temp/'convolution'
    compiler = Path('/Library/Developer/CommandLineTools/usr/bin/clang++')
    subprocess.run([str(compiler) if compiler.exists() else 'clang++','-O3','-std=c++17',
                    str(source),'-o',str(prog)],env=env,check=True)
    data = dict(executable=dict(bytes=prog.stat().st_size,sha256=digest(prog)))
    assert len(set(eye()[7]))==68
    for name in ['dual','partitions']:
        receipt = json.loads((OUT/(name+'_check.json')).read_text())
        vals = receipt.get('curve') or [0]+receipt['values']
        line = ' '.join(str(v if v is not None else -500000000) for v in vals)+'\n'
        r = subprocess.run([str(prog)],input=line,capture_output=True,check=True,text=True,env=env)
        states = list(map(int,r.stdout.split()))
        assert len(states)==17
        data[name] = dict(by_gain=states,unrestricted=max(states),restricted=states[-1],
                          required=receipt.get('total') or receipt['aggregate'])
        print(name,data[name])
    data['seconds'] = time.perf_counter()-before
    (OUT/'convolution.json').write_text(json.dumps(data,indent=2)+'\n')


if __name__=='__main__':
    main()
