"""Practice only. Keep the key and text across 32 different warm-ups."""
from collections import Counter
import itertools
import signal
import time
from study import LO, END, c, phase, state, effect, shape, literal, read, OUT, inputs


def exact_pairs(bodies):
    # The number of same-letter pairs does not depend on letter names,
    # provided every distinct letter has its own reader.
    freq = Counter()
    den = num = total = 0
    for t in range(48):
        prefixes = {bytes(b[:t+1]) for b in bodies}
        den += total*len(prefixes)
        total += len(prefixes)
        num += sum(freq[w[-1]] for w in prefixes)
        freq.update(w[-1] for w in prefixes)
    return num,den


def encode(bodies, heads, key, B, table):
    rows = [c.encode(tx,B,h,key,table) for tx,h in zip(bodies,heads)]
    assert all(not c.V.has_double(r) for r in rows)
    assert c.W.shared_prefix(rows)==c.W.SPRE
    return rows


def group(pair, lang, j, i):
    tag = f'warm-{lang}-{j}-{i}'
    tx, heads, key, skips = c.draw_packet(tag,lang,1,j,'N')
    assert all(x!=y for x,y in key[1])
    B = c.base(j)
    d,_,f = c.CELLS[j]
    expected = exact_pairs(tx)
    phases = c.rng(tag,'offsets').sample(range(LO,END-81),32)
    cnt = Counter(groups=1, redraws=skips, clean_below=int(50*expected[0]<expected[1]))
    for k,off in enumerate(phases):
        qs = c.moves(j,state(off-d))
        ops = c.ops(qs)
        if k==0:
            no_change = key[0], [(0,0)]*len(key[0])
            clean = encode(tx,heads,no_change,B,ops)
            obj = pair.run(state(off),1,clean,c.BASE)
            assert expected == (obj['stats'][j][4],obj['den'][j%2])
            assert expected == effect.supplied(clean,B,j,qs,ops)
        rows = encode(tx,heads,key,B,ops)
        den = shape(rows,f)['pairs']
        assert den==expected[1]
        a,b = effect.supplied(rows,B,j,qs,ops)
        obj = pair.run(state(off),1,rows,c.BASE)
        assert b==den==obj['den'][j%2] and a==obj['stats'][j][4]
        miss = 50*a < den
        menu_miss = not any(z[5] for z in obj['stats'])
        assert not menu_miss or miss
        if miss:
            for cell,z in enumerate(obj['stats']):
                assert z[4]==literal(rows,c.BASE,state(off),cell)
        cnt['miss']+=miss
        cnt['menu_miss']+=menu_miss
        for delta in (1,81):
            shift = state(off+delta)
            assert shift == state(off)*pow(c.G,delta,c.P)%c.P
            alt = pair.run(shift,1,rows,c.BASE)
            assert alt['den']==obj['den']
            cell = alt['stats'][j]
            assert cell[0]==1
            if cell[5]:
                assert cell[4]==literal(rows,c.BASE,shift,j)
            cnt['plus'+str(delta)] += cell[5]
        cnt['draws']+=1
    for kind in ('miss','menu_miss'):
        cnt[kind+'_mixed'] = int(0<cnt[kind]<32)
        cnt[kind+'_all'] = int(cnt[kind]==32)
    return cnt


def stop(*args):
    raise TimeoutError('warm-up practice cap')


def main():
    report = read(OUT/'checks.json')
    assert inputs()['inputs']==report['inputs']
    pair = phase.Both()
    saved = {lang:Counter() for lang in ('EN','FI')}
    start = time.monotonic()
    wall = time.time()
    signal.signal(signal.SIGALRM,stop)
    signal.setitimer(signal.ITIMER_REAL,2400)
    try:
        # Keep the languages and all settings balanced if interrupted.
        for i,j,lang in itertools.product(range(256),range(8),('EN','FI')):
            cnt = group(pair,lang,j,i)
            elapsed = max(time.monotonic()-start,time.time()-wall)
            if elapsed>=2400:
                stop()
            saved[lang].update(cnt)
            if j==7 and lang=='FI' and (i==0 or i%16==15):
                print((i+1)*16,'groups',round(elapsed,2),flush=True)
    except TimeoutError:
        print('cap reached',flush=True)
        for proc in pair.ps:
            if proc.poll() is None:
                proc.kill()
            proc.wait()
    finally:
        signal.setitimer(signal.ITIMER_REAL,0)
        if all(proc.poll() is None for proc in pair.ps):
            pair.close()
    n = sum(v['groups'] for v in saved.values())
    result = dict(counts=saved,complete=n==4096,seconds=time.monotonic()-start)
    c.m.dump('warmup.json',result)
    print(result,flush=True)


if __name__ == '__main__':
    main()
