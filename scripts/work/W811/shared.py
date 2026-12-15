"""Load only W811 inputs and the specified earlier definitions. Run with python -B."""
import ast
import random
import sys
from pathlib import Path
from types import SimpleNamespace
from collections import Counter

import numpy as np

HERE = Path(__file__).resolve().parent
WORK = HERE.parent
ROOT = HERE.parents[2]
TMP = ROOT / 'generated/work_W811'
OUT = ROOT / 'results/work/W811'
TMP.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)

# Relocate the old setup (including W758F's import-time output) within W811.
path = WORK / 'W794/base.py'
src = path.read_text().replace('generated/work_W794', 'generated/work_W811')
src = src.replace('results/work/W794', 'results/work/W811')
env = dict(__name__='w811_import', __file__=str(path))
original_search = sys.path.copy()
try:
    exec(compile(src, str(path), 'exec'), env)
finally:
    # The earlier setup prepends several of its own directories. Keep local names local.
    sys.path[:] = original_search
B = SimpleNamespace(**env)
assert B.OUT == OUT and B.TMP == TMP
F = B.selected('W794/fresh.py', ['histories', 'injections', 'source'], dict(np=np))
tree = ast.parse((WORK/'W794/fresh.py').read_text())
tree.body = [a for a in tree.body if isinstance(a,ast.Assign)
             and isinstance(a.targets[0],ast.Name) and a.targets[0].id in ('TREE','SPLICE','FIRST')]
F.update(L=B.L,LEN=B.LEN,NCLK=B.NCLK)
exec(compile(tree, 'W794/fresh.py', 'exec'), F)
F["FIRST"][1].append((0,49))  # c50, the explicit append after the assignments in fresh.py
T = SimpleNamespace(**B.selected('W794/decide.py',
    ['training','tails','model','evaluate','by_frequency','summarize'],dict(np=np,Counter=Counter)))
C = SimpleNamespace(**B.selected('W794/controls.py',['inspect','check_pack','nc_replay'],env.copy()))
V = B.selected('W794/partition.py',['contract'],{})['contract']
tree = ast.parse((WORK/'W763/w763lib.py').read_text())
tree.body = [a for a in tree.body if isinstance(a,ast.ClassDef) and a.name=='Book'
             or isinstance(a,ast.Assign) and isinstance(a.targets[0],ast.Name) and a.targets[0].id=='VOWELS']
voc = dict(np=np,L=B.X.L)
exec(compile(tree,'W763/w763lib.py','exec'),voc)


def rng(*parts):
    return random.Random('/'.join(map(str,(811,)+parts)))


def gen(*parts):
    return np.random.default_rng(rng(*parts).getrandbits(128))


def book(lang):
    code, alpha = B.L.TEXT[lang]
    text = ''.join(alpha[j] for j in code)
    words = text.split(' ')
    split = len(words)//2
    left = ' '.join(words[:split])
    v = voc['Book'](lang+str(len(alpha)),left)
    cnt = Counter(words[:split])
    assert sorted(cnt) == v.vocab and v.alpha == alpha
    assert Counter(left[i:v.te[i]] for i in v.starts) == cnt
    sp = len(alpha)-1
    assert code[len(left)] == sp
    right = bytes(code[len(left)+1:])
    assert right.split(bytes([sp])) == [bytes(map(alpha.index,w)) for w in words[split:]]
    return cnt, right, alpha


if __name__ == '__main__':
    files = list(B.INPUT.values())+[WORK/(w+'.py') for w in (
        'W679/w679','W721/w721lib','W758F/w758flib','W763/w763lib','W765/w765lib',
        'W766/w766lib','W767/w767lib','W772/w772lib','W773/w773lib','W773/posthoc',
        'W778/common','W778/own_plants','W780/model','W794/base','W794/fresh',
        'W794/decide','W794/partition','W794/controls')]
    data = {}
    for lang in B.LANG:
        cnt,right,alpha = book(lang)
        data[lang]=dict(left=sum(cnt.values()),vocab=len(cnt),lengths=Counter(map(len,cnt)),
                        right=right.count(bytes([len(alpha)-1]))+1,chars=len(right))
    print(data,B.LEN,len(B.I),len(B.NEXT),F['TREE'],F['FIRST'],B.READ)
    B.dump('inputs',dict(header=B.header,books=data,readers=B.SPEC,edits=B.EDITS,runs=B.RUNS,
        outside=len(B.I),adjacent=len(B.NEXT),python=sys.version,numpy=np.__version__,
        files={str(f.relative_to(ROOT)):B.receipt(f) for f in files}))
