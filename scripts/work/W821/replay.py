"""Audit decision packets from public digits without importing the main W821 code."""
import importlib.util
import json
import random
from collections import Counter
from pathlib import Path
from time import process_time

HERE = Path(__file__).resolve().parent
OUT = Path('results/work/W821')
source = HERE.parent / 'W790/audit.py'
spec = importlib.util.spec_from_file_location('positions',source)
ref = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ref)
RULES = ('OV','O+','O-','AV','A+','A-','ZV','Z+')
WORDS = 'NOITA SAMPO LUMIKKI SALAKIELI KIRJOKANSI TAIVAANNUPPI KORTITRIIMUJA EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE'.split()
ALPHA = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '


def read(name):
    return json.loads((OUT/(name+'.json')).read_text())


def packet(name,B,w):
    if name=='eyes':
        return B,w
    i=name[1:]
    if name[0]=='R':
        p=list(range(83))
        random.Random('821/body/'+i).shuffle(p)
        w=[[v[0]]+[p[a] for a in v[1:]] for v in w]
    else:
        head=B[:74]
        random.Random('821/head/'+i).shuffle(head)
        B=head+B[74:]
    return B,w


def offsets(z,d,rule):
    # Distribute each occurrence digit to the next use or to every later use.
    out = [0]+([0]*(len(z)-1) if rule[1]=='V' else d[1:len(z)])
    sign = -1 if rule[1]=='-' else 1
    if rule[0]!='Z':
        for g in set(z[:-1]):
            when = [i+1 for i,v in enumerate(z[:-1]) if v==g]
            for i,t in enumerate(when):
                for nxt in when[i+1:i+2 if rule[0]=='O' else None]:
                    out[nxt] = (out[nxt]+sign*d[t])%30
    return out


def commitment(D,ys,ks):
    lines = [[30,82,1,9]]+D+[[len(y)]+y+k for y,k in zip(ys,ks)]+[[0]]
    return ref.sha(''.join(' '.join(map(str,row))+'\n' for row in lines).encode())


def check_literal(lit,D,ys,ks):
    best = ''
    for word,lens in zip(WORDS,lit['lens']):
        alphabet = ''.join(sorted(ALPHA, key=(word+ALPHA).index))
        assert len(lens)==9
        for n,y,k in zip(lens,ys,ks):
            a,text = 30,''
            for i,rank in enumerate(y):
                if i:
                    a = (alphabet.index(text[-1])+k[i])%30
                x = D[a][rank]
                if x<0:
                    break
                text += ALPHA[x]
            assert len(text)==n<len(y)
            if n>len(best):
                best = text
    assert len(lit['lens'])==8 and lit['longest']==best


def check_splits(D,ys):
    seen = {}
    for y in ys:
        for t,k in enumerate(y):
            seen.setdefault(tuple(y[:t]),set()).add(k)
    ev = []
    for h,req in sorted(seen.items(),key=lambda z:len(z[0])):
        if h and len(req)==1:
            continue
        n = sum(all(row[k]!=-1 for k in req) for row in D[:30+int(not h)])
        ev.append([len(h),len(req),n])
        if n==0:
            break
    return ev


def main():
    start = process_time()
    w = ref.wires()
    configs = {cid:ref.setup(cid) for cid in ref.IDS}
    summary = {}
    for group in ('null','eyes'):
        for path,h in read(group+'_run')['sources'].items():
            src = (HERE/path).read_bytes()
            if group=='null' and path=='run.py' and ref.sha(src)!=h:
                # The subsequent Eye-only split cross-check returned panel names directly.
                src = src.replace(b'assert failure[1] == events', b'assert [base.PANELS[i] for i in failure[1]] == events')
            assert ref.sha(src)==h, path
        inputs = read(group+'_inputs')
        lit = read(group+'_literal')
        checked = set()
        for route,budget in zip(ref.ROUTES,[475 if group=='null' else 1200]*2):
            run = read(group+'_'+route)
            spent = 0
            for i,r in enumerate(run['records']):
                assert abs(r['limit']-(budget-spent)/(len(run['records'])-i))<1e-5
                spent += r['sec']
                assert spent<=budget and r['sec']<=r['limit']+.001
            assert spent==run['cpu']
        results = [{v['tag']:v['status'] for v in read(group+'_'+route)['records']} for route in ref.ROUTES]
        assert results[0].keys()==results[1].keys()
        todo = set(results[0])
        for kind in (['R','H'] if group=='null' else ['eyes']):
            packets = [kind+str(i) for i in range(8)] if kind!='eyes' else [kind]
            totals = Counter()
            for name in packets:
                for cid in ref.IDS:
                    tag = f'{name}_{cid}'
                    v = inputs[tag]
                    B,D,d = configs[cid]
                    B,obs = packet(name,B,w)
                    f = 1+2*(cid%2)
                    y = ref.trace(B,obs,f)
                    if y is None:
                        assert v['failure']=='barred'
                        totals['barred'] += 8
                        continue
                    ev = check_splits(D,y)
                    assert ev==v['events']
                    for rule in RULES:
                        key = tag+'_'+rule
                        k = [offsets(a[f:],d,rule) for a in obs]
                        h = commitment(D,y,k)
                        assert v['sha'][rule]==h
                        checked.add(h)
                        check_literal(lit['data'][key],D,y,k)
                        if ev[-1][2]==0:
                            assert v['failure']==ev[-1][0]+f
                            totals['split'] += 1
                        else:
                            todo.remove(key)
                            a,b = [r[key] for r in results]
                            assert a==b or 'CAP' in (a,b)
                            totals[a+'/'+b] += 1
            summary[kind] = totals
        assert not todo and lit['distinct']==len(checked) and not lit['complete']
        summary[group+'_distinct'] = len(checked)
    summary['python'] = process_time()-start
    print(summary)
    (OUT/'replay.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':
    main()
