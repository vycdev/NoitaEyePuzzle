"""Build the capacity certificate, using local-only compiler output."""
import subprocess
import os
import json
import time
from test_screen import LANG, OUT, digest
from screen import book
from pathlib import Path


def main():
    before = time.perf_counter()
    temp = Path('generated/work_W552').resolve()
    env = dict(os.environ,TMPDIR=str(temp),CLANG_MODULE_CACHE_PATH=str(temp/'clang'))
    source = Path(__file__).with_suffix('.cpp')
    prog = temp/'waste'
    compiler = Path('/Library/Developer/CommandLineTools/usr/bin/clang++')
    subprocess.run([str(compiler) if compiler.exists() else 'clang++','-O3','-std=c++17',str(source),'-o',str(prog)],env=env,check=True)
    data = dict(executable=dict(bytes=prog.stat().st_size,sha256=digest(prog)))
    for lang in LANG:
        verses = book(lang)[0]
        abc = sorted(set(''.join(verses)))
        assert len(abc)<=28
        chart = str.maketrans({x:chr(65+i) for i,x in enumerate(abc)})
        lines = '\n'.join(t.translate(chart) for t in verses)+'\n'
        output = subprocess.run([str(prog)],input=lines,capture_output=True,check=True,text=True,env=env)
        rows = data[lang] = []
        pending = []
        for line in output.stdout.splitlines():
            mark,*fields = line.split()
            nums = list(map(int,fields))
            if mark=='P':
                pending.append(nums)
                continue
            assert mark=='R'
            r = dict(zip(['eligible','raw','queries','masks','open','min_margin','index'],nums))
            assert r['open']==len(pending)
            r['examples'] = pending[:3]
            rows.append(r)
            pending = []
        assert len(rows)==50
        for block in (rows[:30],rows[30:]):
            print(lang,{k:sum(r[k] for r in block) for k in ('eligible','raw','queries','masks','open')},flush=True)
    data['seconds'] = time.perf_counter()-before
    (OUT/'waste.json').write_text(json.dumps(data,indent=2)+'\n')


if __name__=='__main__':
    main()
