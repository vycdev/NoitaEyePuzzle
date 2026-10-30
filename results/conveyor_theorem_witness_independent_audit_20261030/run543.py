#!/usr/bin/env python3
"""Frozen synthetic pipeline: pilot/full/rebuild, serial and exact."""
import hashlib,json,subprocess,sys,time
from fractions import Fraction as F
from pathlib import Path
from phase_driver543 import calculate,NAMES
from menu543 import actions,validate
from consumer543 import census,phase,checked_report,same_trees
P=Path(__file__).resolve().parent;G=P/'generated'; SOURCE=P.parent/'marathon29_rising_onset_20261030/SOURCE_LAWS.json'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def parseval(row):return [(F(a),F(b)) for a,b in zip(row['unequal'],row['common'])]
def summary(data,books):
    out={}
    for name in NAMES:
        grouped=[]
        for lang in ('en','fi'):
            selected=[b for b in books if b['language']==lang];curves=[parseval(data[name][str(b['book'])]) for b in selected]
            grouped.append([(sum((v[i][0] for v in curves),F())/len(curves),sum((v[i][1] for v in curves),F())/len(curves)) for i in range(8)])
        vals=[((grouped[0][i][0]+grouped[1][i][0])/2,(grouped[0][i][1]+grouped[1][i][1])/2) for i in range(8)]
        ed,es,L,e,l=phase(vals)
        out[name]={'unequal':[str(d) for d,s in vals], 'common':[str(s) for d,s in vals], 'e_d':str(ed),'e_s':str(es),'L':str(L),'early':str(e),'late':str(l),'rise_sufficient':L>ed+es,'ratio_sufficient':L>=F(3,2)*(ed+es) and L>0,'actual_rise':l>e,'actual_ratio_1_5':l>=F(3,2)*e and l>0}
    return out

def generate(tree,pilot=False):
    if tree.exists() and any(tree.iterdir()):raise RuntimeError('tree is not empty')
    tree.mkdir(parents=True,exist_ok=True);start=time.monotonic();books=json.loads(SOURCE.read_text())['books']
    for n in ([6,8] if pilot else [6,7,8]):
        cmd=[str(G/'census543'),str(n)]+(['10'] if pilot and n==8 else []);raw=subprocess.check_output(cmd,text=True);(tree/f'census{n}.txt').write_text(raw)
        sums=census(raw,n,not(pilot and n==8));print('census',n,'labelled',sum(sums),'time',round(time.monotonic()-start,2),flush=True)
    data={}
    for name in (['COR30'] if pilot else NAMES):
        data[name]={}
        bs=[next(b for b in books if b['language']==lang) for lang in ('en','fi')] if pilot else books
        for b in bs:
            u,r=actions(name,len(b['counts']));validate(u,r);vals=calculate(u,r,b['counts'],b['K_histogram'],b['K_total']);phase(vals)
            data[name][str(b['book'])]={'unequal':[str(x) for x,y in vals],'common':[str(y) for x,y in vals]}
            print('phase',name,b['book'],'elapsed',round(time.monotonic()-start,2),flush=True)
    write(tree/'phase.json',data)
    if not pilot:
        rep=summary(data,books);checked_report(rep,summary(data,books));write(tree/'theorem_report.json',rep)
    return time.monotonic()-start

def trees(tree):return {p.name:digest(p) for p in sorted(tree.iterdir()) if p.is_file()}
def main():
    mode=sys.argv[1]
    if mode=='pilot':
        t=generate(G/'pilot_frozen',True);print('pilot_total',t)
    elif mode in ('full','rebuild'):
        tree=G/('tree1' if mode=='full' else 'tree2');t=generate(tree);write(tree/'tree_manifest.json',trees(tree));print(mode,'total',t)
        if mode=='rebuild':same_trees(trees(G/'tree1'),trees(G/'tree2'));print('EMPTY_REBUILD_IDENTICAL')
    else:raise ValueError(mode)
if __name__=='__main__':main()
