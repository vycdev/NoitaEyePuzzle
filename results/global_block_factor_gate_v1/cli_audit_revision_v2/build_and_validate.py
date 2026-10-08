#!/usr/bin/env python3
"""Deterministic synthetic controls and round-trip fixtures for the C++ gate."""
from __future__ import annotations
import hashlib, itertools, json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent
PERMS = list(itertools.permutations(range(3)))
LENS = [98, 102, 117, 101, 136, 123, 118, 119]
CAPS = {17: 20, 101: 26, 200: 30, 457: 30, 914: 30}

def digits(v): return (v // 25, (v // 5) % 5, v % 5)
def value(d): return 25*d[0] + 5*d[1] + d[2]
def csv(xs): return ','.join(map(str, xs))
def write_input(path, bodies):
    with path.open('w', encoding='ascii', newline='\n') as f:
        f.write(csv(map(len, bodies))+'\n')
        for b in bodies: f.write(csv(b)+'\n')
def read_input(path):
    rows=path.read_text(encoding='ascii').splitlines()
    lens=list(map(int, rows[0].split(',')))
    bodies=[list(map(int, r.split(','))) for r in rows[1:]]
    assert list(map(len,bodies))==lens
    return bodies

def transformed_digits(bodies, axes):
    out=[]
    for bi,body in enumerate(bodies):
        p=PERMS[axes[bi]]
        for v in body:
            d=digits(v); out.extend(d[p[k]] for k in range(3))
    return out

def decode(bodies, axes, B):
    ds=transformed_digits(bodies,axes); n=(len(ds)//(3*B))*(3*B); out=[]
    for s in range(0,n,3*B):
        for j in range(B): out.append(value((ds[s+j],ds[s+B+j],ds[s+2*B+j])))
    return out

def groups_for(bodies, B):
    lengths=[3*len(x) for x in bodies]; starts=[]; q=0
    for n in lengths: starts.append(q); q+=n
    digitbody=[]
    for bi,b in enumerate(bodies): digitbody.extend([bi]*(3*len(b)))
    total=len(digitbody); usable=(total//(3*B))*(3*B); groups={}
    for s in range(0,usable,3*B):
        for j in range(B):
            src=(s+j,s+B+j,s+2*B+j); key=tuple(sorted({digitbody[q] for q in src}))
            groups.setdefault(key,[]).append(src)
    return groups, digitbody

def support_min_for_group(bodies, B, vars_, srcs):
    best=10**9; bestaxes=None; bestvec=None
    for axes in itertools.product(range(6), repeat=len(vars_)):
        amap=dict(zip(vars_,axes)); ds=transformed_digits(bodies,[0]*len(bodies))
        # Replace only body-local digit values by the chosen group axes.
        for bi,axis in amap.items():
            for t,v in enumerate(bodies[bi]):
                d=digits(v); p=PERMS[axis]
                off=3*(sum(len(bodies[k]) for k in range(bi))+t)
                ds[off:off+3]=[d[p[k]] for k in range(3)]
        vec=[value((ds[a],ds[b],ds[c])) for a,b,c in srcs]
        n=len(set(vec))
        if n<best: best,bestaxes,bestvec=n,axes,vec
    return best,bestaxes,bestvec

def exact_global_min(bodies, B):
    best=10**9; bestaxes=None; bestvec=None
    for axes in itertools.product(range(6), repeat=len(bodies)):
        vec=decode(bodies,axes,B); n=len(set(vec))
        if n<best: best,bestaxes,bestvec=n,axes,vec
    return best,bestaxes,bestvec

def values_at_sources(bodies, axes, srcs):
    ds=transformed_digits(bodies,axes)
    return [value((ds[a],ds[b],ds[c])) for a,b,c in srcs]

def run_checker(exe, inp, Bs, cap, prefix):
    subprocess.run([str(exe),str(inp),csv(Bs),str(cap),str(prefix)],check=True,cwd=ROOT)
    rows=pathlib.Path(str(prefix)+'.summary.tsv').read_text(encoding='ascii').splitlines()
    return [dict(zip(rows[0].split('\t'),r.split('\t'))) for r in rows[1:]]

def control_case(exe, name, bodies, Bs):
    inp=ROOT/f'control_{name}.csv'; write_input(inp,bodies)
    rows=run_checker(exe,inp,Bs,125,ROOT/f'control_{name}')
    got={int(r['B']):int(r['bound']) for r in rows}; report=[]
    for B in Bs:
        groups,_=groups_for(bodies,B)
        mins=[support_min_for_group(bodies,B,k,src)[0] for k,src in groups.items()]
        bound=max(mins,default=0)
        exact,axes,vec=exact_global_min(bodies,B)
        assert got[B]==bound, (name,B,got[B],bound)
        assert bound<=exact, (name,B,bound,exact)
        # Audit every saved C++ witness vector against independent digit logic.
        wpath=ROOT/f'control_{name}.witness.tsv'
        wrows=[x.split('\t') for x in wpath.read_text(encoding='ascii').splitlines()[1:]]
        for row in (x for x in wrows if int(x[0])==B):
            vars_=tuple(map(int,row[1].split(',')))
            axs=tuple(int(t.split(':')[1]) for t in row[3].split(';'))
            src=groups[vars_]
            amap=dict(zip(vars_,axs))
            axes2=tuple(amap.get(i,0) for i in range(len(bodies)))
            exp=values_at_sources(bodies,axes2,src)
            saved=list(map(int,row[5].split(',')))
            assert saved==exp, (name,B,vars_,'saved witness vector mismatch')
            assert int(row[2])==len(set(exp))
        report.append({'B':B,'group_bound':bound,'exact_global_min':exact,'group_count':len(groups),
                       'complete_output_triples':len(vec),'tail_digits_ignored':3*sum(map(len,bodies))%(3*B),
                       'bound_le_exact':bound<=exact})
    return report

def make_positive(B,m,tag):
    lengths=LENS; axes=[(tag+2*i+1)%6 for i in range(len(lengths))]
    D=3*sum(lengths); count=(D//(3*B))*B
    plain=[(17*i+13*tag+5) % m for i in range(count)]
    stream=[(7*i+3*tag)%5 for i in range(D)]
    for block in range(D//(3*B)):
        s=block*3*B
        for j in range(B):
            a,b,c=digits(plain[block*B+j]); stream[s+j]=a; stream[s+B+j]=b; stream[s+2*B+j]=c
    bodies=[]; at=0
    for bi,n in enumerate(lengths):
        p=PERMS[axes[bi]]; inv=[p.index(k) for k in range(3)]; b=[]
        for _ in range(n):
            td=stream[at:at+3]; at+=3
            original=[td[inv[k]] for k in range(3)]
            b.append(value(original))
        bodies.append(b)
    assert decode(bodies,axes,B)==plain
    return {'B':B,'alphabet_cap':m,'body_axes_perm_ids':axes,'body_lengths':lengths,
            'plaintext_output_vector':plain,'complete_blocks':D//(3*B),
            'ignored_tail_digits':D%(3*B),'body_values':bodies}

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    compiler=pathlib.Path(r'C:\Program Files\LLVM\bin\clang++.exe')
    src=ROOT/'global_block_factor_gate.cpp'; exe=ROOT/'global_block_factor_gate.exe'
    temp_dir=ROOT/'compiler_tmp'; temp_dir.mkdir(exist_ok=True)
    build_env=dict(__import__('os').environ, TEMP=str(temp_dir), TMP=str(temp_dir))
    subprocess.run([str(compiler),'-std=c++17','-O3',str(src),'-o',str(exe)],check=True,cwd=ROOT,env=build_env)
    controls=[]
    controls.append({'name':'two_body_crossing_partial','results':control_case(exe,'two_body',[ [3,17], [44,8,71] ],[2,3,4])})
    controls.append({'name':'three_body_crossing_partial','results':control_case(exe,'three_body',[ [4,91], [25], [116,7] ],[2,3,4])})
    synthetic=[make_positive(B,CAPS[B],i+1) for i,B in enumerate(CAPS)]
    positive_gates=[]
    for row in synthetic:
        path=ROOT/f"positive_B{row['B']}.json"
        path.write_text(json.dumps(row,indent=2)+'\n',encoding='utf-8')
        positive_input=ROOT/f"positive_B{row['B']}.csv"
        write_input(positive_input,row['body_values'])
        gate=run_checker(exe,positive_input,[row['B']],row['alphabet_cap'],ROOT/f"positive_gate_B{row['B']}")[0]
        assert gate['decision']=='UNKNOWN_NOT_EXCLUDED', (row['B'],gate)
        assert int(gate['bound'])<=row['alphabet_cap'], (row['B'],gate)
        assert decode(row['body_values'],row['body_axes_perm_ids'],row['B'])==row['plaintext_output_vector']
        positive_gates.append({'B':row['B'],'cap':row['alphabet_cap'],'bound':int(gate['bound']),
          'decision':gate['decision'],'body_input_sha256':sha(positive_input),
          'roundtrip':'PASS','recovered_triples':len(row['plaintext_output_vector'])})
    bodies=[[ (37*bi+19*t+11*bi*t+7)%125 for t in range(n)] for bi,n in enumerate(LENS)]
    fullinput=ROOT/'fullsize_synthetic_input.csv'; write_input(fullinput,bodies)
    fullrows=run_checker(exe,fullinput,list(range(1,915)),30,ROOT/'fullsize_scan')
    summary=ROOT/'RUN_SUMMARY.json'
    summary.write_text(json.dumps({'scope':'synthetic only','body_lengths':LENS,'B_menu':[1,914],
      'menu_rule':'all integer B in 1..914; focused menu 17,101,200,457,914 included',
      'cap':30,'source_sha256':sha(src),'input_sha256':sha(fullinput),
      'checker_sha256':sha(exe),'controls':controls,
      'fullsize_rows':len(fullrows),'fullsize_excluded_count':sum(r['decision']=='EXCLUDED' for r in fullrows),
      'fullsize_unknown_count':sum(r['decision']=='UNKNOWN_NOT_EXCLUDED' for r in fullrows),
      'positive_gate_checks':positive_gates,
      'positives':[{'B':p['B'],'alphabet_cap':p['alphabet_cap'],'recovered_triples':len(p['plaintext_output_vector']),
                    'roundtrip':'PASS'} for p in synthetic]},indent=2)+'\n',encoding='utf-8')
    print(summary.read_text(encoding='utf-8'))

if __name__=='__main__': main()
