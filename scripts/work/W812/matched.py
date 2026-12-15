"""Follow-up 3. Reuse W782 rejection sampling on W812 streams."""
from common import S, L, save, IDS, source, ROOT, GEN
from run import trial
from solve import Budget
import ast
import ctypes as ct
import types
import sys
import re


def previous():
    # Optional resume of an interrupted run. Only whole checked cells
    # logged by run.menu are eligible, and never a capped cell.
    lines=(GEN/'conditional_log').read_text().splitlines()
    result={}
    for line in lines:
        tag,cid,cpu,h=line.split(' ',3)
        counts=[ast.literal_eval(s or '{}') for s in re.findall(r'Counter\(([^)]*)\)',h)]
        assert len(counts)==3
        result[tag,int(cid)]=counts
    assert len(result)==183 and float(cpu)<115
    return result


if __name__=='__main__':
    text,starts=source()
    offsets=(ct.c_int*len(starts))(*starts)
    path=ROOT/'scripts/work/W782/conditional.py'
    module=types.ModuleType('conditional')
    code=path.read_text().split('def main():')[0].replace('from frontier import last','')
    exec(compile(code,str(path),'exec'),module.__dict__)
    assert module.rng is S.rng
    resume='--resume' in sys.argv
    reuse=previous() if resume else {}
    budget=Budget(35 if resume else 150)
    raw=L.eye_wires()
    draws={}
    rows=[]
    for mode in 'RH':
        for name,draw,w,d in module.accepted(raw,mode):
            draws[name]=draw
            for cid in IDS:
                c=S.cell(cid,d)
                ys,events=S.traces(c,w)
                assert ys is not None and all(e[-1] for e in events)
                if (name,cid) in reuse:
                    counts=reuse.pop((name,cid))
                else:
                    row=trial(c,text,offsets,[ys[i][:64] for i in (0,6)],[w[0],w[6]],budget)
                    counts=[s['pairs'] for s in row['stages']]
                rows.append(dict(packet=name,cid=cid,events=events,pairs=counts))
            print(name,draw,budget.elapsed(),flush=True)
    assert not reuse and len(rows)==16*len(IDS)
    budget.check()
    save('matched',dict(rows=rows,proposals=draws,cpu=budget.elapsed(),initial_cap=115 if resume else 0))
