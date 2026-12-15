"""Rebuild with undefined behavior checks, replay primary and controls."""
import os
from common import *


def main():
    job = tmp/'checked'
    job.mkdir(exist_ok=True)
    env = dict(os.environ)
    env['TMPDIR'] = str(tmp.resolve())
    env['CLANG_MODULE_CACHE_PATH'] = str((tmp/'modules').resolve())
    first = subprocess.check_output(['clang++', '--version']).decode().splitlines()[0]
    logs = {}
    single = dict(frontier='tiny', spacing='spacecheck', minimum='mincheck', phase='pcheck')
    batch = dict(distance='dc', shared='jointcheck', wide='widecheck', classes='truncheck',
                 variants='varcheck', alignment='aligncheck')
    start = time.perf_counter()
    for prog in ['decision', *single, *batch, 'loose']:
        exe = job/prog
        src = Path(__file__).with_name(prog+'.cpp')
        subprocess.run(['clang++', '-std=c++17', '-Wall', '-Wextra', '-O2',
                        '-fsanitize=undefined', '-fno-sanitize-recover=all', str(src),
                        '-o', exe], check=True, env=env)
        if prog == 'decision':
            names = ['tiny', 'plants', 'joins', 'comparisons', 'subset', 'full']
        elif prog == 'loose':
            names = ['full']
        else:
            names = [single.get(prog, batch.get(prog))]
        for name in names:
            ref = None
            for r in ([''] if prog == 'loose' else ['A', 'B']):
                args = [exe]
                if r:
                    args.append(r)
                copy = job/(prog+r+'.out')
                if prog == 'decision':
                    args.extend(['120', copy])
                elif prog in batch:
                    args.append(copy)
                with (tmp/(name+'.in')).open('rb') as f:
                    p = subprocess.run(args, stdin=f, stdout=subprocess.PIPE, check=True, timeout=160)
                lines = [line.split() for line in p.stdout.decode().splitlines()]
                if prog in batch:
                    assert copy.read_bytes() == (tmp/(name+r+'.bin')).read_bytes()
                if prog == 'decision':
                    assert copy.read_bytes() == (tmp/(name+r+'.txt')).read_bytes()
                    data = parse(p.stdout.decode())
                    if name in ['full', 'subset', 'comparisons']:
                        prior = json.loads((out/(name+'.json')).read_text())
                        assert prior.keys() == data.keys()
                        for tag, row in data.items():
                            for m, z in row.items():
                                old = prior[tag][m]
                                assert z['joins'] == old['joins']
                                for u, v in zip(z['sides'], old['sides'], strict=True):
                                    assert u['hits'] == v['hits']
                                    field = 'pair_drop' if m == 'free' and r == 'A' else 'first'
                                    assert {str(i):j for i,j in u['first'].items()} == v[field]
                if prog == 'loose':
                    prior = json.loads((out/'loose.json').read_text())['full']['rows']
                    assert len(prior) == len(lines)*2
                    for row in lines:
                        assert list(map(int,row[1:-1])) == prior[row[0]+'.0']+prior[row[0]+'.1']
                reduced = None
                if prog == 'frontier':
                    reduced = [x[:4] for x in lines]
                if prog == 'spacing':
                    reduced = [x[:-1] for x in lines]
                if prog == 'minimum':
                    reduced = [x[1] for x in lines if x[0] == 'end']
                if prog == 'phase':
                    reduced = [bool(int(x[-2])) for x in lines]
                if ref is not None:
                    assert ref == reduced
                ref = reduced
                logs[name+r+'/'+prog] = len(lines)
        print(prog, 'checked', flush=True)
    save('validate', dict(compiler=first, rows=logs, seconds=time.perf_counter()-start))


if __name__ == '__main__':
    main()
