"""Validate the Node.js certificate replay against the Python replay on identical certificate files,
including tampered files that must be rejected by both."""
import json, os, subprocess, time, random
import w762lib as W
import checkcert

def node_check(ev, d, order, mode, m, word, cf):
    prob = cf + '.json'
    json.dump(dict(ev=ev, d=list(d), order=order, mode=mode, m=m, word=word), open(prob, 'w'))
    out = subprocess.run(['node', 'checkcert.mjs', prob, cf], capture_output=True, text=True)
    os.remove(prob)
    return (json.loads(out.stdout) if out.returncode == 0 else None)

def py_check(ev, d, order, mode, m, word, cf):
    try:
        return checkcert.check(cf, ev, d, order, mode, m, word=word)
    except AssertionError:
        return None

rng = random.Random(762)
rows = []
for ci, (deck, frame, j) in enumerate(W.CELLS):
    y = W.eye_packet(deck, frame); ev = W.events(y, j); order = W.order_of(ev)
    for sn, stop in W.STOPS[deck]:
        for fn in W.FNS:
            d = W.stream(stop, fn, max(map(len, y)))
            arms = [W.ARMS[0], W.ARMS[1], W.ARMS[8], ('per', 'm5', 5), ('per', 'm12', 12)]
            if ci == 0 and sn == 'S9' and fn == 'R':
                arms.append(('per', 'm60', 60))
            for kind, name, val in arms:
                cf = 'certs/val.txt'
                if kind == 'lit':
                    r = W.solve(ev, d, word=val, cert=cf, order=order); mode, m, word = 0, len(val), val
                else:
                    r = W.solve(ev, d, period=val, cert=cf, order=order); mode, m, word = 1, val, None
                t = time.time(); a = py_check(ev, d, order, mode, m, word, cf); tp = time.time() - t
                t = time.time(); b = node_check(ev, d, order, mode, m, word, cf); tn = time.time() - t
                same = a is not None and b is not None and a['closed'] == b['closed'] and \
                    a['kraft_complete'] == b['kraft_complete'] == True
                # tamper: flip one coefficient in a random certificate line -> both must reject
                lines = open(cf).read().splitlines()
                i = rng.randrange(len(lines)); parts = lines[i].split()
                k = rng.randrange(2, len(parts)); e, c = parts[k].split(':')
                parts[k] = f'{e}:{3 - int(c)}'; lines[i] = ' '.join(parts)
                open(cf, 'w').write('\n'.join(lines) + '\n')
                ta = py_check(ev, d, order, mode, m, word, cf); tb = node_check(ev, d, order, mode, m, word, cf)
                # drop a line -> coverage must fail in both
                open(cf, 'w').write('\n'.join(lines[1:]) + '\n')
                ca = py_check(ev, d, order, mode, m, word, cf); cb = node_check(ev, d, order, mode, m, word, cf)
                cov_ok = (ca is None or not ca['kraft_complete']) and (cb is None or not cb['kraft_complete'])
                rows.append(dict(cell=ci, stop=sn, fn=fn, arm=name, closed=r['closed'], agree=same,
                                 tamper_rejected=(ta is None and tb is None), drop_rejected=cov_ok,
                                 py_s=round(tp, 2), node_s=round(tn, 2)))
                os.remove(cf)
print(json.dumps(dict(files=len(rows), agree=sum(r['agree'] for r in rows),
                      tamper_rejected=sum(r['tamper_rejected'] for r in rows),
                      drop_rejected=sum(r['drop_rejected'] for r in rows),
                      certs=sum(r['closed'] for r in rows))))
print([r for r in rows if r['arm'] == 'm60'])
json.dump(rows, open('validate_node_out.json', 'w'), indent=0)
