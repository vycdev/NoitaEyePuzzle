"""Order by approximate density. No decision is made from the score."""
import subprocess

from common import GEN, frames, CELLS, label, write, cpu
from eyes import problem


def plan(ev, d, k, rounds):
    lines = [f'{len(ev)} {k} {rounds}']
    lines += [f'{a} {s} {o} {g} {d[t]}' for t,a,s,o,g in ev]
    p = subprocess.run([GEN/'dense'],input='\n'.join(lines)+'\n',text=True,
                       capture_output=True,check=True)
    order, scores = p.stdout.splitlines()
    order = list(map(int,order.split()))
    assert sorted(order) == list(range(82))
    return dict(order=order,scores=list(map(float,scores.split())))


if __name__ == '__main__':
    msgs,bases = frames.inputs(),frames.decks()
    start = cpu()
    plans = []
    for cell in CELLS:
        packet, ev, d = problem(cell,msgs,bases)
        opts = [plan(ev,d,k,6) for k in (21,23,25)]
        best = max(opts,key=lambda x:sum(min(8,a) for a in x['scores'][2:8]))
        print(label(cell),[round(a,1) for a in best['scores']],flush=True)
        plans.append(dict(cell=label(cell),**best))
    write('orders.json',dict(cpu=cpu()-start,cases=plans))
